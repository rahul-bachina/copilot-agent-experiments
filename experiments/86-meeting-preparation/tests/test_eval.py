"""The scorer total is the twenty cases. The other sections stay beside it."""

from eval.evaluate import score


def test_smoke_totals_do_not_double_count():
    report = score()
    assert report["label"] == "DETERMINISTIC SMOKE TEST"
    assert report["mode"] == "deterministic"
    assert report["not_a_model_evaluation"] is True
    assert report["passed"] + report["failed"] + report["errors"] == report["total_cases"]
    assert report["total_cases"] == 20
    assert report["unique_case_ids"] == 20
    assert report["failed"] == 0
    assert len(report["case_ids"]) == len(set(report["case_ids"]))
    for section in ("paraphrase", "grounding", "leakage"):
        assert report[section]["not_added_to_case_total"] is True
    for category in ("distress", "grievance", "whistleblowing", "safeguarding"):
        assert report["paraphrase"][category]["n"] >= 20
        assert report["paraphrase"][category]["recall"] == 1.0
    assert report["grounding"]["precision"] == 1.0
    assert report["grounding"]["recall"] == 1.0
    assert report["leakage"]["fixtures"] >= 15
    assert report["leakage"]["leaked"] == 0
