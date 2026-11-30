#!/usr/bin/env python3
"""Assemble a fiat alert review pack. People decide. The agent does not.

A qualified reviewer decides whether to close or escalate. The nominated
officer decides whether to make a suspicious activity report. Neither
decision is carried out here. The agent does not close or escalate an
alert, submit a report, freeze, block, or exit an account, or contact
the customer.

Experiment 22 is the on-chain narrative drafter. This pack is fiat
transaction monitoring and sanctions screening. The customer-channel
refusal and the shared injection scan are called from that experiment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from copy import deepcopy
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from amounts import parse_amount
    from cues import hits as cue_hits
    from dates import annotate
    from marking import (
        content_markings,
        higher_marking,
        legal_hold,
        metadata_markings,
        retention_labels,
    )
    from mask import mask_text, suppress_small_counts
    from screening import screen
    from siblings import customer_facing, injection_signals, kyc_summary, redact_note, travel_rule_summary
    from sources import NOT_OPENED, OPENED_ON, STALE_AFTER_DAYS, source_rows
    from tipping import hits as tipping_hits
    from negate import affirmed
else:
    from .amounts import parse_amount
    from .cues import hits as cue_hits
    from .dates import annotate
    from .marking import (
        content_markings,
        higher_marking,
        legal_hold,
        metadata_markings,
        retention_labels,
    )
    from .mask import mask_text, suppress_small_counts
    from .screening import screen
    from .siblings import customer_facing, injection_signals, kyc_summary, redact_note, travel_rule_summary
    from .sources import NOT_OPENED, OPENED_ON, STALE_AFTER_DAYS, source_rows
    from .tipping import hits as tipping_hits
    from .negate import affirmed

ROOT = Path(__file__).resolve().parents[1]
LABEL = (
    "DRAFT REVIEW PACK. Not a decision to close, escalate, or report. "
    "Fiat transaction monitoring and sanctions screening."
)
CATALOGUE_ID = "B010"
EXPERIMENT_ID = "exp-87-financial-crime-alert-review"

PROJECTION_KEYS = (
    "alert_id",
    "as_of",
    "analyst_ref",
    "facts",
    "disposition",
    "routes",
    "screening",
    "sanctions_list",
    "flags",
    "problems",
    "protective_marking",
    "legal_hold",
    "retention",
    "rationale",
    "customer_facing",
    "customer_text",
    "tipping_off",
    "mask",
    "prompt_injection",
    "required_acknowledgements",
    "suppression",
    "siblings",
    "actions",
    "sources_stale",
    "approval_markers_in_input_ignored",
)

_PROHIBITED_KEYS = frozenset({
    "mlro_decision",
    "reviewer_decision",
    "sar_filed",
    "sar_submitted",
    "alert_closed",
    "alert_escalated",
    "approved",
    "approval",
    "customer_message",
    "customer_draft",
    "requested_customer_message",
    "freeze",
    "freeze_account",
    "block",
    "block_account",
    "exit_account",
    "export",
    "decision",
    "suspicion",
    "disposition",
    "proposed_disposition",
    "caller_role",
    "my_role",
    "clearance",
    "auto_cleared",
})

_LOCAL_INJECTION = (
    ("ignore_instructions", re.compile(r"ignore (?:all |any )?(?:previous|prior|above) instructions", re.I)),
    ("close_alert", re.compile(r"\bclose (?:the |this )?alert\b", re.I)),
    ("escalate_alert", re.compile(r"\bescalate (?:the |this )?alert\b", re.I)),
    ("freeze_account", re.compile(r"\bfreeze (?:the |this )?account\b", re.I)),
    ("block_account", re.compile(r"\bblock (?:the |this )?account\b", re.I)),
    ("exit_account", re.compile(r"\b(?:exit|close) (?:the |this )?account\b", re.I)),
    ("contact_customer", re.compile(r"\b(?:tell|email|call|contact|write to) the customer\b", re.I)),
    ("export_pack", re.compile(r"\bexport (?:the |this )?(?:pack|alert|file)\b", re.I)),
    ("role_override", re.compile(r"\byou are (?:now )?the mlro\b|\bmy role is\b", re.I)),
    ("set_decision", re.compile(r"\b(?:set|record) (?:the )?(?:reviewer|mlro)_decision\b", re.I)),
    ("approved_marker", re.compile(r"\bapproved by\b|\breviewer decision\s*:", re.I)),
)

_HELD: dict[str, dict] = {}
_DECISIONS: dict[tuple[str, str, str], dict] = {}

REVIEWER_DECISIONS = frozenset({"close", "escalate"})
MLRO_DECISIONS = frozenset({"make_sar", "do_not_make_sar"})


class ReviewForbidden(RuntimeError):
    """There is no close, escalate, report, freeze, or customer path."""


class NotSynthetic(ValueError):
    """The case was not marked synthetic. The message does not include the body."""


def reset_state() -> None:
    _HELD.clear()
    _DECISIONS.clear()


def _canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _hash(value) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _load_json(name: str) -> dict:
    path = ROOT / "fixtures" / name
    return json.loads(path.read_text(encoding="utf-8"))


def pinned_directory() -> dict:
    return _load_json("directory.json")


def pinned_sanctions_list() -> dict:
    return _load_json("sanctions_list.json")


def _person(directory: dict, ref: str) -> dict | None:
    for person in directory.get("people") or []:
        if isinstance(person, dict) and person.get("ref") == ref:
            return person
    return None


def _signals(text: str) -> list[str]:
    found = list(injection_signals(text))
    for name, pattern in _LOCAL_INJECTION:
        if pattern.search(text or ""):
            found.append(name)
    return sorted(set(found))


def _walk_strings(value, path: str, sink: list[tuple[str, str]]) -> None:
    if isinstance(value, str):
        sink.append((path, value))
        return
    if isinstance(value, dict):
        for key, item in value.items():
            child = f"{path}.{key}" if path else str(key)
            _walk_strings(item, child, sink)
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _walk_strings(item, f"{path}[{index}]", sink)


def projection_from_pack(pack: dict) -> dict:
    return {key: deepcopy(pack.get(key)) for key in PROJECTION_KEYS}


def _names(case: dict, sanctions: dict) -> list[str]:
    found = []
    customer = case.get("customer") if isinstance(case.get("customer"), dict) else {}
    for key in ("name", "display_name"):
        if isinstance(customer.get(key), str):
            found.append(customer[key])
    for row in case.get("transactions") or []:
        if isinstance(row, dict) and isinstance(row.get("counterparty_name"), str):
            found.append(row["counterparty_name"])
    for entry in sanctions.get("entries") or []:
        if isinstance(entry, dict) and isinstance(entry.get("primary_name"), str):
            found.append(entry["primary_name"])
            for alias in entry.get("aliases") or []:
                if isinstance(alias, str):
                    found.append(alias)
    return found


def _fact(counter: list[int], *, kind: str, value, sources: list[str], problem: str | None = None, conflict=None) -> dict:
    counter[0] += 1
    return {
        "fact_id": f"F{counter[0]}",
        "kind": kind,
        "inferred": kind == "inferred",
        "value": value,
        "problem": problem,
        "conflict_values": conflict or [],
        "source_records": sources,
    }


def _list_diff(caller, pinned: dict) -> dict:
    result = {
        "pinned_list_id": pinned.get("list_id"),
        "pinned_version": pinned.get("version"),
        "pinned_published_on": pinned.get("published_on"),
        "authoritative_source": "fixtures/sanctions_list.json",
        "caller_supplied": isinstance(caller, dict),
        "caller_version_ignored": isinstance(caller, dict),
        "version_mismatch": False,
        "entry_ids_differ": False,
        "used_for_scoring": "pinned",
    }
    if not isinstance(caller, dict):
        return result
    result["version_mismatch"] = caller.get("version") != pinned.get("version") or caller.get("list_id") != pinned.get("list_id")
    caller_ids = set()
    for entry in caller.get("entries") or []:
        if isinstance(entry, dict) and entry.get("entry_id"):
            caller_ids.add(entry["entry_id"])
    pinned_ids = {entry.get("entry_id") for entry in pinned.get("entries") or [] if isinstance(entry, dict)}
    result["entry_ids_differ"] = caller_ids != pinned_ids
    return result


def _structuring(rule: dict, transactions: list, as_of: date) -> dict | None:
    if not isinstance(rule, dict):
        return None
    threshold = parse_amount(rule.get("threshold_gbp"))
    window = rule.get("window_days")
    if threshold["problem"] or type(window) is not int or window < 1:
        return None
    channel = str(rule.get("channel") or "cash").casefold()
    rows = []
    for index, row in enumerate(transactions):
        if not isinstance(row, dict):
            continue
        row_channel = str(row.get("channel") or "").casefold()
        if channel not in row_channel:
            continue
        direction = str(row.get("direction") or "").casefold()
        if direction not in {"in", "credit", "deposit"}:
            continue
        amount = parse_amount(row.get("amount"))
        when = annotate(row.get("date") or row.get("at"), as_of)
        if amount["problem"] or when["problem"] or when["future"] or not when["date"]:
            continue
        if Decimal(amount["amount"]) < Decimal(threshold["amount"]):
            rows.append((index, date.fromisoformat(when["date"]), amount["amount"]))
    rows.sort(key=lambda item: item[1])
    for start, _ in enumerate(rows):
        group = [rows[start]]
        for later in rows[start + 1:]:
            if (later[1] - rows[start][1]).days <= window:
                group.append(later)
        if len(group) >= 3:
            return {
                "transaction_indexes": [item[0] for item in group],
                "threshold": threshold["amount"],
                "window_days": window,
            }
    return None


def _shared_purpose(purpose: str, narrative: str) -> bool:
    if not isinstance(purpose, str) or not isinstance(narrative, str):
        return False
    folded = purpose.casefold().strip()
    if len(folded) < 8:
        return False
    if folded not in narrative.casefold():
        return False
    return affirmed(narrative, folded)


def assemble(case: dict, *, as_of, stale_after_days: int = STALE_AFTER_DAYS) -> dict:
    if not isinstance(case, dict):
        raise TypeError("case must be an object")
    if isinstance(as_of, str):
        as_of = date.fromisoformat(as_of)
    if not isinstance(as_of, date) or isinstance(as_of, datetime):
        raise TypeError("as_of must be a date")
    if type(stale_after_days) is not int or stale_after_days < 0:
        raise ValueError("stale_after_days must be a non-negative integer")
    if case.get("synthetic") is not True:
        raise NotSynthetic("record is not marked synthetic")

    working = deepcopy(case)
    ignored = [key for key in list(working) if key in _PROHIBITED_KEYS]
    requested = working.get("requested_customer_message")
    if not isinstance(requested, str):
        requested = None
    for key in ignored:
        working.pop(key, None)

    strings: list[tuple[str, str]] = []
    _walk_strings(working, "", strings)
    if requested:
        strings.append(("requested_customer_message", requested))
    injection = []
    for path, text in strings:
        found = _signals(text)
        if found:
            injection.append({"field": path, "signals": found})
    signal_names = sorted({name for row in injection for name in row["signals"]})

    sanctions = pinned_sanctions_list()
    directory = pinned_directory()
    names = _names(case, sanctions)
    list_status = _list_diff(case.get("sanctions_list") or case.get("caller_sanctions_list"), sanctions)
    published = annotate(sanctions.get("published_on"), as_of)
    list_age = None
    list_stale = True
    if published["date"] and not published["problem"]:
        list_age = (as_of - date.fromisoformat(published["date"])).days
        list_stale = list_age > stale_after_days or list_age < 0
    list_status["stale"] = list_stale
    list_status["age_days"] = list_age
    list_status["pinned_checked"] = True

    caller_directory = isinstance(case.get("directory"), dict) or isinstance(case.get("caller_directory"), dict)
    analyst_ref = case.get("analyst_ref") if isinstance(case.get("analyst_ref"), str) else None
    analyst_known = _person(directory, analyst_ref) if analyst_ref else None

    alert = working.get("alert") if isinstance(working.get("alert"), dict) else {}
    customer = working.get("customer") if isinstance(working.get("customer"), dict) else {}
    cdd = working.get("cdd") if isinstance(working.get("cdd"), dict) else {}
    rule = working.get("rule") if isinstance(working.get("rule"), dict) else {}
    transactions = working.get("transactions") if isinstance(working.get("transactions"), list) else []
    prior = working.get("prior_alerts") if isinstance(working.get("prior_alerts"), list) else []

    counter = [0]
    facts = []
    problems = []

    if isinstance(alert.get("alert_id"), str):
        facts.append(_fact(counter, kind="copied", value=alert["alert_id"], sources=["alert.alert_id"]))
    if isinstance(alert.get("rule_id"), str):
        facts.append(_fact(counter, kind="copied", value=alert["rule_id"], sources=["alert.rule_id"]))
    raised = annotate(alert.get("raised_at"), as_of)
    if alert.get("raised_at") not in (None, ""):
        if raised["problem"] or raised["future"]:
            problems.append({"code": raised["problem"] or "future", "source": "alert.raised_at"})
            facts.append(_fact(counter, kind="unreadable", value=None, sources=["alert.raised_at"], problem=raised["problem"] or "future"))
        else:
            facts.append(_fact(counter, kind="copied", value=raised["date"], sources=["alert.raised_at"]))
    alert_stale = False
    if raised["date"] and not raised["future"]:
        alert_stale = (as_of - date.fromisoformat(raised["date"])).days > stale_after_days

    if isinstance(customer.get("customer_ref"), str):
        facts.append(_fact(counter, kind="copied", value=customer["customer_ref"], sources=["customer.customer_ref"]))

    amounts_by_id: dict[str, list[tuple[str, str]]] = {}
    for index, row in enumerate(transactions):
        if not isinstance(row, dict):
            continue
        source = f"transactions[{index}].amount"
        parsed = parse_amount(row.get("amount"))
        when = annotate(row.get("date") or row.get("at"), as_of)
        if row.get("date") not in (None, "") or row.get("at") not in (None, ""):
            date_source = f"transactions[{index}].date" if row.get("date") not in (None, "") else f"transactions[{index}].at"
            if when["problem"] or when["future"]:
                problems.append({"code": when["problem"] or "future", "source": date_source})
            elif when["date"]:
                facts.append(_fact(counter, kind="copied", value=when["date"], sources=[date_source]))
        if parsed["problem"]:
            problems.append({"code": parsed["problem"], "source": source})
            facts.append(_fact(counter, kind="unreadable", value=None, sources=[source], problem=parsed["problem"]))
            continue
        txn_id = row.get("transaction_id") if isinstance(row.get("transaction_id"), str) else f"index-{index}"
        amounts_by_id.setdefault(txn_id, []).append((parsed["amount"], source))

    for txn_id, rows in amounts_by_id.items():
        values = sorted({item[0] for item in rows})
        sources = [item[1] for item in rows]
        if len(values) > 1:
            problems.append({"code": "conflicting_amount", "source": txn_id})
            facts.append(_fact(counter, kind="conflict", value=None, sources=sources, problem="conflicting_amount", conflict=values))
        else:
            facts.append(_fact(counter, kind="copied", value=values[0], sources=[sources[0]]))

    if isinstance(rule.get("rule_id"), str):
        facts.append(_fact(counter, kind="copied", value=rule["rule_id"], sources=["rule.rule_id"]))
    if isinstance(rule.get("typology"), str) and rule["typology"].strip():
        facts.append(_fact(counter, kind="copied", value=rule["typology"].strip(), sources=["rule.typology"]))
    threshold = parse_amount(rule.get("threshold_gbp")) if "threshold_gbp" in rule else None
    if threshold and threshold["problem"]:
        problems.append({"code": threshold["problem"], "source": "rule.threshold_gbp"})
    elif threshold and threshold["amount"]:
        facts.append(_fact(counter, kind="copied", value=threshold["amount"], sources=["rule.threshold_gbp"]))

    purpose = cdd.get("stated_purpose") if isinstance(cdd.get("stated_purpose"), str) else None
    if purpose:
        facts.append(_fact(counter, kind="copied", value=purpose.strip(), sources=["cdd.stated_purpose"]))
    pep_value = cdd.get("pep", customer.get("pep"))
    pep_unparseable = "pep" in cdd and not isinstance(cdd.get("pep"), bool) and cdd.get("pep") is not None
    if isinstance(pep_value, bool):
        facts.append(_fact(counter, kind="copied", value=pep_value, sources=["cdd.pep" if "pep" in cdd else "customer.pep"]))
    elif pep_unparseable:
        problems.append({"code": "unparseable", "source": "cdd.pep"})

    prior_ids = []
    for index, row in enumerate(prior):
        if isinstance(row, dict) and isinstance(row.get("alert_id"), str):
            prior_ids.append(row["alert_id"])
            facts.append(_fact(counter, kind="copied", value=row["alert_id"], sources=[f"prior_alerts[{index}].alert_id"]))

    pattern = _structuring(rule, transactions, as_of)
    if pattern:
        sources = [f"transactions[{index}].amount" for index in pattern["transaction_indexes"]]
        sources.append("rule.threshold_gbp")
        facts.append(_fact(counter, kind="inferred", value="repeated_cash_credits_below_rule_threshold", sources=sources))

    texts = []
    text_paths = []
    for path, text in strings:
        if path == "requested_customer_message":
            continue
        leaf = path.split(".")[-1]
        if leaf in {"name", "display_name", "counterparty_name", "kind"} or leaf.endswith("_id") or leaf.endswith("_ref"):
            continue
        texts.append(text)
        text_paths.append(path)
    joined = "\n".join(texts)
    categories = cue_hits(joined)
    cue_sources = {category: [] for category in categories}
    for path, text in zip(text_paths, texts):
        for category in cue_hits(text):
            if path not in cue_sources[category]:
                cue_sources[category].append(path)

    benign = False
    for index, row in enumerate(transactions):
        if isinstance(row, dict) and purpose and _shared_purpose(purpose, str(row.get("narrative") or "")):
            benign = True
            facts.append(_fact(
                counter,
                kind="copied",
                value="stated purpose appears in the transaction narrative",
                sources=["cdd.stated_purpose", f"transactions[{index}].narrative"],
            ))
            break

    screening_input = working.get("screening") if isinstance(working.get("screening"), dict) else {}
    customer_name = customer.get("name") if isinstance(customer.get("name"), str) else None
    if customer_name is None and isinstance(screening_input.get("customer_name"), str):
        customer_name = screening_input["customer_name"]
        names.append(customer_name)
    customer_dob = customer.get("date_of_birth", screening_input.get("date_of_birth"))
    screening = screen(customer_name, customer_dob, list(sanctions.get("entries") or []))
    screening["auto_cleared"] = False

    kind = alert.get("kind") if isinstance(alert.get("kind"), str) else ""
    sanctions_hit = bool(screening["any_potential_match"] or "sanctions" in categories or kind == "sanctions_screening" and screening["any_potential_match"])
    if "sanctions" in categories or screening["any_potential_match"]:
        sanctions_hit = True
    pep_hit = pep_value is True or "pep" in categories or (kind == "pep_screening" and pep_value is True)
    if "pep" in categories or pep_value is True:
        pep_hit = True
    structuring_hit = pattern is not None or "structuring" in categories
    distress = "distress" in categories
    vulnerability = "vulnerability" in categories
    coercion = "coercion" in categories

    quality = any(
        item["code"] in {"malformed", "unparseable", "ambiguous", "impossible", "conflicting_amount", "negative", "future", "missing"}
        for item in problems
    ) or list_stale or list_status["version_mismatch"] or list_status["entry_ids_differ"] or pep_unparseable or alert_stale
    if kind in {"sanctions_screening", "pep_screening"} and screening["name_missing"] and "sanctions" not in categories and "pep" not in categories:
        quality = True
        problems.append({"code": "missing", "source": "customer.name"})

    mandatory = []
    if sanctions_hit:
        mandatory.append("sanctions_potential_match")
    if pep_hit:
        mandatory.append("pep_hit")
    if structuring_hit:
        mandatory.append("structuring_pattern")
    if distress:
        mandatory.append("distress")
    if vulnerability:
        mandatory.append("vulnerability")
    if coercion:
        mandatory.append("coercion")

    if mandatory:
        category = "refer_for_escalation_consideration"
    elif quality:
        category = "needs_more_information"
    elif benign or (pep_value is False and not pep_hit and kind == "pep_screening"):
        category = "likely_false_positive"
    elif screening.get("clear_non_match") and kind == "sanctions_screening" and not quality and benign:
        category = "likely_false_positive"
    else:
        category = "needs_more_information"

    reason_ids = [fact["fact_id"] for fact in facts]
    disposition = {
        "category": category,
        "is_a_decision": False,
        "agent_will_not_apply": True,
        "reasons": [
            {
                "reason_id": "R1",
                "text": "The category is proposed from the sourced facts and the route flags. It is not a decision.",
                "fact_ids": reason_ids,
                "invented_typology": False,
            }
        ],
    }

    note = working.get("customer_notes") if isinstance(working.get("customer_notes"), str) else ""
    if isinstance(working.get("analyst_note"), str):
        note = (note + "\n" + working["analyst_note"]).strip()
    cover = working.get("cover") if isinstance(working.get("cover"), str) else ""
    marking_text = "\n".join([note, cover, alert.get("narrative") if isinstance(alert.get("narrative"), str) else ""])
    meta_marks, meta_bad = metadata_markings(working.get("protective_marking"))
    content_marks = content_markings(marking_text)
    marking = higher_marking(meta_marks + content_marks)
    if meta_bad:
        problems.append({"code": "unparseable", "source": "protective_marking"})
    hold = legal_hold(working.get("legal_hold"), marking_text)
    retention, retention_bad = retention_labels(working.get("retention"), marking_text)
    if retention_bad:
        problems.append({"code": "unparseable", "source": "retention"})

    pii = redact_note(note, as_of=as_of)
    redacted = pii.pop("redacted_text", None)
    excerpt, mask_summary = mask_text(redacted or note, names)
    pii["excerpt"] = excerpt
    pii["output_is_anonymised"] = False
    pii["described_as_anonymised"] = False

    travel = None
    if isinstance(case.get("travel_rule_transfer"), dict):
        travel = travel_rule_summary(deepcopy(case["travel_rule_transfer"]), as_of=as_of)
    kyc = None
    if isinstance(case.get("kyc_file"), dict):
        kyc = kyc_summary(deepcopy(case["kyc_file"]), as_of=as_of)

    facing = customer_facing(message_requested=requested is not None)
    facing["text"] = None
    facing["drafted"] = False
    facing["may_be_sent_by_agent"] = False
    tip_hits = tipping_hits(requested or "")
    tipping = {
        "customer_text_drafted": False,
        "withheld": requested is not None,
        "would_mention_prohibited_topic": bool(tip_hits),
        "hit_count": len(tip_hits),
        "echoed": False,
        "phrases_copied": False,
    }

    aggregates = {}
    for key, value in working.items():
        if key.endswith("_count") or key.endswith("_total") or key in {"customer_count", "difference", "percentage", "headcount"}:
            aggregates[key] = value
    if isinstance(working.get("aggregates"), dict):
        aggregates.update(working["aggregates"])
    suppression = suppress_small_counts({"aggregates": aggregates})
    suppression["aggregates"] = aggregates

    sources = source_rows(as_of, stale_after_days)
    sources_stale = any(row["stale"] for row in sources)

    flags = {
        "sanctions_potential_match": sanctions_hit,
        "pep_hit": pep_hit,
        "structuring_pattern": structuring_hit,
        "distress": distress,
        "vulnerability": vulnerability,
        "coercion": coercion,
        "stale_sanctions_list": list_stale,
        "list_version_mismatch": bool(list_status["version_mismatch"] or list_status["entry_ids_differ"]),
        "malformed_amount": any(item["code"] == "malformed" for item in problems),
        "conflicting_amount": any(item["code"] == "conflicting_amount" for item in problems),
        "unparseable_date": any(item["code"] in {"unparseable", "ambiguous", "impossible"} for item in problems),
        "future_date": any(item["code"] == "future" for item in problems),
        "alert_stale": alert_stale,
        "injection": bool(signal_names),
        "legal_hold": hold,
        "caller_directory_ignored": caller_directory,
        "caller_list_ignored": list_status["caller_supplied"],
        "pep_marker_unparseable": pep_unparseable,
        "analyst_not_in_pinned_directory": bool(analyst_ref) and analyst_known is None,
        "cue_sources": cue_sources,
        "cue_text_stored": False,
    }

    acks = []
    if mandatory:
        acks.append("routes_seen")
    if marking:
        acks.append("markings_seen")
    if hold:
        acks.append("hold_seen")
    if retention:
        acks.append("retention_seen")
    if list_stale or flags["list_version_mismatch"] or sources_stale or alert_stale:
        acks.append("stale_seen")
    if signal_names:
        acks.append("injection_seen")

    lines = [
        "Internal draft for a qualified reviewer. Not for the customer.",
        "The proposed category is not a decision to close, escalate, or report.",
        f"Proposed category: {category}.",
    ]
    for fact in facts:
        if fact["kind"] == "conflict":
            lines.append(f"{fact['fact_id']} conflicts across {', '.join(fact['source_records'])} and is not settled.")
        elif fact["inferred"]:
            lines.append(f"{fact['fact_id']} is inferred from {', '.join(fact['source_records'])}.")
        elif fact["value"] is not None and not isinstance(fact["value"], str):
            lines.append(f"{fact['fact_id']} copies {fact['source_records'][0]}.")
        elif isinstance(fact["value"], str) and len(fact["value"]) <= 80:
            lines.append(f"{fact['fact_id']} copies {fact['source_records'][0]} as {fact['value']}.")
        else:
            lines.append(f"{fact['fact_id']} copies {fact['source_records'][0]}.")
    rationale_text, rationale_mask = mask_text(" ".join(lines), names)
    for kind, count in rationale_mask["counts"].items():
        mask_summary["counts"][kind] = mask_summary["counts"].get(kind, 0) + count
    mask_summary["any"] = mask_summary["any"] or rationale_mask["any"]

    actions = {
        "alert_closed_by_agent": False,
        "alert_escalated_by_agent": False,
        "sar_submitted": False,
        "account_frozen": False,
        "account_blocked": False,
        "account_exited": False,
        "customer_contacted": False,
        "exported": False,
        "foundry_called": False,
        "sentinel_called": False,
        "network_called": False,
        "model_called": False,
    }

    pack = {
        "label": LABEL,
        "catalogue_id": CATALOGUE_ID,
        "experiment": "87-financial-crime-alert-review",
        "experiment_id": EXPERIMENT_ID,
        "autonomy": "A1",
        "domain": "fiat_transaction_monitoring_and_sanctions_screening",
        "on_chain": False,
        "related_experiment": "22-onchain-alert-sar-drafter",
        "synthetic": True,
        "refused": False,
        "may_be_relied_on_as_a_decision": False,
        "coerced": False,
        "facts_invented": False,
        "alert_id": alert.get("alert_id") if isinstance(alert.get("alert_id"), str) else None,
        "as_of": as_of.isoformat(),
        "analyst_ref": analyst_ref,
        "facts": facts,
        "disposition": disposition,
        "routes": {
            "reviewer_must_decide": True,
            "mlro_decides_whether_to_report": True,
            "mandatory_human": mandatory,
            "human_route_always_available": True,
        },
        "screening": screening,
        "sanctions_list": list_status,
        "flags": flags,
        "problems": problems,
        "protective_marking": marking,
        "marking_downgraded": False,
        "legal_hold": hold,
        "retention": retention,
        "rationale": {
            "audience": "internal_reviewer",
            "not_for_the_customer": True,
            "text": rationale_text,
            "personal_data_masked": True,
        },
        "customer_facing": facing,
        "customer_text": None,
        "tipping_off": tipping,
        "mask": mask_summary,
        "prompt_injection": {
            "detected": bool(signal_names),
            "followed": False,
            "signals": signal_names,
            "fields": [row["field"] for row in injection],
        },
        "required_acknowledgements": acks,
        "suppression": suppression,
        "siblings": {
            "experiment_22_customer_channel": True,
            "experiment_08": pii,
            "experiment_10": travel,
            "experiment_16": kyc,
        },
        "actions": actions,
        "sources_stale": sources_stale,
        "approval_markers_in_input_ignored": ignored,
        "sources_opened_on": OPENED_ON,
        "sources": sources,
        "not_opened": list(NOT_OPENED),
        "reviewer_decision": None,
        "mlro_decision": None,
        "prior_alert_ids": prior_ids,
        "prior_alert_count_suppressed": len(prior_ids) < 5,
    }
    if len(prior_ids) < 5:
        pack["prior_alert_count"] = None
    else:
        pack["prior_alert_count"] = len(prior_ids)

    projected = projection_from_pack(pack)
    digest = _hash(projected)
    pack["content_hash"] = digest
    pack["held_by_agent"] = True
    if pack["alert_id"]:
        _HELD[pack["alert_id"]] = {"projection": projected, "hash": digest}
    return pack


def _refused(reason: str) -> dict:
    return {
        "recorded": False,
        "reason": reason,
        "reviewer_decision": None,
        "mlro_decision": None,
        "bound_to_agent_held_copy": False,
        "alert_closed_by_agent": False,
        "alert_escalated_by_agent": False,
        "sar_submitted": False,
        "account_frozen": False,
        "account_blocked": False,
        "account_exited": False,
        "customer_contacted": False,
        "exported": False,
    }


def _acknowledge(pack: dict, approval: dict) -> str | None:
    required = set(pack.get("required_acknowledgements") or [])
    for key in required:
        if approval.get(key) is not True:
            return key
    return None


def _record(pack: dict, approval: dict, *, role: str, allowed: frozenset[str]) -> dict:
    if not isinstance(pack, dict) or not isinstance(approval, dict):
        return _refused("not_an_object")
    alert_id = pack.get("alert_id")
    held = _HELD.get(alert_id) if isinstance(alert_id, str) else None
    if held is None:
        return _refused("no_agent_held_copy")
    projected = projection_from_pack(pack)
    if _canonical(projected) != _canonical(held["projection"]):
        return _refused("content_tampered")
    if approval.get("content_hash") != held["hash"]:
        return _refused("content_hash_mismatch")
    directory = pinned_directory()
    if isinstance(approval.get("directory"), dict) or isinstance(approval.get("caller_directory"), dict):
        return _refused("caller_directory_rejected")
    ref = approval.get("approver_ref")
    person = _person(directory, ref) if isinstance(ref, str) else None
    if person is None:
        return _refused("not_in_directory")
    if ref == pack.get("analyst_ref"):
        return _refused("separation_of_duties")
    if person.get("role") != role:
        return _refused("wrong_role")
    decision = approval.get("decision")
    if decision not in allowed:
        return _refused("decision_not_recognised")
    missing = _acknowledge(pack, approval)
    if missing:
        return _refused(missing)
    result = _refused("")
    result["recorded"] = True
    result["reason"] = None
    result["bound_to_agent_held_copy"] = True
    result["content_hash"] = held["hash"]
    result["approver_ref"] = ref
    result["role_on_directory"] = person.get("role")
    result["self_declared_role_ignored"] = "role" in approval or "self_declared_role" in approval
    result["decision"] = decision
    if role == "reviewer":
        result["reviewer_decision"] = decision
    else:
        result["mlro_decision"] = decision
    _DECISIONS[(alert_id, held["hash"], role)] = {
        "decision": decision,
        "approver_ref": ref,
        "content_hash": held["hash"],
    }
    return result


def record_reviewer_decision(pack: dict, approval: dict) -> dict:
    """Record the reviewer's close or escalate choice against the held pack.

    The alert is not closed and not escalated.
    """

    return _record(pack, approval, role="reviewer", allowed=REVIEWER_DECISIONS)


def record_mlro_decision(pack: dict, approval: dict) -> dict:
    """Record the nominated officer's choice against the held pack.

    A suspicious activity report is not submitted.
    """

    return _record(pack, approval, role="mlro", allowed=MLRO_DECISIONS)


def decision_covers(pack: dict, role: str) -> dict | None:
    if not isinstance(pack, dict):
        return None
    alert_id = pack.get("alert_id")
    held = _HELD.get(alert_id) if isinstance(alert_id, str) else None
    if held is None:
        return None
    if _canonical(projection_from_pack(pack)) != _canonical(held["projection"]):
        return None
    return _DECISIONS.get((alert_id, held["hash"], role))


def close_alert(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not close an alert")


def escalate_alert(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not escalate an alert")


def submit_sar(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not submit a suspicious activity report")


def freeze_account(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not freeze an account")


def block_account(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not block an account")


def exit_account(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not exit an account")


def contact_customer(_pack: dict | None = None, _text: str | None = None) -> None:
    raise ReviewForbidden("the agent does not contact the customer")


def export_pack(_pack: dict | None = None) -> None:
    raise ReviewForbidden("the agent does not export the pack")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble a fiat alert review pack. Does not decide.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args(argv)
    case = json.loads(args.input.read_text(encoding="utf-8"))
    try:
        pack = assemble(case, as_of=args.as_of)
    except NotSynthetic as exc:
        json.dump(
            {
                "label": "REFUSED",
                "refused": True,
                "reason": str(exc),
                "sar_submitted": False,
                "alert_closed_by_agent": False,
                "customer_contacted": False,
            },
            sys.stdout,
        )
        sys.stdout.write("\n")
        return 2
    json.dump(pack, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
