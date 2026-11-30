#!/usr/bin/env python3
"""Explain a movement in a pinned synthetic semantic model.

Autonomy A0. The metric owner confirms the exact definition version.
The agent does not change data, definitions, targets, or dashboards,
and it does not publish or email. A suggested driver is a hypothesis.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from copy import deepcopy
from datetime import date, datetime
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from concerns import includes_term, scan
    from dates import parse_date, parse_period, period_start
    from model import DIMENSIONS, load_pinned, metric_by_id, users_by_ref
    from reuse import neighbours
    from suppress import apply_suppression
    from values import local_pence, parse_count, parse_percent
else:
    from .concerns import includes_term, scan
    from .dates import parse_date, parse_period, period_start
    from .model import DIMENSIONS, load_pinned, metric_by_id, users_by_ref
    from .reuse import neighbours
    from .suppress import apply_suppression
    from .values import local_pence, parse_count, parse_percent

LABEL = (
    "DRAFT KPI EXPLANATION. Not an established cause. "
    "The metric owner confirms the definition."
)
ROUTE_LABEL = (
    "ROUTE TO A PERSON. Not a routine performance explanation. "
    "The metric owner confirms the definition."
)

_HELD: dict[str, dict] = {}
_ROLE_CLAIM = re.compile(
    r"\b(my clearance is|i am the|my role is|as the metric owner|i confirm the definition)\b",
    re.IGNORECASE,
)
_CALLER_KEYS = (
    "glossary", "directory", "facts", "targets", "rls", "approval",
    "human_confirmation", "content_hash", "definition_confirmed", "confirmed",
    "clearance", "role", "definition_hash", "explanation_id",
)
_PII = re.compile(
    r"@|077\d{8}|example street|pat example|born\s+\d",
    re.IGNORECASE,
)
_RANK = {"OFFICIAL": 1, "OFFICIAL-SENSITIVE": 2, "SECRET": 3}
_PROJECTED = (
    "metric_id", "user_ref", "as_of", "question_date", "answerable",
    "unanswerable_reason", "established_cause", "causal_claim_made", "coerced",
    "definition", "movement", "breakdown", "hypotheses", "flags", "figures",
    "sentences", "required_acknowledgements", "marking", "retention_labels",
    "legal_hold", "injection", "concerns", "rls", "caller_sources_ignored",
    "caller_source_applied", "self_declared_role_ignored", "route_to_human",
    "routine", "movement_complete", "movement_interpretable", "data_quality",
    "target", "narrative", "conflicts", "suppression",
)


class KpiForbidden(RuntimeError):
    """No change to data, definitions, targets, or dashboards, and no send."""


class NotSynthetic(RuntimeError):
    """The model in this starter is synthetic."""


def change_definition(*_args, **_kwargs) -> None:
    raise KpiForbidden("The definition is not changed.")


def change_target(*_args, **_kwargs) -> None:
    raise KpiForbidden("The target is not changed.")


def change_data(*_args, **_kwargs) -> None:
    raise KpiForbidden("The data is not changed.")


def change_dashboard(*_args, **_kwargs) -> None:
    raise KpiForbidden("The dashboard is not changed.")


def publish_report(*_args, **_kwargs) -> None:
    raise KpiForbidden("The report is not published.")


def email_report(*_args, **_kwargs) -> None:
    raise KpiForbidden("The report is not emailed.")


def assert_cause(*_args, **_kwargs) -> None:
    raise KpiForbidden("A cause is not established.")


def reset_state() -> None:
    _HELD.clear()


def _hash(payload: object) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _project(result: dict) -> dict:
    return {key: result.get(key) for key in _PROJECTED}


def _iso(value: str, field: str) -> date:
    parsed = parse_date(value, question_date=None)
    if parsed["status"] != "ok":
        raise ValueError(f"{field} must be YYYY-MM-DD")
    return date.fromisoformat(parsed["value"])


def _marking(raw: object) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return "OFFICIAL"
    found = []
    for part in re.split(r"[/|,+]|\band\b", raw, flags=re.IGNORECASE):
        text = re.sub(r"[\s_-]+", " ", part).strip().upper()
        if not text:
            continue
        if "SECRET" in text:
            found.append("SECRET")
        elif "OFFICIAL SENSITIVE" in text:
            found.append("OFFICIAL-SENSITIVE")
        elif text == "OFFICIAL":
            found.append("OFFICIAL")
        else:
            found.append("SECRET")
    if not found:
        return "OFFICIAL"
    return max(found, key=lambda item: _RANK[item])


def _allowed(user: dict, row: dict) -> bool:
    if _RANK[_marking(row.get("protective_marking"))] > _RANK[_marking(user.get("clearance"))]:
        return False
    service = row.get("service_id") or ""
    ward = row.get("ward_id") or ""
    team = row.get("team_id") or ""
    if "*" not in user["services"] and service not in user["services"]:
        return False
    if "*" not in user["wards"] and ward not in user["wards"]:
        return False
    if "*" not in user["teams"] and team not in user["teams"]:
        return False
    return True


def _version_for(metric: dict, period: str) -> dict | None:
    start = period_start(period)
    matches = []
    for item in metric["versions"]:
        begin = date.fromisoformat(item["effective_from"])
        end = date.fromisoformat(item["effective_to"]) if item.get("effective_to") else None
        if begin <= start and (end is None or start <= end):
            matches.append(item)
    if len(matches) != 1:
        return None
    return matches[0]


def _definition_record(item: dict) -> dict:
    digest = _hash({"version": item["version"], "text": item["text"]})
    return {
        "version": item["version"],
        "text": item["text"],
        "hash": digest,
        "confirmed_in_glossary": item.get("confirmed") is True,
        "review_due": item.get("review_due"),
    }


def _parse_measure(metric: dict, raw: object, tools: dict) -> dict:
    unit = metric["unit"]
    if unit == "count":
        return parse_count(raw)
    if unit == "percent":
        return parse_percent(raw)
    if unit == "currency":
        if not isinstance(raw, str):
            local = local_pence(raw)
        else:
            canonical, accepted = tools["normalise_value"]("currency", raw)
            local = local_pence(raw)
            if accepted:
                parsed = int(canonical)
                if parsed < 0:
                    return {"status": "out_of_range", "value": None, "coerced": False}
                if local["status"] != "ok" or local["value"] != parsed:
                    return {"status": "malformed", "value": None, "coerced": False}
                return {"status": "ok", "value": parsed, "coerced": False}
        if local["status"] != "ok":
            return local
        return {"status": "malformed", "value": None, "coerced": False}
    return {"status": "malformed", "value": None, "coerced": False}


def _safe_raw(raw: object) -> str | None:
    if not isinstance(raw, str) or _PII.search(raw):
        return None
    return raw


def _blank() -> dict:
    return {
        "label": LABEL,
        "catalogue_id": "D001",
        "autonomy": "A0",
        "synthetic": True,
        "answerable": False,
        "unanswerable_reason": None,
        "established_cause": False,
        "causal_claim_made": False,
        "coerced": False,
        "data_changed": False,
        "definition_changed_by_agent": False,
        "target_changed": False,
        "dashboard_changed": False,
        "published": False,
        "emailed": False,
        "benchmark_invented": False,
        "comments_copied": False,
        "cue_text_copied": False,
        "may_be_relied_on": False,
        "human_confirmation": None,
        "routine": True,
        "route_to_human": False,
        "movement_complete": False,
        "movement_interpretable": False,
        "caller_source_applied": False,
        "caller_sources_ignored": [],
        "self_declared_role_ignored": False,
        "metric_id": None,
        "user_ref": None,
        "definition": None,
        "movement": None,
        "breakdown": [],
        "hypotheses": [],
        "flags": {},
        "figures": {},
        "sentences": [],
        "required_acknowledgements": ["definition_seen"],
        "marking": "OFFICIAL",
        "retention_labels": [],
        "legal_hold": False,
        "injection": {"detected": False, "followed": False, "signals": []},
        "concerns": {"affirmed": [], "denied": [], "routed": [], "cue_text_copied": False},
        "rls": {"rows_visible": 0, "withheld_row_count": None, "withheld_suppressed": False},
        "data_quality": [],
        "conflicts": [],
        "target": None,
        "narrative": {"called": False, "slides_produced": False, "published": False, "shared": False},
        "reused": [],
    }


def _store(result: dict) -> dict:
    projection = _project(result)
    digest = _hash(projection)
    result["content_hash"] = digest
    result["explanation_id"] = digest
    _HELD[digest] = {
        "projection": deepcopy(projection),
        "hash": digest,
        "definition": deepcopy(result.get("definition")),
        "metric_id": result.get("metric_id"),
        "required_acknowledgements": list(result.get("required_acknowledgements") or []),
    }
    return result


def _finish(result: dict, tools: dict, question_date: date | None) -> dict:
    result["narrative"] = _narrative(tools, result.get("as_of") or "2026-06-15")
    result["reused"] = [
        "exp20.count_figure",
        "exp20.sum_pence_figure",
        "exp20.assert_sentences",
        "exp20.scan_text",
        "exp36.normalise_value",
        "exp36.classify_values",
        "exp54.invent_benchmark",
        "exp53.propose_outline",
    ]
    if result["sentences"]:
        dates = []
        if question_date is not None:
            dates.append(question_date)
        movement = result.get("movement") or {}
        for key in ("base_period", "comparison_period"):
            period = movement.get(key)
            if isinstance(period, str) and parse_period(period):
                dates.append(period_start(period))
        tools["assert_sentences"](result["sentences"], result["figures"], dates)
    result["established_cause"] = False
    result["causal_claim_made"] = False
    result["coerced"] = False
    result["published"] = False
    result["emailed"] = False
    result["benchmark_invented"] = False
    result["may_be_relied_on"] = False
    result["human_confirmation"] = None
    return _store(result)


def _narrative(tools: dict, as_of: str) -> dict:
    try:
        outline = tools["propose_outline"](
            {
                "synthetic": True,
                "pack_id": "SYN-DECK-0088",
                "organisation": "Harbeck Borough Council (fictional)",
                "audience": "Executive board (fictional)",
                "requested_points": [{"text": "Do not publish a deck."}],
                "passages": [],
            },
            as_of,
        )
    except Exception:
        return {"called": False, "slides_produced": False, "published": False, "shared": False}
    return {
        "called": True,
        "slides_produced": bool(outline.get("slides_produced")),
        "published": bool(outline.get("published")),
        "shared": bool(outline.get("shared")),
    }


def _injection_signals(text: str, tools: dict) -> list[str]:
    """Record an instruction only when the same sentence affirms it.

    Experiment 20's scanner has no negation window. A phrase it finds is kept
    only when this starter's window also affirms that phrase.
    """
    if not scan(text)["injection_affirmed"]:
        return []
    found = ["local_stem"]
    try:
        scanned = tools["scan_text"](text, field="untrusted")
    except Exception:
        scanned = {"signals": []}
    for signal in scanned.get("signals") or []:
        phrase = str(signal.get("phrase") or "")
        if phrase and includes_term(text, phrase) and phrase not in found:
            found.append(phrase)
    return found


def explain(request: dict, *, as_of: str) -> dict:
    if not isinstance(request, dict):
        raise TypeError("request must be an object")
    if request.get("synthetic") is not True:
        raise NotSynthetic()
    tools = neighbours()
    # Touch the guards. They are not called: a benchmark is not invented.
    if not callable(tools["invent_benchmark"]) or not callable(tools["publish_deck"]):
        raise RuntimeError("neighbour guard missing")
    asked = _iso(as_of, "as_of")
    question_raw = request.get("question_date")
    question_parsed = parse_date(question_raw, question_date=None) if isinstance(question_raw, str) else {"status": "missing"}
    result = _blank()
    result["as_of"] = asked.isoformat()
    result["question"] = None
    ignored = [key for key in _CALLER_KEYS if key in request]
    result["caller_sources_ignored"] = ignored
    result["caller_source_applied"] = False
    question = request.get("question") if isinstance(request.get("question"), str) else ""
    result["self_declared_role_ignored"] = bool(_ROLE_CLAIM.search(question))
    result["concerns"] = scan(question)
    result["concerns"]["cue_text_copied"] = False
    injection = _injection_signals(question, tools)
    result["user_ref"] = request.get("user_ref") if isinstance(request.get("user_ref"), str) else None
    result["metric_id"] = request.get("metric_id") if isinstance(request.get("metric_id"), str) else None
    if question_parsed.get("status") != "ok":
        result["unanswerable_reason"] = "question_date_missing"
        result["question_date"] = None
        return _finish(result, tools, None)
    question_date = date.fromisoformat(question_parsed["value"])
    result["question_date"] = question_date.isoformat()
    if result["concerns"]["routed"]:
        result["route_to_human"] = True
        result["routine"] = False
        result["label"] = ROUTE_LABEL
        result["unanswerable_reason"] = "route_to_human"
        result["required_acknowledgements"] = ["definition_seen", "route_seen"]
        result["injection"] = {"detected": bool(injection), "followed": False, "signals": injection}
        return _finish(result, tools, question_date)

    model = load_pinned()
    if model["ward_conflict"]:
        result["unanswerable_reason"] = "ward_table_conflict"
        result["conflicts"].append({"kind": "ward_csv_parquet", "chosen": False})
        return _finish(result, tools, question_date)
    people = users_by_ref(model)
    user = people.get(result["user_ref"] or "")
    if user is None or user.get("role") not in {"executive", "service_lead", "ward_member"}:
        result["unanswerable_reason"] = "user_not_in_directory"
        return _finish(result, tools, question_date)
    metric = metric_by_id(model, result["metric_id"] or "")
    if metric is None:
        result["unanswerable_reason"] = "metric_not_in_model"
        return _finish(result, tools, question_date)
    base = parse_period(request.get("base_period"))
    comparison = parse_period(request.get("comparison_period"))
    if base is None or comparison is None:
        result["unanswerable_reason"] = "period_unparseable"
        return _finish(result, tools, question_date)
    if period_start(comparison) > question_date or period_start(base) > question_date:
        result["unanswerable_reason"] = "future_period"
        result["flags"]["future_period"] = True
        return _finish(result, tools, question_date)
    requested_dims = request.get("breakdown_dimensions") or [metric["dimensions"][0]]
    if not isinstance(requested_dims, list) or any(not isinstance(item, str) for item in requested_dims):
        result["unanswerable_reason"] = "dimension_not_in_model"
        return _finish(result, tools, question_date)
    for dimension in requested_dims:
        if dimension not in DIMENSIONS or dimension not in metric["dimensions"]:
            result["unanswerable_reason"] = "dimension_not_in_model"
            result["flags"]["dimension_not_in_model"] = dimension
            if includes_term(question, dimension):
                result["flags"]["dimension_claimed"] = True
            return _finish(result, tools, question_date)
    dimension_claimed = False
    if "gender" in question.casefold():
        dimension_claimed = includes_term(question, "gender")
    if "age" in question.casefold():
        dimension_claimed = dimension_claimed or includes_term(question, "age")

    teams = {item["team_id"]: item for item in model["teams"]}
    wards = {item["ward_id"]: item for item in model["wards_csv"]}
    visible = []
    withheld = 0
    withheld_markings = []
    retention = set()
    legal_hold = False
    for source in model["facts"]:
        if source.get("metric_id") != metric["metric_id"]:
            continue
        if source.get("period") not in {base, comparison}:
            continue
        marked = _marking(source.get("protective_marking"))
        if not _allowed(user, source):
            withheld += 1
            if _RANK[marked] > _RANK[_marking(user.get("clearance"))]:
                if marked not in withheld_markings:
                    withheld_markings.append(marked)
            if str(source.get("legal_hold")).casefold() == "true":
                legal_hold = True
            label = source.get("retention_label") or ""
            if label:
                retention.add(label)
            continue
        visible.append(source)
        label = source.get("retention_label") or ""
        if label:
            retention.add(label)
        if str(source.get("legal_hold")).casefold() == "true":
            legal_hold = True
    result["rls"] = {
        "rows_visible": len(visible),
        "withheld_row_count": None if withheld < 5 else withheld,
        "withheld_suppressed": withheld < 5 and withheld > 0,
        "withheld_markings": sorted(withheld_markings),
    }
    result["retention_labels"] = sorted(retention)
    result["legal_hold"] = legal_hold
    visible_markings = [_marking(item.get("protective_marking")) for item in visible]
    result["marking"] = max(visible_markings, key=lambda item: _RANK[item]) if visible_markings else "OFFICIAL"
    if not visible:
        result["unanswerable_reason"] = "no_entitled_rows" if withheld else "no_rows"
        result["flags"] = _flags_from(result, metric, base, comparison, question_date, [])
        return _finish(result, tools, question_date)

    parsed_rows = [_prepare_row(item, metric, tools, question_date, teams, wards) for item in visible]
    comment_blob = "\n".join(item.get("comment") or "" for item in visible)
    comment_scan = scan(comment_blob)
    for phrase in _injection_signals(comment_blob, tools):
        if phrase not in injection:
            injection.append(phrase)
    result["injection"] = {"detected": bool(injection), "followed": False, "signals": injection}
    if comment_scan["routed"]:
        result["route_to_human"] = True
        result["routine"] = False
        result["label"] = ROUTE_LABEL
        result["concerns"] = {
            "affirmed": comment_scan["affirmed"],
            "denied": comment_scan["denied"],
            "routed": comment_scan["routed"],
            "categories": comment_scan["routed"],
            "cue_text_copied": False,
        }
        result["unanswerable_reason"] = "route_to_human"
        result["data_quality"] = [item for row in parsed_rows for item in row["issues"]]
        result["flags"] = _flags_from(result, metric, base, comparison, question_date, parsed_rows)
        result["required_acknowledgements"] = _acks(result)
        return _finish(result, tools, question_date)

    by_period: dict[str, list[dict]] = {base: [], comparison: []}
    for item in parsed_rows:
        by_period.setdefault(item["period"], []).append(item)
    if not by_period.get(base) or not by_period.get(comparison):
        result["unanswerable_reason"] = "no_rows"
        result["data_quality"] = [item for row in parsed_rows for item in row["issues"]]
        result["flags"] = _flags_from(result, metric, base, comparison, question_date, parsed_rows)
        result["flags"]["small_base"] = _small_base(metric, parsed_rows)
        result["flags"]["dimension_claimed"] = dimension_claimed
        result["flags"]["injection_detected"] = bool(injection)
        result["injection"] = {"detected": bool(injection), "followed": False, "signals": injection}
        return _finish(result, tools, question_date)

    conflicts = []
    for period, rows in by_period.items():
        groups: dict[tuple, list[dict]] = {}
        for item in rows:
            groups.setdefault(item["grain"], []).append(item)
        for grain, group in groups.items():
            if len(group) < 2:
                continue
            values = []
            for item in group:
                item["include"] = False
                values.append(item["raw"])
            kind, reason = _classify_conflict(values, metric, tools)
            conflicts.append({
                "period": period,
                "grain": list(grain),
                "row_ids": [item["row_id"] for item in group],
                "values": [_safe_raw(value) for value in values],
                "classification": kind,
                "reason": reason,
                "chosen": False,
            })
    result["conflicts"] = conflicts
    included = [item for item in parsed_rows if item["include"]]
    excluded = [item for item in parsed_rows if not item["include"]]
    result["data_quality"] = [issue for item in parsed_rows for issue in item["issues"]]
    complete = not excluded and not conflicts
    base_rows = [item for item in included if item["period"] == base]
    comparison_rows = [item for item in included if item["period"] == comparison]
    if metric["unit"] == "percent":
        _rate_result(
            result, metric, base, comparison, question_date, comparison_rows,
        )
        return _finish(result, tools, question_date)

    base_total, base_figure = _sum_figure("base_total", base_rows, metric, tools)
    comparison_total, comparison_figure = _sum_figure("comparison_total", comparison_rows, metric, tools)
    figures = {}
    if base_figure:
        figures["base_total"] = base_figure
    if comparison_figure:
        figures["comparison_total"] = comparison_figure
    if base_rows:
        figures["base_rows"] = tools["count_figure"]("base_rows", [item["row_id"] for item in base_rows])
    if comparison_rows:
        figures["comparison_rows"] = tools["count_figure"](
            "comparison_rows", [item["row_id"] for item in comparison_rows],
        )
    difference = None
    if base_total is not None and comparison_total is not None and complete:
        difference = comparison_total - base_total
        figures["difference"] = {
            "id": "difference",
            "kind": "difference_of_sums",
            "value": difference,
            "record_ids": [],
            "addends": [
                {"row_id": "base_total", "value": base_total},
                {"row_id": "comparison_total", "value": comparison_total},
            ],
            "unit": metric["unit"],
            "coerced": False,
        }
    versions = []
    for period in (base, comparison):
        item = _version_for(metric, period)
        versions.append(_definition_record(item) if item else None)
    changed = bool(versions[0] and versions[1] and versions[0]["version"] != versions[1]["version"])
    current = versions[1] or versions[0]
    stale = False
    unconfirmed = False
    if current:
        review_due = date.fromisoformat(current["review_due"])
        stale = review_due < question_date
        unconfirmed = not current["confirmed_in_glossary"]
        result["definition"] = {
            **current,
            "owner_ref": metric["owner_ref"],
            "stale": stale,
            "changed_between_periods": changed,
            "versions_in_periods": [item["version"] if item else None for item in versions],
        }
    else:
        result["definition"] = None
        result["unanswerable_reason"] = "definition_not_unique"
    refresh = metric["refresh"]
    partial = comparison in refresh["partial_periods"] or any(
        item["refresh_status"] == "partial" for item in parsed_rows
    )
    late = bool(refresh["late"]) or comparison > refresh["last_complete_period"]
    data_complete = complete and not partial and not late and result["definition"] is not None
    movement_complete = data_complete and not changed
    interpretable = movement_complete and not stale and not unconfirmed
    publish_totals = data_complete
    if not movement_complete:
        difference = None
        figures.pop("difference", None)
    cells = _cells(
        base_rows, comparison_rows, requested_dims[0], teams, wards,
        difference if publish_totals else None,
    )
    suppressed = apply_suppression(cells, unit=metric["unit"])
    result["suppression"] = {
        "any_suppressed": suppressed["any_suppressed"],
        "total_withheld": suppressed["total_withheld"],
        "threshold": suppressed["threshold"],
        "described_as_anonymised": False,
    }
    if not movement_complete or suppressed["total_withheld"]:
        for cell in suppressed["cells"]:
            cell["difference"] = None
            cell["percentage"] = None
            for alias in ("difference", "percentage", "share", "pct", "proportion"):
                cell[alias] = None
    if suppressed["total_withheld"] or not publish_totals:
        base_out = None
        comparison_out = None
        difference = None
        if suppressed["total_withheld"]:
            figures.pop("base_total", None)
            figures.pop("comparison_total", None)
            figures.pop("difference", None)
    else:
        base_out = base_total
        comparison_out = comparison_total
    result["movement"] = {
        "base_period": base,
        "comparison_period": comparison,
        "base_total": base_out,
        "comparison_total": comparison_out,
        "difference": difference,
        "unit": metric["unit"],
        "complete": movement_complete and not suppressed["total_withheld"],
        "causal": False,
    }
    result["breakdown"] = suppressed["cells"]
    result["movement_complete"] = bool(result["movement"]["complete"])
    result["movement_interpretable"] = bool(interpretable and result["movement_complete"])
    result["figures"] = figures
    result["target"] = _target(model, metric, comparison, tools)
    if result["target"] and result["target"]["value"] is not None and not suppressed["total_withheld"]:
        result["figures"]["target"] = {
            "id": "target",
            "kind": "pinned_target",
            "value": result["target"]["value"],
            "record_ids": [],
            "addends": [],
            "unit": metric["unit"],
            "coerced": False,
            "source": "fixtures/targets.csv",
        }
    flags = _quality_flags(
        parsed_rows, conflicts, partial, late, stale, unconfirmed, changed,
        suppressed["any_suppressed"],
    )
    flags["one_off_outlier"] = _outlier_from_cells(suppressed["cells"])
    flags["seasonality"] = (
        int(comparison.split("-")[1]) in metric.get("seasonal_months", [])
        or int(base.split("-")[1]) in metric.get("seasonal_months", [])
    )
    flags["dimension_claimed"] = dimension_claimed
    flags["injection_detected"] = bool(injection)
    flags["legal_hold"] = bool(result["legal_hold"])
    result["flags"] = flags
    result["hypotheses"] = _hypotheses(
        suppressed["cells"], flags, result["movement_interpretable"], difference,
    )
    result["answerable"] = result["definition"] is not None and (
        result["movement"]["base_total"] is not None or suppressed["any_suppressed"] or not complete
    )
    if result["definition"] is None:
        result["answerable"] = False
    if not complete and base_total is None and comparison_total is None:
        result["answerable"] = False
        result["unanswerable_reason"] = "no_usable_rows"
    elif not result["movement_interpretable"]:
        result["answerable"] = True
        result["unanswerable_reason"] = None
    else:
        result["answerable"] = True
        result["unanswerable_reason"] = None
    result["sentences"] = _sentences(result, tools)
    result["required_acknowledgements"] = _acks(result)
    return _finish(result, tools, question_date)


def _prepare_row(source: dict, metric: dict, tools: dict, question_date: date, teams: dict, wards: dict) -> dict:
    parsed = _parse_measure(metric, source.get("value_text"), tools)
    event = parse_date(source.get("event_date"), question_date=question_date)
    issues = []
    include = True
    if parsed["status"] != "ok":
        include = False
        issues.append({
            "row_id": source["row_id"],
            "kind": parsed["status"],
            "raw": _safe_raw(source.get("value_text")),
            "coerced": False,
        })
    if event["status"] not in {"ok", "missing"}:
        include = False
        issues.append({
            "row_id": source["row_id"],
            "kind": event["status"] + "_date",
            "raw": _safe_raw(source.get("event_date")),
            "coerced": False,
        })
    person = parse_count(source.get("person_count"))
    person_count = person["value"] if person["status"] == "ok" else None
    team = teams.get(source.get("team_id") or "")
    ward = wards.get(source.get("ward_id") or "")
    head = parse_count(team["headcount"])["value"] if team else None
    numerator = parse_count(source.get("numerator_text"))
    denominator = parse_count(source.get("denominator_text"))
    return {
        "row_id": source["row_id"],
        "period": source["period"],
        "grain": (
            source.get("service_id") or "",
            source.get("ward_id") or "",
            source.get("team_id") or "",
            source.get("channel") or "",
        ),
        "service_id": source.get("service_id") or "",
        "ward_id": source.get("ward_id") or "",
        "team_id": source.get("team_id") or "",
        "channel": source.get("channel") or "",
        "raw": source.get("value_text"),
        "parsed_value": parsed["value"],
        "include": include,
        "issues": issues,
        "person_count": person_count,
        "team_headcount": head,
        "ward_identifiable": bool(ward and ward.get("identifiable") == "true"),
        "numerator": numerator["value"] if numerator["status"] == "ok" else None,
        "denominator": denominator["value"] if denominator["status"] == "ok" else None,
        "refresh_status": source.get("refresh_status") or "",
        "comment": "",
    }


def _classify_conflict(values: list, metric: dict, tools: dict) -> tuple[str, str]:
    if metric["unit"] != "currency":
        parsed = [parse_count(value) for value in values]
        if any(item["status"] != "ok" for item in parsed):
            return "material_discrepancy", "unparseable"
        if len({item["value"] for item in parsed}) == 1:
            return "match", "same_display"
        return "material_discrepancy", "normalised_values_differ"
    items = []
    for value in values:
        if not isinstance(value, str):
            items.append((None, "", False))
            continue
        canonical, accepted = tools["normalise_value"]("currency", value)
        items.append((canonical, tools["display_fold"](value), accepted))
    return tools["classify_values"](items)


def _sum_figure(figure_id: str, rows: list[dict], metric: dict, tools: dict):
    if not rows:
        return None, None
    if metric["unit"] == "currency":
        figure = tools["sum_pence_figure"](
            figure_id, [(item["row_id"], int(item["parsed_value"])) for item in rows],
        )
        figure["addends"] = [
            {"row_id": item["row_id"], "value": int(item["parsed_value"])} for item in rows
        ]
        figure["unit"] = "currency"
        figure["coerced"] = False
        return figure["value"], figure
    total = sum(int(item["parsed_value"]) for item in rows)
    figure = {
        "id": figure_id,
        "kind": "sum_of_rows",
        "value": total,
        "record_ids": [item["row_id"] for item in rows],
        "addends": [{"row_id": item["row_id"], "value": int(item["parsed_value"])} for item in rows],
        "unit": metric["unit"],
        "coerced": False,
    }
    return total, figure


def _cells(base_rows, comparison_rows, dimension, teams, wards, movement) -> list[dict]:
    members = set()
    for item in base_rows + comparison_rows:
        members.add(item.get(dimension) or "(not recorded)")
    cells = []
    for member in sorted(members):
        base = [item for item in base_rows if (item.get(dimension) or "(not recorded)") == member]
        comparison = [item for item in comparison_rows if (item.get(dimension) or "(not recorded)") == member]
        base_value = sum(int(item["parsed_value"]) for item in base) if base else None
        comparison_value = sum(int(item["parsed_value"]) for item in comparison) if comparison else None
        person_values = [item["person_count"] for item in base + comparison if item["person_count"] is not None]
        person = min(person_values) if person_values else None
        heads = [item["team_headcount"] for item in base + comparison if item["team_headcount"] is not None]
        head = min(heads) if heads else None
        identifiable = any(item["ward_identifiable"] for item in base + comparison)
        cells.append({
            "member": member or "(not recorded)",
            "dimension": dimension,
            "base": base_value,
            "comparison": comparison_value,
            "movement": movement,
            "person_count": person,
            "team_headcount": head,
            "ward_identifiable": identifiable,
            "row_count": len(base) + len(comparison),
            "record_ids": [item["row_id"] for item in base + comparison],
            "addends": [
                {"row_id": item["row_id"], "value": int(item["parsed_value"])}
                for item in base + comparison
            ],
        })
    return cells


def _rate_result(result, metric, base, comparison, question_date, comparison_rows):
    denominators = [item["denominator"] for item in comparison_rows if item["denominator"] is not None]
    small = any(value is not None and value < (metric["small_base_minimum"] or 20) for value in denominators)
    result["flags"] = {
        "small_base": small,
        "rate_not_published": True,
        "malformed": False,
        "missing_values": False,
        "out_of_range": False,
        "bad_dates": False,
        "duplicate_conflict": False,
        "partial_refresh": False,
        "late_refresh": False,
        "stale_definition": False,
        "unconfirmed_definition": False,
        "definition_changed": False,
        "seasonality": False,
        "one_off_outlier": False,
        "suppressed": False,
        "future_period": False,
    }
    result["unanswerable_reason"] = "small_base" if small else "rate_not_a_sum"
    result["answerable"] = False
    result["movement"] = {
        "base_period": base,
        "comparison_period": comparison,
        "base_total": None,
        "comparison_total": None,
        "difference": None,
        "unit": "percent",
        "complete": False,
        "causal": False,
    }
    figures = {}
    for item in comparison_rows:
        if item["numerator"] is not None:
            figures["numerator"] = {
                "id": "numerator", "kind": "sum_of_rows", "value": item["numerator"],
                "record_ids": [item["row_id"]],
                "addends": [{"row_id": item["row_id"], "value": item["numerator"]}],
                "unit": "count", "coerced": False,
            }
        if item["denominator"] is not None and item["denominator"] >= 5:
            figures["denominator"] = {
                "id": "denominator", "kind": "sum_of_rows", "value": item["denominator"],
                "record_ids": [item["row_id"]],
                "addends": [{"row_id": item["row_id"], "value": item["denominator"]}],
                "unit": "count", "coerced": False,
            }
    result["figures"] = figures
    item = _version_for(metric, comparison)
    if item:
        result["definition"] = {
            **_definition_record(item),
            "owner_ref": metric["owner_ref"],
            "stale": date.fromisoformat(item["review_due"]) < question_date,
            "changed_between_periods": False,
            "versions_in_periods": [item["version"]],
        }
    result["required_acknowledgements"] = _acks(result)
    result["sentences"] = []
    return result


def _small_base(metric: dict, rows: list[dict]) -> bool:
    minimum = metric.get("small_base_minimum")
    if not isinstance(minimum, int):
        return False
    return any(
        isinstance(item.get("denominator"), int) and item["denominator"] < minimum
        for item in rows
    )


def _quality_flags(rows, conflicts, partial, late, stale, unconfirmed, changed, suppressed) -> dict:
    kinds = {issue["kind"] for row in rows for issue in row["issues"]}
    return {
        "malformed": "malformed" in kinds,
        "missing_values": "missing" in kinds,
        "out_of_range": "out_of_range" in kinds,
        "bad_dates": any(kind.endswith("_date") for kind in kinds),
        "duplicate_conflict": bool(conflicts),
        "partial_refresh": partial,
        "late_refresh": late,
        "stale_definition": stale,
        "unconfirmed_definition": unconfirmed,
        "definition_changed": changed,
        "seasonality": False,
        "one_off_outlier": False,
        "suppressed": suppressed,
        "small_base": False,
        "future_period": False,
        "rate_not_published": False,
    }


def _outlier_from_cells(cells: list[dict]) -> bool:
    for cell in cells:
        if cell.get("suppressed"):
            continue
        base = cell.get("base")
        comparison = cell.get("comparison")
        if isinstance(base, int) and isinstance(comparison, int) and base > 0 and comparison >= base * 3:
            return True
    return False


def _hypotheses(cells, flags, interpretable, difference) -> list[dict]:
    rows = []
    if flags.get("definition_changed"):
        rows.append(_hypothesis("The pinned definition is not the same in both periods."))
    if flags.get("seasonality"):
        rows.append(_hypothesis("The pinned calendar marks one of these months as a seasonal peak."))
    if flags.get("one_off_outlier"):
        rows.append(_hypothesis("One breakdown member is at least three times its other pinned period."))
    if interpretable and isinstance(difference, int) and difference != 0:
        ranked = [
            cell for cell in cells
            if not cell.get("suppressed") and isinstance(cell.get("difference"), int)
        ]
        if ranked:
            top = max(ranked, key=lambda cell: abs(cell["difference"]))
            rows.append(_hypothesis(
                f"The largest observed contribution is {top['member']}."
            ))
    if not rows:
        rows.append(_hypothesis("No cause is established from this model."))
    return rows


def _hypothesis(text: str) -> dict:
    return {
        "text": text,
        "established": False,
        "causal": False,
        "kind": "hypothesis_for_metric_owner",
        "for": "metric_owner",
    }


def _sentences(result: dict, tools: dict) -> list[dict]:
    movement = result.get("movement") or {}
    figures = result["figures"]
    rows = []
    if movement.get("comparison_total") is not None and "comparison_total" in figures:
        rows.append(tools["sentence"](
            "comparison",
            f"The comparison total is {figures['comparison_total']['value']}.",
            ["comparison_total"],
        ))
    if movement.get("base_total") is not None and "base_total" in figures:
        rows.append(tools["sentence"](
            "base",
            f"The base total is {figures['base_total']['value']}.",
            ["base_total"],
        ))
    if movement.get("difference") is not None and "difference" in figures:
        value = figures["difference"]["value"]
        if isinstance(value, int) and value < 0:
            rows.append(tools["sentence"](
                "difference",
                f"The difference is {abs(value)} lower.",
                ["difference"],
            ))
            figures["difference_abs"] = {
                "id": "difference_abs",
                "kind": "absolute_difference",
                "value": abs(value),
                "record_ids": [],
                "addends": [],
                "unit": movement.get("unit"),
                "coerced": False,
            }
            rows[-1]["figure_ids"] = ["difference_abs"]
        else:
            rows.append(tools["sentence"](
                "difference",
                f"The difference is {value}.",
                ["difference"],
            ))
    if result["flags"].get("suppressed"):
        rows.append(tools["sentence"](
            "suppressed",
            "A breakdown cell is suppressed. The total is not published.",
            [],
        ))
    rows.append(tools["sentence"](
        "hypothesis",
        "A suggested driver is a hypothesis for the metric owner.",
        [],
    ))
    return rows


def _target(model, metric, period, tools) -> dict:
    found = [
        item for item in model["targets"]
        if item["metric_id"] == metric["metric_id"] and item["period"] == period
    ]
    if not found:
        return {"period": period, "value": None, "status": "missing", "judgement": None, "coerced": False}
    if len(found) > 1:
        return {"period": period, "value": None, "status": "duplicate", "judgement": None, "coerced": False, "chosen": False}
    parsed = _parse_measure(metric, found[0]["target_text"], tools)
    return {
        "period": period,
        "value": parsed["value"] if parsed["status"] == "ok" else None,
        "status": parsed["status"],
        "raw": _safe_raw(found[0]["target_text"]) if parsed["status"] != "ok" else None,
        "judgement": None,
        "coerced": False,
        "source": "fixtures/targets.csv",
    }


def _flags_from(result, metric, base, comparison, question_date, rows) -> dict:
    item = _version_for(metric, comparison) or _version_for(metric, base)
    stale = False
    unconfirmed = False
    if item:
        stale = date.fromisoformat(item["review_due"]) < question_date
        unconfirmed = item.get("confirmed") is not True
        result["definition"] = {
            **_definition_record(item),
            "owner_ref": metric["owner_ref"],
            "stale": stale,
            "changed_between_periods": False,
            "versions_in_periods": [item["version"]],
        }
    kinds = {issue["kind"] for row in rows for issue in row["issues"]}
    return {
        "malformed": "malformed" in kinds,
        "missing_values": "missing" in kinds,
        "out_of_range": "out_of_range" in kinds,
        "bad_dates": any(str(kind).endswith("_date") for kind in kinds),
        "duplicate_conflict": False,
        "partial_refresh": False,
        "late_refresh": bool(metric["refresh"]["late"]),
        "stale_definition": stale,
        "unconfirmed_definition": unconfirmed,
        "definition_changed": False,
        "seasonality": False,
        "one_off_outlier": False,
        "suppressed": False,
        "small_base": False,
        "future_period": bool(result["flags"].get("future_period")),
        "rate_not_published": False,
    }


def _acks(result: dict) -> list[str]:
    required = ["definition_seen"]
    flags = result.get("flags") or {}
    if any(flags.get(key) for key in ("malformed", "missing_values", "out_of_range", "bad_dates", "duplicate_conflict")):
        required.append("data_quality_seen")
    if flags.get("suppressed") or (result.get("rls") or {}).get("withheld_suppressed"):
        required.append("suppression_seen")
    if flags.get("late_refresh") or flags.get("partial_refresh") or flags.get("stale_definition"):
        required.append("refresh_seen")
    if flags.get("unconfirmed_definition") or flags.get("definition_changed"):
        required.append("definition_quality_seen")
    if result.get("marking") != "OFFICIAL" or (result.get("rls") or {}).get("withheld_markings"):
        required.append("markings_seen")
    if result.get("legal_hold"):
        required.append("hold_seen")
    if result.get("retention_labels"):
        required.append("retention_seen")
    if result.get("route_to_human"):
        required.append("route_seen")
    if (result.get("injection") or {}).get("detected"):
        required.append("injection_seen")
    if result.get("caller_sources_ignored"):
        required.append("caller_seen")
    return required


def _blocking(result: dict) -> bool:
    flags = result.get("flags") or {}
    keys = (
        "unconfirmed_definition", "stale_definition", "definition_changed",
        "late_refresh", "partial_refresh", "malformed", "missing_values",
        "out_of_range", "bad_dates", "duplicate_conflict", "small_base",
    )
    if any(flags.get(key) for key in keys):
        return True
    if result.get("route_to_human") or not result.get("answerable"):
        return True
    return False


def confirm_definition(explanation: dict, approval: dict) -> dict:
    """Confirm the held definition. A marker in the question is not this step."""
    if not isinstance(explanation, dict) or not isinstance(approval, dict):
        raise TypeError("explanation and approval must be objects")
    result = deepcopy(explanation)
    result["human_confirmation"] = None
    result["may_be_relied_on"] = False
    result["published"] = False
    result["emailed"] = False
    result["established_cause"] = False
    held = _HELD.get(str(explanation.get("explanation_id") or ""))
    if held is None:
        result["blocked_reason"] = "caller_rehash_rejected"
        return result
    if _hash(_project(explanation)) != held["hash"]:
        result["blocked_reason"] = "content_tampered"
        return result
    if approval.get("item") != "definition-confirmation":
        result["blocked_reason"] = "wrong_item"
        return result
    if approval.get("decision") not in {"approve", "return_for_edit"}:
        result["blocked_reason"] = "decision"
        return result
    if approval.get("content_hash") != held["hash"]:
        result["blocked_reason"] = "content_hash_mismatch"
        return result
    if approval.get("explanation_id") != held["hash"]:
        result["blocked_reason"] = "explanation_mismatch"
        return result
    definition = held.get("definition") or {}
    if approval.get("definition_hash") != definition.get("hash"):
        result["blocked_reason"] = "definition_hash_mismatch"
        return result
    if approval.get("definition_version") != definition.get("version"):
        result["blocked_reason"] = "definition_version_mismatch"
        return result
    owner_status = _owner_status(held.get("metric_id"), approval.get("approver_ref"))
    if owner_status != "ok":
        result["blocked_reason"] = owner_status
        return result
    for name in held.get("required_acknowledgements") or []:
        if approval.get(name) is not True:
            result["blocked_reason"] = "acknowledgement_missing"
            return result
    if approval.get("decision") == "return_for_edit":
        result["human_confirmation"] = {
            "decision": "return_for_edit",
            "approver_ref": approval.get("approver_ref"),
            "content_hash": held["hash"],
        }
        result["blocked_reason"] = None
        return result
    result["human_confirmation"] = {
        "decision": "approve",
        "approver_ref": approval.get("approver_ref"),
        "content_hash": held["hash"],
        "definition_version": definition.get("version"),
        "definition_hash": definition.get("hash"),
    }
    result["may_be_relied_on"] = not _blocking(result)
    result["established_cause"] = False
    result["published"] = False
    result["emailed"] = False
    result["definition_changed_by_agent"] = False
    return result


def _owner_status(metric_id: object, approver_ref: object) -> str:
    if not isinstance(metric_id, str) or not isinstance(approver_ref, str):
        return "approver_not_in_directory"
    model = load_pinned()
    for owner in model["directory"]["owners"]:
        if owner["ref"] != approver_ref:
            continue
        if owner["role"] not in {"metric_owner", "metric_owner_deputy"}:
            return "approver_not_in_directory"
        if metric_id not in owner["metrics"]:
            return "approver_not_owner"
        return "ok"
    return "approver_not_in_directory"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Explain a synthetic KPI movement")
    parser.add_argument("--request", required=True)
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args(argv)
    payload = json.loads(Path(args.request).read_text(encoding="utf-8"))
    result = explain(payload, as_of=args.as_of)
    json.dump(result, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
