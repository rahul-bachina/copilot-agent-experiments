"""Shared request helper. Every test uses the pinned fixtures, not caller tables."""

import json
from pathlib import Path

from src.explain import explain, reset_state

ROOT = Path(__file__).resolve().parents[1]
AS_OF = "2026-06-15"
QUESTION_DATE = "2026-06-15"


def ask(metric_id, base, comparison, user="USR-8801", dimensions=None, question=None, extra=None, as_of=AS_OF):
    reset_state()
    request = {
        "synthetic": True,
        "question": question or "Why did this metric change?",
        "metric_id": metric_id,
        "user_ref": user,
        "base_period": base,
        "comparison_period": comparison,
        "question_date": QUESTION_DATE,
    }
    if dimensions is not None:
        request["breakdown_dimensions"] = dimensions
    if extra:
        request.update(extra)
    return explain(request, as_of=as_of)


def load_facts():
    rows = []
    with (ROOT / "fixtures" / "model" / "fact_service_month.csv").open(encoding="utf-8") as handle:
        import csv
        rows.extend(csv.DictReader(handle))
    return rows


def published_numbers(result) -> list:
    found = []
    movement = result.get("movement") or {}
    for key in ("base_total", "comparison_total", "difference"):
        if isinstance(movement.get(key), int):
            found.append(movement[key])
    for cell in result.get("breakdown") or []:
        if cell.get("suppressed"):
            continue
        for key in ("base", "comparison", "difference", "value"):
            if isinstance(cell.get(key), int):
                found.append(cell[key])
    for figure in (result.get("figures") or {}).values():
        if isinstance(figure, dict) and isinstance(figure.get("value"), int):
            found.append(figure["value"])
            for addend in figure.get("addends") or []:
                if isinstance(addend.get("value"), int):
                    found.append(addend["value"])
    return found
