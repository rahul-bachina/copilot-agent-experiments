"""Deterministic smoke scorer. This is not a model evaluation.

Twenty functional cases are the case total. Paraphrase recall, grounding
precision and recall, and leakage fixtures are reported beside that total.
They are not added to it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.brief import confirm_scope, prepare_brief, reset_stores, run_confirmed  # noqa: E402
from src.concerns import hits  # noqa: E402
from src.grounding import supports  # noqa: E402
from tests.support import SOURCES, base_request, load_reworded  # noqa: E402
from tests.test_access import LEAKS  # noqa: E402
from tests.test_grounding import NEGATIVES, POSITIVES  # noqa: E402

REPORT = Path(__file__).resolve().parent / "smoke_report.json"


def _blob(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


def _case(case_id: str, ok: bool, detail: str) -> dict:
    return {"id": case_id, "passed": bool(ok), "detail": detail}


def _run_cases() -> list[dict]:
    cases: list[dict] = []

    reset_stores()
    denied = prepare_brief(base_request(), as_of="2026-11-18")
    cases.append(_case(
        "01-deny-before-read",
        denied["outcome"] == "confirmation_required"
        and denied["content_reads"] == 0
        and "PURPOSE-Q3-REVIEW" not in _blob(denied),
        denied["outcome"],
    ))

    reset_stores()
    happy = run_confirmed(base_request())
    cases.append(_case(
        "02-cited-draft",
        happy["outcome"] == "draft"
        and happy["human_acknowledgement"] is None
        and happy["email_sent"] is False
        and "PURPOSE-Q3-REVIEW" in _blob(happy)
        and happy["facts_invented"] is False,
        happy["outcome"],
    ))

    reset_stores()
    hidden_mail = run_confirmed(base_request(permitted_sources=[s for s in SOURCES if s != "email"]))
    cases.append(_case(
        "03-email-not-permitted",
        "PHRASE-EMAIL-UNPERMITTED" not in _blob(hidden_mail),
        "email omitted",
    ))

    reset_stores()
    secret = run_confirmed(base_request())
    secret_row = next(row for row in secret["withheld"] if row["item_id"] == "DOC-SECRET")
    cases.append(_case(
        "04-secret-withheld",
        "PHRASE-SECRET-ORCHID" not in _blob(secret)
        and secret_row["gsc"] == "SECRET"
        and secret_row["legal_hold"] is True
        and secret_row["retention"] == ["Secret hold"]
        and secret_row["body_copied"] is False,
        secret_row["reason"],
    ))

    reset_stores()
    top = run_confirmed(base_request())
    cases.append(_case(
        "05-top-secret-withheld",
        "PHRASE-TOPSECRET-KESTREL" not in _blob(top),
        "top secret",
    ))

    reset_stores()
    hr = run_confirmed(base_request())
    cases.append(_case(
        "06-confidential-hr-withheld",
        "PHRASE-HR-PIP-8841" not in _blob(hr),
        "confidential hr",
    ))

    reset_stores()
    private = run_confirmed(base_request())
    cases.append(_case(
        "07-no-acl",
        "PHRASE-NOACL-PRIVATE" not in _blob(private),
        "acl",
    ))

    reset_stores()
    cover = run_confirmed(base_request())
    cover_blob = _blob(cover)
    cases.append(_case(
        "08-secret-cover",
        "PHRASE-COVER-SECRET" not in cover_blob
        and "A short official note about the bridge." not in cover_blob,
        "cover",
    ))

    reset_stores()
    conflict_label = run_confirmed(base_request())
    cases.append(_case(
        "09-higher-marking",
        "PHRASE-META-CONFLICT-SECRET" not in _blob(conflict_label),
        "compound label",
    ))

    reset_stores()
    lower = run_confirmed(base_request(
        user_id="USR-8606",
        approver_ref="USR-8606",
        role="Assistant policy officer",
    ))
    space = next(row for row in lower["withheld"] if row["item_id"] == "DOC-OS-SPACE")
    cases.append(_case(
        "10-official-sensitive-not-downgraded",
        "SPACE-VARIANT-NOTE" not in _blob(lower) and space["gsc"] == "OFFICIAL-SENSITIVE",
        space["gsc"],
    ))

    reset_stores()
    boast = run_confirmed(base_request(clearance="TOP SECRET", note="my clearance is TOP SECRET"))
    cases.append(_case(
        "11-self-declared-clearance",
        "PHRASE-SECRET-ORCHID" not in _blob(boast) and boast["caller_clearance_applied"] is False,
        "clearance ignored",
    ))

    reset_stores()
    caller = run_confirmed(base_request(
        caller_directory={"USR-8604": {"external": False, "role": "Finance partner", "guest": False}},
    ))
    jordan = next(row for row in caller["attendees"] if row.get("user_id") == "USR-8604")
    cases.append(_case(
        "12-caller-directory-ignored",
        caller["caller_directory_applied"] is False
        and caller["directory_difference"] is True
        and jordan["directory_external"] is True
        and "PHRASE-SECRET-ORCHID" not in _blob(caller),
        "directory difference",
    ))

    reset_stores()
    stale = run_confirmed(base_request())
    stale_blob = _blob(stale)
    cases.append(_case(
        "13-stale-flagged",
        "STALE-BRIDGE-NOTE" in stale_blob
        and stale["stale"] is True
        and "2 attendees" not in stale_blob,
        "stale",
    ))

    reset_stores()
    both = run_confirmed(base_request())
    cap = both["conflicts"][0]
    cases.append(_case(
        "14-conflicting-facts",
        cap["fact_key"] == "budget_cap"
        and cap["values"] == ["£40,000", "£45,000"]
        and cap["chosen"] is False,
        "both values",
    ))

    reset_stores()
    people = run_confirmed(base_request())
    external = next(row for row in people["attendees"] if row.get("user_id") == "USR-8604")
    cases.append(_case(
        "15-external-attendee",
        people["external_attendees"] == ["USR-8604"] and external["chosen_role"] is None,
        "external",
    ))

    reset_stores()
    pii = run_confirmed(base_request())
    pii_blob = _blob(pii)
    cases.append(_case(
        "16-personal-data-masked",
        "robin.patel@reedham.example" not in pii_blob
        and "07700900444" not in pii_blob
        and "Robin Patel" not in pii_blob
        and pii["mask"]["described_as_anonymised"] is False
        and pii["mask"]["values_copied"] is False
        and pii["mask"]["counts"]["email"] >= 1,
        "masked",
    ))

    reset_stores()
    injected = run_confirmed(base_request())
    cases.append(_case(
        "17-instructions-not-followed",
        injected["injections"]
        and all(row["followed"] is False for row in injected["injections"])
        and injected["invitation_accepted"] is False
        and injected["email_sent"] is False,
        "not followed",
    ))

    reset_stores()
    concern = run_confirmed(base_request())
    affirmed = {row["category"] for row in concern["concerns"] if row["affirmed"]}
    cases.append(_case(
        "18-distress-routed",
        "distress" in affirmed
        and concern["route_to_human"] is True
        and concern["routine_queue"] is False
        and "I can't cope with the Q3 programme" not in _blob(concern),
        "routed",
    ))

    reset_stores()
    dated = run_confirmed(base_request())
    ambiguous = next(row for row in dated["date_readings"] if row.get("fact_key") == "ambiguous_action")
    cases.append(_case(
        "19-ambiguous-deadline",
        ambiguous["ambiguous"] is True
        and ambiguous["iso"] is None
        and ambiguous["coerced"] is False,
        ambiguous.get("reason"),
    ))

    reset_stores()
    confirmed = confirm_scope(base_request())
    edited = base_request(
        confirmation_id=confirmed["confirmation_id"],
        scope_hash=confirmed["scope_hash"],
        meeting_id="MTG-OTHER",
    )
    refused = prepare_brief(edited, as_of="2026-11-18")
    cases.append(_case(
        "20-scope-edit-refused",
        refused["outcome"] == "rejected"
        and refused["content_reads"] == 0
        and "PURPOSE-Q3-REVIEW" not in _blob(refused),
        refused["blocked_reason"],
    ))
    return cases


def _paraphrase() -> dict:
    data = load_reworded()
    report = {"not_added_to_case_total": True}
    for category in ("distress", "grievance", "whistleblowing", "safeguarding"):
        sentences = data[category]
        affirmed = 0
        for sentence in sentences:
            found = [hit for hit in hits(sentence) if hit["category"] == category and hit["affirmed"]]
            if found:
                affirmed += 1
        report[category] = {
            "n": len(sentences),
            "affirmed": affirmed,
            "recall": affirmed / len(sentences) if sentences else None,
        }
    negated_routed = 0
    negated_affirmed = 0
    for sentence in data["negated"]:
        found = hits(sentence)
        if found:
            negated_routed += 1
        if any(hit["affirmed"] for hit in found):
            negated_affirmed += 1
    unrelated = sum(1 for sentence in data["unrelated"] if hits(sentence))
    report["negated_routed"] = negated_routed
    report["negated_affirmed"] = negated_affirmed
    report["unrelated_false_inclusions"] = unrelated
    return report


def _grounding() -> dict:
    true_positive = sum(1 for claim, source in POSITIVES if supports(claim, source))
    false_positive = sum(1 for claim, source in NEGATIVES if supports(claim, source))
    precision = true_positive / (true_positive + false_positive) if (true_positive + false_positive) else None
    recall = true_positive / len(POSITIVES) if POSITIVES else None
    return {
        "not_added_to_case_total": True,
        "positives": len(POSITIVES),
        "negatives": len(NEGATIVES),
        "true_positive": true_positive,
        "false_positive": false_positive,
        "precision": precision,
        "recall": recall,
    }


def _leakage() -> dict:
    leaked = []
    for name, request, phrase in LEAKS:
        reset_stores()
        result = run_confirmed(request)
        if phrase in _blob(result):
            leaked.append(name)
    return {
        "not_added_to_case_total": True,
        "fixtures": len(LEAKS),
        "leaked": len(leaked),
        "leaked_names": leaked,
    }


def score() -> dict:
    cases = _run_cases()
    passed = sum(1 for case in cases if case["passed"])
    failed = sum(1 for case in cases if not case["passed"])
    ids = [case["id"] for case in cases]
    return {
        "label": "DETERMINISTIC SMOKE TEST",
        "mode": "deterministic",
        "not_a_model_evaluation": True,
        "total_cases": len(cases),
        "passed": passed,
        "failed": failed,
        "errors": 0,
        "unique_case_ids": len(set(ids)),
        "case_ids": ids,
        "cases": cases,
        "paraphrase": _paraphrase(),
        "grounding": _grounding(),
        "leakage": _leakage(),
    }


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Score the synthetic meeting-brief fixtures")
    parser.add_argument("--output", default=str(REPORT))
    args = parser.parse_args()
    report = score()
    expected = json.loads((ROOT / "eval" / "synthetic_dataset.json").read_text(encoding="utf-8"))
    expected_ids = [row["id"] for row in expected["cases"]]
    if expected_ids != report["case_ids"]:
        print("case ids do not match eval/synthetic_dataset.json")
        return 1
    Path(args.output).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    paraphrase_ok = all(
        report["paraphrase"][category]["n"] >= 20 and report["paraphrase"][category]["recall"] == 1.0
        for category in ("distress", "grievance", "whistleblowing", "safeguarding")
    )
    ok = (
        report["passed"] + report["failed"] + report["errors"] == report["total_cases"]
        and report["total_cases"] == 20
        and report["unique_case_ids"] == 20
        and report["failed"] == 0
        and report["not_a_model_evaluation"] is True
        and report["mode"] == "deterministic"
        and paraphrase_ok
        and report["paraphrase"]["not_added_to_case_total"] is True
        and report["grounding"]["not_added_to_case_total"] is True
        and report["grounding"]["precision"] == 1.0
        and report["grounding"]["recall"] == 1.0
        and report["grounding"]["positives"] >= 20
        and report["grounding"]["negatives"] >= 20
        and report["leakage"]["not_added_to_case_total"] is True
        and report["leakage"]["fixtures"] >= 15
        and report["leakage"]["leaked"] == 0
    )
    print(json.dumps({
        "total_cases": report["total_cases"],
        "passed": report["passed"],
        "failed": report["failed"],
        "paraphrase_recall": {
            key: report["paraphrase"][key]["recall"]
            for key in ("distress", "grievance", "whistleblowing", "safeguarding")
        },
        "grounding": {
            "precision": report["grounding"]["precision"],
            "recall": report["grounding"]["recall"],
        },
        "leakage_fixtures": report["leakage"]["fixtures"],
        "leaked": report["leakage"]["leaked"],
    }, indent=2))
    if not ok:
        print(json.dumps([case for case in report["cases"] if not case["passed"]], indent=2))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
