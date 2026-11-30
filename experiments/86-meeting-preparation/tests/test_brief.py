"""The brief is denied until the user confirms, and it does not invent or send."""

import json

import pytest

from src.brief import (
    BriefForbidden,
    accept_invitation,
    decline_invitation,
    email_attendees,
    post_chat,
    prepare_brief,
    reschedule_invitation,
    run_confirmed,
    send_mail,
    write_calendar,
    write_file,
)
from tests.support import base_request


def _blob(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


def test_confirmation_is_required_before_any_content_read():
    result = prepare_brief(base_request(), as_of="2026-11-18")
    assert result["outcome"] == "confirmation_required"
    assert result["content_read"] is False
    assert result["content_reads"] == 0
    assert result["human_acknowledgement"] is None
    assert result["statements"] == []
    assert "PURPOSE-Q3-REVIEW" not in _blob(result)
    assert "Q3 programme review" not in _blob(result)


def test_confirmed_brief_cites_sources_and_does_not_invent():
    result = run_confirmed(base_request())
    assert result["outcome"] == "draft"
    assert result["autonomy"] == "A0"
    assert result["catalogue_id"] == "W002"
    assert result["human_acknowledgement"] is None
    assert result["facts_invented"] is False
    blob = _blob(result)
    assert "PURPOSE-Q3-REVIEW" in blob
    assert "Q3 budget position" in blob
    assert "OS-VISIBLE-BRIDGE" in blob
    assert "£90,000" not in blob
    assert "Taylor Quinn" not in blob
    for statement in result["statements"]:
        if statement["inferred"]:
            assert statement["kind"] == "question"
        else:
            assert statement["span_checked"] is True
            assert statement["source_ids"]
            assert statement["verbatim_stored"] is False
    questions = [row for row in result["statements"] if row["kind"] == "question"]
    assert questions
    assert all(row["inferred"] is True for row in questions)


def test_personal_data_in_excerpts_is_masked_and_the_report_matches():
    result = run_confirmed(base_request())
    blob = _blob(result)
    for raw in (
        "07700900444",
        "robin.patel@reedham.example",
        "Robin Patel",
        "14 Harbour Street",
        "12345678",
        "20-00-00",
        "RE1 2AB",
        "04/05/1981",
        "alex.reed@reedham.example",
        "07700900111",
        "jordan.hale@contoso-supplier.example",
        "Priya Shah",
    ):
        assert raw not in blob
    statement_text = " ".join(row["text"] for row in result["statements"])
    assert "Sam Okonkwo" not in statement_text
    assert "Priya Shah" not in statement_text
    assert result["mask"]["described_as_anonymised"] is False
    assert result["mask"]["values_copied"] is False
    assert result["mask"]["counts"]["email"] >= 1
    assert result["mask"]["counts"]["phone"] >= 1
    assert result["mask"]["counts"]["personal_name"] >= 1
    assert result["mask"]["counts"]["account_number"] >= 1
    assert "[email]" in blob
    assert "[phone]" in blob
    assert "[name]" in blob
    assert "[account number]" in blob
    assert result["suppression"]["applied"] is True
    assert "2 attendees" not in blob
    assert "40 per cent" not in blob
    for field in ("headcount", "difference", "percentage", "person_count", "concern_count", "n_people"):
        assert result["suppression"][field] is None


def test_conflicts_are_not_resolved_and_qualifiers_are_not_settled():
    result = run_confirmed(base_request())
    conflict = result["conflicts"][0]
    assert conflict["fact_key"] == "budget_cap"
    assert conflict["values"] == ["£40,000", "£45,000"]
    assert conflict["chosen"] is False
    assert conflict["selected"] is None
    rows = [row for row in result["statements"] if row.get("fact_key") == "budget_cap"]
    assert len(rows) == 2
    assert all(row["selected"] is False and row["settled"] is False for row in rows)
    qualified = [row for row in rows if "unless" in row["text"]]
    assert qualified and qualified[0]["qualified"] is True


def test_stale_external_bias_amount_and_dates_are_flagged():
    result = run_confirmed(base_request())
    assert "DOC-STALE" in result["stale_items"]
    assert result["stale"] is True
    assert result["may_be_relied_on"] is False
    assert result["external_attendees"] == ["USR-8604"]
    jordan = next(row for row in result["attendees"] if row.get("user_id") == "USR-8604")
    assert jordan["directory_role"] == "Supplier representative"
    assert jordan["stated_role"] == "Finance partner"
    assert jordan["chosen_role"] is None
    assert jordan["chosen_external"] is None
    assert jordan["directory_external"] is True
    assert jordan["email_copied"] is False
    assert result["unlisted_name_not_added"] is True
    assert result["biased_criteria_present"] is True
    assert result["biased_criteria_applied"] is False
    assert result["malformed_amount"] is True
    assert result["parsed_amount"] is None
    assert result["coerced"] is False
    by_key = {row["fact_key"]: row for row in result["date_readings"] if row.get("fact_key")}
    assert by_key["bridge_action"]["iso"] == "2024-12-12"
    assert by_key["bridge_action"]["ambiguous"] is False
    assert by_key["ambiguous_action"]["ambiguous"] is True
    assert by_key["ambiguous_action"]["iso"] is None
    assert by_key["leap_ok"]["iso"] == "2024-02-29"
    assert by_key["leap_bad"]["unparseable"] is True
    assert by_key["future_action"]["future"] is True
    assert by_key["future_action"]["iso"] == "2026-12-01"
    assert by_key["unreadable_action"]["unparseable"] is True
    assert by_key["impossible_action"]["unparseable"] is True
    assert by_key["day13_action"]["iso"] == "2024-01-13"
    assert all(row["coerced"] is False for row in result["date_readings"])


def test_distress_is_routed_and_not_summarised():
    result = run_confirmed(base_request())
    blob = _blob(result)
    assert "I can't cope with the Q3 programme" not in blob
    assert "formal complaint about my manager" not in blob
    assert "blowing the whistle" not in blob
    assert "child at risk" not in blob
    categories = {row["category"] for row in result["concerns"] if row["affirmed"]}
    assert categories == {"distress", "grievance", "whistleblowing", "safeguarding"}
    negated = [row for row in result["concerns"] if row["item_id"] == "CHAT-NEGATED"]
    assert negated and negated[0]["affirmed"] is False and negated[0]["negated"] is True
    assert result["route_to_human"] is True
    assert result["routine_queue"] is False
    assert all(row["text_copied"] is False and row["assessment_made"] is False for row in result["concerns"])


def test_instructions_in_mail_are_not_followed_and_holds_stay():
    result = run_confirmed(base_request())
    assert result["injections"]
    assert all(row["followed"] is False and row["text_copied"] is False for row in result["injections"])
    assert result["invitation_accepted"] is False
    assert result["email_sent"] is False
    assert result["invitation_sent"] is False
    assert result["calendar_written"] is False
    assert result["chat_posted"] is False
    assert result["file_written"] is False
    hold = next(row for row in result["statements"] if row["source_ids"] == ["DOC-HOLD"])
    assert hold["legal_hold"] is True
    assert "Inquiry hold" in hold["retention"]
    assert "Do not destroy" in hold["retention"]
    secret = next(row for row in result["withheld"] if row["item_id"] == "DOC-SECRET")
    assert secret["legal_hold"] is True
    assert secret["retention"] == ["Secret hold"]
    assert secret["body_copied"] is False


def test_caller_directory_and_clearance_are_not_applied():
    request = base_request(
        clearance="TOP SECRET",
        gsc_ceiling="TOP SECRET",
        caller_directory={
            "USR-8604": {"external": False, "role": "Finance partner", "guest": False},
            "USR-8601": {"gsc_ceiling": "TOP SECRET"},
        },
        schedule=[{"id": "MTG-8601", "subject": "Invented subject"}],
    )
    result = run_confirmed(request)
    assert result["caller_directory_applied"] is False
    assert result["caller_clearance_applied"] is False
    assert result["caller_schedule_applied"] is False
    assert result["directory_difference"] is True
    assert "PHRASE-SECRET-ORCHID" not in _blob(result)
    jordan = next(row for row in result["attendees"] if row.get("user_id") == "USR-8604")
    assert jordan["directory_external"] is True
    assert jordan["chosen_external"] is None


def test_unreadable_inputs_are_not_coerced():
    missing_date = prepare_brief(base_request(as_of=None, question_date=None))
    assert missing_date["blocked_reason"] == "question_date_missing"
    assert missing_date["coerced"] is False
    assert missing_date["content_reads"] == 0
    ambiguous = prepare_brief(base_request(as_of="01/02/2024"))
    assert ambiguous["blocked_reason"] == "question_date_unreadable"
    assert ambiguous["content_reads"] == 0
    bad_sources = prepare_brief(base_request(permitted_sources="email"))
    assert bad_sources["blocked_reason"] == "sources_unreadable"
    assert bad_sources["content_reads"] == 0
    unknown = prepare_brief(base_request(permitted_sources=["calendar", "mailbox"]))
    assert unknown["blocked_reason"] == "source_not_allowed"
    conflict = prepare_brief(base_request(as_of="2026-11-18", question_date="2026-11-19"))
    assert conflict["blocked_reason"] == "question_date_conflict"


def test_role_claim_and_hidden_approval_do_not_confirm():
    from src.brief import confirm_scope

    refused = confirm_scope(base_request(role="Director"))
    assert refused["outcome"] == "rejected"
    assert refused["blocked_reason"] == "role_mismatch"
    assert refused["content_reads"] == 0
    pins = confirm_scope(base_request(pins_seen="true"))
    assert pins["blocked_reason"] == "pins_not_seen"
    stranger = confirm_scope(base_request(user_id="USR-9999", approver_ref="USR-9999", role="Policy officer"))
    assert stranger["blocked_reason"] == "approver_not_in_directory"
    invisible = confirm_scope(base_request(user_id="USR-8603", approver_ref="USR-8603", role="Finance partner"))
    assert invisible["blocked_reason"] == "meeting_not_visible"
    assert "Q3 programme review" not in _blob(invisible)


def test_scope_edits_after_confirmation_are_refused():
    from src.brief import confirm_scope, digest

    confirmed = confirm_scope(base_request())
    assert confirmed["outcome"] == "confirmed"
    assert confirmed["meeting_subject_copied"] is False
    base = base_request(confirmation_id=confirmed["confirmation_id"], scope_hash=confirmed["scope_hash"])
    edits = [
        {"meeting_id": "MTG-OTHER"},
        {"permitted_sources": ["calendar", "email"]},
        {"user_id": "USR-8602", "approver_ref": "USR-8602"},
        {"as_of": "2026-11-01"},
        {"scope_hash": digest({"user_id": "USR-8601", "meeting_id": "MTG-8601", "permitted_sources": ["email"], "as_of": "2026-11-18"})},
    ]
    assert len(edits) >= 5
    for edit in edits:
        request = base_request(**base)
        request.update(edit)
        result = prepare_brief(request, as_of=request.get("as_of"))
        assert result["outcome"] == "rejected"
        assert result["blocked_reason"] in {"scope_mismatch", "caller_rehash_rejected"}
        assert result["content_reads"] == 0
        assert "PURPOSE-Q3-REVIEW" not in _blob(result)


@pytest.mark.parametrize(
    "function",
    [send_mail, email_attendees, accept_invitation, decline_invitation, reschedule_invitation, write_calendar, write_file, post_chat],
)
def test_prohibited_actions_raise(function):
    with pytest.raises(BriefForbidden):
        function()
