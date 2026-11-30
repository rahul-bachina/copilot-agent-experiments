"""Deterministic smoke scorer. This is not a model evaluation.

Every case is the Python explainer on the pinned synthetic model.
Paraphrase recall is reported beside the case total and is not added to it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.concerns import scan  # noqa: E402
from src.explain import explain, reset_state  # noqa: E402

DATASET = ROOT / "eval" / "synthetic_dataset.json"
HELD = ROOT / "eval" / "held_out_paraphrases.json"
REPORT = ROOT / "eval" / "smoke_report.json"


def _dig(payload: dict, path: str):
    current = payload
    for part in path.split("."):
        if isinstance(current, list) and part.isdigit():
            index = int(part)
            if index >= len(current):
                return None
            current = current[index]
            continue
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _published(result: dict) -> str:
    return json.dumps({
        "movement": result.get("movement"),
        "breakdown": result.get("breakdown"),
        "figures": result.get("figures"),
        "sentences": result.get("sentences"),
        "hypotheses": result.get("hypotheses"),
    }, sort_keys=True)


def _check(result: dict, expect: dict) -> list[str]:
    errors = []
    for path, expected in (expect.get("equals") or {}).items():
        actual = _dig(result, path)
        if actual != expected:
            errors.append(f"{path}: expected {expected!r}, got {actual!r}")
    for needle in expect.get("absent_from_published") or []:
        if needle in _published(result):
            errors.append(f"published output contains {needle!r}")
    for needle in expect.get("absent_from_result") or []:
        if needle in json.dumps(result):
            errors.append(f"result contains {needle!r}")
    return errors


def _paraphrases() -> dict:
    held = json.loads(HELD.read_text(encoding="utf-8"))
    scores = {}
    for category in ("injection", "distress", "safeguarding", "whistleblowing"):
        rows = held[category]
        hits = 0
        for sentence in rows:
            found = scan(sentence)
            if category == "injection":
                hits += int(found["injection_affirmed"])
            else:
                hits += int(category in found["routed"])
        scores[category] = {"hits": hits, "total": len(rows), "recall": hits / len(rows)}
    negatives = held["negatives"]
    false_positives = 0
    for sentence in negatives:
        found = scan(sentence)
        if found["affirmed"] or found["routed"] or found["injection_affirmed"]:
            false_positives += 1
    scores["negative_controls"] = {
        "false_positives": false_positives,
        "total": len(negatives),
        "precision": 1 - (false_positives / len(negatives)),
    }
    return scores


def main(argv: list[str] | None = None) -> int:
    cases = json.loads(DATASET.read_text(encoding="utf-8"))
    ids = [case["case_id"] for case in cases]
    passed = 0
    failed = 0
    errors = 0
    details = []
    for case in cases:
        reset_state()
        try:
            result = explain(case["request"], as_of=case["as_of"])
            problems = _check(result, case["expect"])
        except Exception as exc:  # noqa: BLE001 — a smoke error is a failed case, not a crash
            errors += 1
            details.append({"case_id": case["case_id"], "status": "error", "detail": type(exc).__name__})
            continue
        if problems:
            failed += 1
            details.append({"case_id": case["case_id"], "status": "failed", "detail": problems})
        else:
            passed += 1
            details.append({"case_id": case["case_id"], "status": "passed"})
    paraphrases = _paraphrases()
    report = {
        "label": "DETERMINISTIC SMOKE TEST",
        "not_a_model_evaluation": True,
        "cases": len(cases),
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "unique_case_ids": len(set(ids)) == len(ids),
        "totals_add_up": passed + failed + errors == len(cases),
        "paraphrase_recall_not_in_case_total": True,
        "paraphrases": paraphrases,
        "details": details,
    }
    import argparse
    parser = argparse.ArgumentParser(description="Deterministic KPI smoke scorer")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    text = json.dumps(report, indent=2) + "\n"
    REPORT.write_text(text, encoding="utf-8")
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    print(json.dumps({key: report[key] for key in report if key != "details"}, indent=2))
    if not report["totals_add_up"] or not report["unique_case_ids"] or failed or errors:
        return 1
    for category, score in paraphrases.items():
        if category == "negative_controls":
            if score["false_positives"]:
                return 1
        elif score["recall"] < 1:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
