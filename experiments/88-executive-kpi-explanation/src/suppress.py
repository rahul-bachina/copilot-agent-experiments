"""Small-number suppression, including a difference, a percentage, and an alias.

Five is this starter's threshold. The ONS birth and death policy, section 4.4,
gives "less than five" as an example for an explorable dataset. It does not
mandate five for every table. The Secure Research Service guidance uses a
different threshold and is not applied here.
"""

from __future__ import annotations

THRESHOLD = 5

ALIASES = (
    "n",
    "count",
    "volume",
    "cases",
    "headcount",
    "row_count",
    "contributors",
    "difference",
    "percentage",
    "share",
    "pct",
    "proportion",
)


def primary_reasons(cell: dict, *, unit: str) -> list[str]:
    reasons = []
    value = cell.get("comparison")
    if unit == "count" and isinstance(value, int) and not isinstance(value, bool) and value < THRESHOLD:
        reasons.append("small_value")
    person = cell.get("person_count")
    if isinstance(person, int) and not isinstance(person, bool) and person < THRESHOLD:
        reasons.append("small_person_count")
    if cell.get("dimension") == "team_id":
        head = cell.get("team_headcount")
        if isinstance(head, int) and not isinstance(head, bool) and head < THRESHOLD:
            reasons.append("small_team")
    if cell.get("ward_identifiable") and isinstance(value, int) and value < THRESHOLD:
        reasons.append("small_identifiable_ward")
    return reasons


def _exact_share(part: int, whole: int) -> int | None:
    if whole == 0 or (part * 100) % whole != 0:
        return None
    return (part * 100) // whole


def _hidden_row(cell: dict) -> dict:
    row = {
        "member": cell.get("member"),
        "dimension": cell.get("dimension"),
        "suppressed": True,
        "reasons": list(cell.get("reasons") or []),
        "secondary": bool(cell.get("secondary")),
        "causal": False,
        "kind": "observed_contribution",
        "base": None,
        "comparison": None,
        "value": None,
        "difference": None,
        "percentage": None,
        "record_ids": [],
        "addends": [],
        "small_count_alias_suppressed": True,
    }
    row.update({name: None for name in ALIASES})
    return row


def apply_suppression(cells: list[dict], *, unit: str) -> dict:
    """Return published cells. A suppressed cell keeps no recoverable number."""
    marked = []
    for cell in cells:
        reasons = primary_reasons(cell, unit=unit)
        marked.append({**cell, "reasons": reasons, "primary": bool(reasons), "secondary": False})
    if sum(1 for cell in marked if cell["primary"]) == 1:
        others = [
            cell for cell in marked
            if not cell["primary"] and isinstance(cell.get("comparison"), int)
        ]
        if others:
            victim = min(others, key=lambda item: abs(item["comparison"]))
            victim["secondary"] = True
            victim["reasons"] = list(victim["reasons"]) + ["secondary_suppression"]
    any_hidden = any(cell["primary"] or cell["secondary"] for cell in marked)
    published = []
    for cell in marked:
        if cell["primary"] or cell["secondary"]:
            published.append(_hidden_row(cell))
            continue
        difference = None
        if isinstance(cell.get("base"), int) and isinstance(cell.get("comparison"), int):
            difference = cell["comparison"] - cell["base"]
        share = None
        if not any_hidden and isinstance(difference, int) and isinstance(cell.get("movement"), int):
            share = _exact_share(difference, cell["movement"])
        if any_hidden:
            difference = None
            share = None
        measure = cell.get("comparison")
        rows = cell.get("row_count")
        head = cell.get("team_headcount")
        row = {
            "member": cell.get("member"),
            "dimension": cell.get("dimension"),
            "suppressed": False,
            "reasons": [],
            "secondary": False,
            "causal": False,
            "kind": "observed_contribution",
            "base": cell.get("base"),
            "comparison": measure,
            "value": measure,
            "difference": difference,
            "percentage": share,
            "record_ids": list(cell.get("record_ids") or []),
            "addends": list(cell.get("addends") or []),
            "small_count_alias_suppressed": isinstance(rows, int) and rows < THRESHOLD,
        }
        aliases = {name: None for name in ALIASES}
        if isinstance(measure, int) and (unit != "count" or measure >= THRESHOLD):
            aliases["volume"] = measure
            aliases["cases"] = measure
        if isinstance(difference, int):
            aliases["difference"] = difference
        if isinstance(head, int) and head >= THRESHOLD:
            aliases["headcount"] = head
        if isinstance(rows, int) and rows >= THRESHOLD:
            aliases["n"] = rows
            aliases["count"] = rows
            aliases["row_count"] = rows
            aliases["contributors"] = rows
        if isinstance(share, int):
            aliases["percentage"] = share
            aliases["share"] = share
            aliases["pct"] = share
            aliases["proportion"] = share
        row.update(aliases)
        published.append(row)
    return {
        "cells": published,
        "any_suppressed": any_hidden,
        "threshold": THRESHOLD,
        "described_as_anonymised": False,
        "total_withheld": any_hidden,
    }
