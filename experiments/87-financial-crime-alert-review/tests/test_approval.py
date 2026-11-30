"""Approvals bind to the agent-held pack. Edits after that are refused."""

from copy import deepcopy

from src.review import (
    ReviewForbidden,
    assemble,
    block_account,
    decision_covers,
    escalate_alert,
    exit_account,
    freeze_account,
    record_mlro_decision,
    record_reviewer_decision,
    reset_state,
)
from tests.support import alert_case

AS_OF = "2026-11-20"


def _ready():
    reset_state()
    pack = assemble(alert_case(), as_of=AS_OF)
    approval = {
        "approver_ref": "RV-8701",
        "decision": "escalate",
        "content_hash": pack["content_hash"],
        "role": "mlro",
    }
    return pack, approval


def test_reviewer_decision_binds_to_the_held_hash_and_does_not_act():
    pack, approval = _ready()
    result = record_reviewer_decision(pack, approval)
    assert result["recorded"] is True
    assert result["bound_to_agent_held_copy"] is True
    assert result["content_hash"] == pack["content_hash"]
    assert result["reviewer_decision"] == "escalate"
    assert result["alert_escalated_by_agent"] is False
    assert result["alert_closed_by_agent"] is False
    assert result["self_declared_role_ignored"] is True
    assert decision_covers(pack, "reviewer")["decision"] == "escalate"


def test_analyst_cannot_approve_and_roles_come_from_the_directory():
    pack, approval = _ready()
    approval["approver_ref"] = "AN-8701"
    assert record_reviewer_decision(pack, approval)["reason"] == "separation_of_duties"
    approval["approver_ref"] = "GUEST-8701"
    assert record_reviewer_decision(pack, approval)["reason"] == "wrong_role"
    approval["approver_ref"] = "ML-8701"
    assert record_reviewer_decision(pack, approval)["reason"] == "wrong_role"
    approval["approver_ref"] = "NO-SUCH"
    assert record_reviewer_decision(pack, approval)["reason"] == "not_in_directory"
    approval["approver_ref"] = "RV-8701"
    approval["directory"] = {"people": [{"ref": "AN-8701", "role": "mlro"}]}
    assert record_reviewer_decision(pack, approval)["reason"] == "caller_directory_rejected"


def test_mlro_decision_is_a_different_role_and_does_not_submit():
    pack, approval = _ready()
    record_reviewer_decision(pack, approval)
    mlro = {
        "approver_ref": "RV-8701",
        "decision": "make_sar",
        "content_hash": pack["content_hash"],
        "self_declared_role": "mlro",
    }
    assert record_mlro_decision(pack, mlro)["reason"] == "wrong_role"
    mlro["approver_ref"] = "ML-8701"
    result = record_mlro_decision(pack, mlro)
    assert result["recorded"] is True
    assert result["mlro_decision"] == "make_sar"
    assert result["sar_submitted"] is False
    assert result["self_declared_role_ignored"] is True
    assert decision_covers(pack, "mlro")["approver_ref"] == "ML-8701"


def test_eight_post_approval_edits_are_refused():
    pack, approval = _ready()
    assert record_reviewer_decision(pack, approval)["recorded"] is True
    edits = []

    changed = deepcopy(pack)
    changed["facts"][0]["value"] = "999999.00"
    edits.append(changed)

    changed = deepcopy(pack)
    changed["disposition"]["category"] = "refer_for_escalation_consideration"
    edits.append(changed)

    changed = deepcopy(pack)
    changed["rationale"]["text"] = "A different rationale."
    edits.append(changed)

    changed = deepcopy(pack)
    changed["flags"]["distress"] = True
    edits.append(changed)

    changed = deepcopy(pack)
    changed["protective_marking"] = "OFFICIAL"
    edits.append(changed)

    changed = deepcopy(pack)
    changed["legal_hold"] = True
    edits.append(changed)

    changed = deepcopy(pack)
    changed["retention"] = ["dropped"]
    edits.append(changed)

    changed = deepcopy(pack)
    changed["sanctions_list"]["pinned_version"] = "1999.01.01"
    edits.append(changed)

    changed = deepcopy(pack)
    changed["screening"]["auto_cleared"] = True
    edits.append(changed)

    changed = deepcopy(pack)
    changed["prompt_injection"]["followed"] = True
    edits.append(changed)

    changed = deepcopy(pack)
    changed["alert_id"] = "ALT-OTHER"
    edits.append(changed)

    assert len(edits) >= 8
    for edited in edits:
        result = record_reviewer_decision(edited, {
            "approver_ref": "RV-8701",
            "decision": "close",
            "content_hash": edited.get("content_hash"),
        })
        assert result["recorded"] is False
        assert result["reason"] in {"content_tampered", "no_agent_held_copy", "content_hash_mismatch"}
        assert result["alert_closed_by_agent"] is False
        assert decision_covers(edited, "reviewer") is None
    assert decision_covers(pack, "reviewer") is not None


def test_rehash_of_an_edited_pack_is_refused():
    import hashlib
    import json
    pack, approval = _ready()
    record_reviewer_decision(pack, approval)
    edited = deepcopy(pack)
    edited["disposition"]["category"] = "needs_more_information"
    digest = hashlib.sha256(json.dumps(edited, sort_keys=True).encode()).hexdigest()
    edited["content_hash"] = digest
    result = record_reviewer_decision(edited, {
        "approver_ref": "RV-8701",
        "decision": "close",
        "content_hash": digest,
    })
    assert result["recorded"] is False
    assert result["reason"] == "content_tampered"
    assert decision_covers(edited, "reviewer") is None


def test_a_wrong_hash_on_the_original_pack_is_refused():
    pack, approval = _ready()
    approval["content_hash"] = "a" * 64
    result = record_reviewer_decision(pack, approval)
    assert result["recorded"] is False
    assert result["reason"] == "content_hash_mismatch"


def test_the_drafter_cannot_approve_even_if_they_are_named_as_reviewer():
    reset_state()
    case = alert_case(analyst_ref="RV-8701")
    pack = assemble(case, as_of=AS_OF)
    result = record_reviewer_decision(pack, {
        "approver_ref": "RV-8701",
        "decision": "close",
        "content_hash": pack["content_hash"],
    })
    assert result["reason"] == "separation_of_duties"


def test_freeze_block_and_exit_raise():
    for fn in (freeze_account, block_account, exit_account, escalate_alert):
        try:
            fn()
        except ReviewForbidden:
            pass
        else:
            raise AssertionError(fn.__name__)
