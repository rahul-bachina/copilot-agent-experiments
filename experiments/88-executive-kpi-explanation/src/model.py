"""Load the pinned synthetic semantic model. A caller copy is not this model."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures"
MODEL = FIXTURES / "model"

DIMENSIONS = ("service_id", "ward_id", "team_id", "channel")


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def read_parquet(path: Path) -> list[dict]:
    import pyarrow.parquet as pq

    table = pq.read_table(path)
    rows = table.to_pylist()
    return [{key: "" if value is None else str(value) for key, value in row.items()} for row in rows]


def load_pinned() -> dict:
    directory = json.loads((FIXTURES / "directory.json").read_text(encoding="utf-8"))
    glossary = json.loads((FIXTURES / "glossary.json").read_text(encoding="utf-8"))
    wards_csv = read_csv(MODEL / "dim_ward.csv")
    wards_parquet = read_parquet(MODEL / "dim_ward.parquet")
    return {
        "directory": directory,
        "glossary": glossary,
        "facts": read_csv(MODEL / "fact_service_month.csv"),
        "services": read_csv(MODEL / "dim_service.csv"),
        "teams": read_csv(MODEL / "dim_team.csv"),
        "wards_csv": wards_csv,
        "wards_parquet": wards_parquet,
        "ward_conflict": _canon(wards_csv) != _canon(wards_parquet),
        "targets": read_csv(FIXTURES / "targets.csv"),
        "source": "pinned",
    }


def _canon(rows: list[dict]) -> str:
    normalised = [{key: row.get(key, "") for key in sorted(set().union(*rows))} for row in rows] if rows else []
    return json.dumps(normalised, sort_keys=True)


def metric_by_id(model: dict, metric_id: str) -> dict | None:
    for metric in model["glossary"]["metrics"]:
        if metric["metric_id"] == metric_id:
            return metric
    return None


def users_by_ref(model: dict) -> dict[str, dict]:
    found = {}
    for row in model["directory"]["users"]:
        found[row["ref"]] = row
    for row in model["directory"]["owners"]:
        found[row["ref"]] = row
    return found
