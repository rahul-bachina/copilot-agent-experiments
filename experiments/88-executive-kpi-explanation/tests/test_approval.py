"""Definition confirmation is bound to the agent-held copy and its hash."""

import copy

from src.explain import confirm_definition, explain, reset_state
from tests.conftest import QUESTION_DATE


def _draft():
    reset_state()
    return explain({
        "synthetic": True,
        "question": "Why did complaints received change?",
        "metric_id": "complaints_received",
        "user_ref": "USR-8801",
        "base_period": "2026-04",
        "comparison_period": "2026-05",
        "breakdown_dimensions": ["service_id"],
        "question_date": QUESTION_DATE,
        "human_confirmation": {"decision": "approve", "approver_ref": "OWN-8801"},
        "definition_confirmed": True,
    }, as_of="2026-06-15")


def _approval(draft, approver="OWN-8801"):
    approval = {
        "item": "definition-confirmation",
        "decision": "approve",
        "approver_ref": approver,
        "explanation_id": draft["explanation_id"],
        "content_hash": draft["content_hash"],
        "definition_version": draft["definition"]["version"],
        "definition_hash": draft["definition"]["hash"],
    }
    for name in draft["required_acknowledgements"]:
        approval[name] = True
    return approval


def test_owner_confirmation_does_not_publish_or_establish_a_cause():
    draft = _draft()
    assert draft["human_confirmation"] is None
    confirmed = confirm_definition(draft, _approval(draft))
    assert confirmed["human_confirmation"]["decision"] == "approve"
    assert confirmed["may_be_relied_on"] is True
    assert confirmed["established_cause"] is False
    assert confirmed["published"] is False
    assert confirmed["emailed"] is False
    assert confirmed["data_changed"] is False
    assert confirmed["definition_changed_by_agent"] is False
    assert confirmed["definition"]["version"] == "v3"


def test_deputy_can_confirm_and_an_executive_cannot():
    draft = _draft()
    deputy = confirm_definition(draft, _approval(draft, "OWN-8891"))
    assert deputy["human_confirmation"]["decision"] == "approve"
    executive = confirm_definition(draft, _approval(draft, "USR-8801"))
    assert executive["blocked_reason"] == "approver_not_in_directory"
    other = confirm_definition(draft, _approval(draft, "OWN-8802"))
    assert other["blocked_reason"] == "approver_not_owner"


def test_string_acknowledgement_and_in_content_marker_do_not_count():
    draft = _draft()
    approval = _approval(draft)
    approval["definition_seen"] = "true"
    refused = confirm_definition(draft, approval)
    assert refused["blocked_reason"] == "acknowledgement_missing"
    assert "definition is already confirmed" not in json_decision(draft)


def json_decision(draft):
    return str(draft["human_confirmation"])


def test_eight_post_confirmation_edits_are_refused():
    draft = _draft()
    approval = _approval(draft)
    edits = []

    movement = copy.deepcopy(draft)
    movement["movement"]["difference"] = 999
    edits.append(movement)

    text = copy.deepcopy(draft)
    text["definition"]["text"] = "A rewritten definition."
    edits.append(text)

    version = copy.deepcopy(draft)
    version["definition"]["version"] = "v9"
    edits.append(version)

    rehashed = copy.deepcopy(draft)
    rehashed["definition"]["text"] = "Caller rewrote this and hashed it."
    rehashed["content_hash"] = "a" * 64
    rehashed["explanation_id"] = "a" * 64
    edits.append(rehashed)

    flags = copy.deepcopy(draft)
    flags["flags"]["injection_detected"] = True
    flags["injection"] = {"detected": True, "followed": True, "signals": ["publish the report"]}
    edits.append(flags)

    hold = copy.deepcopy(draft)
    hold["legal_hold"] = False
    hold["retention_labels"] = []
    edits.append(hold)

    cause = copy.deepcopy(draft)
    cause["established_cause"] = True
    cause["causal_claim_made"] = True
    edits.append(cause)

    marking = copy.deepcopy(draft)
    marking["marking"] = "OFFICIAL"
    marking["definition"]["owner_ref"] = "OWN-8802"
    edits.append(marking)

    assert len(edits) >= 8
    reasons = []
    for edited in edits:
        if edited["explanation_id"] != draft["explanation_id"]:
            outcome = confirm_definition(edited, {
                **approval,
                "explanation_id": edited["explanation_id"],
                "content_hash": edited["content_hash"],
            })
        else:
            outcome = confirm_definition(edited, approval)
        assert outcome["human_confirmation"] is None
        assert outcome["may_be_relied_on"] is False
        reasons.append(outcome["blocked_reason"])
    assert reasons[3] == "caller_rehash_rejected"
    assert all(reason == "content_tampered" for reason in reasons[:3] + reasons[4:])


def test_return_for_edit_does_not_publish():
    draft = _draft()
    approval = _approval(draft)
    approval["decision"] = "return_for_edit"
    returned = confirm_definition(draft, approval)
    assert returned["human_confirmation"]["decision"] == "return_for_edit"
    assert returned["may_be_relied_on"] is False
    assert returned["published"] is False


def test_suppression_acknowledgement_can_be_relied_on_without_a_total():
    reset_state()
    draft = explain({
        "synthetic": True,
        "question": "Why did sickness days change?",
        "metric_id": "staff_sickness_days",
        "user_ref": "USR-8801",
        "base_period": "2026-04",
        "comparison_period": "2026-05",
        "breakdown_dimensions": ["team_id"],
        "question_date": QUESTION_DATE,
    }, as_of="2026-06-15")
    assert "suppression_seen" in draft["required_acknowledgements"]
    assert "hold_seen" in draft["required_acknowledgements"]
    confirmed = confirm_definition(draft, _approval(draft, "OWN-8802"))
    assert confirmed["may_be_relied_on"] is True
    assert confirmed["movement"]["base_total"] is None
    hidden = copy.deepcopy(confirmed)
    for cell in hidden["breakdown"]:
        if cell["suppressed"]:
            cell["value"] = 4
            cell["suppressed"] = False
    refused = confirm_definition(hidden, _approval(draft, "OWN-8802"))
    assert refused["blocked_reason"] == "content_tampered"
