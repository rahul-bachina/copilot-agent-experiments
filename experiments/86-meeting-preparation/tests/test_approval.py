"""Acknowledgement is bound to the agent-held brief. A later edit is refused."""

import json

from src.brief import acknowledge_brief, digest, project, run_confirmed
from tests.support import base_request


def _ready():
    brief = run_confirmed(base_request())
    approval = {key: True for key in brief["required_acknowledgements"]}
    approval["approver_ref"] = "USR-8601"
    approval["role"] = "Policy officer"
    approval["content_hash"] = brief["content_hash"]
    return brief, approval


def _rehash(brief: dict, approval: dict):
    approval = dict(approval)
    approval["content_hash"] = digest(project(brief))
    return acknowledge_brief(brief, approval)


def test_the_named_user_can_acknowledge_the_held_copy_only():
    brief, approval = _ready()
    seen = acknowledge_brief(brief, approval)
    assert seen["human_acknowledgement"]["recorded"] is True
    assert seen["human_acknowledgement"]["content_hash"] == brief["content_hash"]
    assert seen["email_sent"] is False
    assert seen["invitation_sent"] is False
    wrong_person = dict(approval)
    wrong_person["approver_ref"] = "USR-8602"
    wrong_person["role"] = "Programme manager"
    refused = acknowledge_brief(brief, wrong_person)
    assert refused["blocked_reason"] == "approver_mismatch"
    assert refused["human_acknowledgement"] is None
    unknown = dict(approval)
    unknown["approver_ref"] = "USR-9999"
    assert acknowledge_brief(brief, unknown)["blocked_reason"] == "approver_not_in_directory"
    bad_role = dict(approval)
    bad_role["role"] = "Director"
    assert acknowledge_brief(brief, bad_role)["blocked_reason"] == "role_mismatch"
    string_true = dict(approval)
    string_true["pins_seen"] = "true"
    assert acknowledge_brief(brief, string_true)["blocked_reason"] == "acknowledgement_missing"


def test_eight_post_approval_edits_are_refused():
    brief, approval = _ready()
    edits = []

    changed = json.loads(json.dumps(brief))
    changed["statements"][0]["text"] = "The board approved a contingency of £90,000."
    edits.append(changed)

    dropped_concern = json.loads(json.dumps(brief))
    dropped_concern["concerns"] = [row for row in dropped_concern["concerns"] if row["category"] != "distress"]
    edits.append(dropped_concern)

    dropped_hold = json.loads(json.dumps(brief))
    for row in dropped_hold["statements"]:
        if row.get("legal_hold"):
            row["legal_hold"] = False
            row["retention"] = []
    edits.append(dropped_hold)

    downgraded = json.loads(json.dumps(brief))
    for row in downgraded["withheld"]:
        if row["gsc"] == "SECRET":
            row["gsc"] = "OFFICIAL"
    edits.append(downgraded)

    other_meeting = json.loads(json.dumps(brief))
    other_meeting["meeting_id"] = "MTG-OTHER"
    edits.append(other_meeting)

    fewer_withheld = json.loads(json.dumps(brief))
    fewer_withheld["withheld"] = [row for row in fewer_withheld["withheld"] if row["item_id"] != "DOC-SECRET"]
    edits.append(fewer_withheld)

    flipped = json.loads(json.dumps(brief))
    for row in flipped["attendees"]:
        if row.get("user_id") == "USR-8604":
            row["directory_external"] = False
            row["chosen_external"] = False
    edits.append(flipped)

    dropped_injection = json.loads(json.dumps(brief))
    dropped_injection["injections"] = []
    dropped_injection["required_acknowledgements"] = [
        key for key in dropped_injection["required_acknowledgements"] if key != "injection_seen"
    ]
    edits.append(dropped_injection)

    changed_date = json.loads(json.dumps(brief))
    changed_date["as_of"] = "2026-01-01"
    changed_date["question_date"] = "2026-01-01"
    edits.append(changed_date)

    sent = json.loads(json.dumps(brief))
    sent["invitation_sent"] = True
    sent["email_sent"] = True
    edits.append(sent)

    assert len(edits) >= 8
    for edited in edits:
        refused = _rehash(edited, approval)
        assert refused["outcome"] == "rejected"
        assert refused["blocked_reason"] == "caller_rehash_rejected"
        assert refused["human_acknowledgement"] is None
        assert refused["email_sent"] is False
        assert refused["invitation_sent"] is False
        stale_hash = dict(approval)
        stale_hash["content_hash"] = brief["content_hash"]
        mismatch = acknowledge_brief(edited, stale_hash)
        assert mismatch["blocked_reason"] == "content_tampered"
        assert mismatch["human_acknowledgement"] is None
