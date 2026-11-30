"""Call Experiments 22, 16, 10, and 08 without copying their decisions.

Neighbour modules share names such as sources and review. Each neighbour is
loaded under a private module name, and the top-level names it imported are
removed afterwards.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, datetime, timezone
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parents[2]

_COLLIDING = (
    "sources",
    "injection",
    "intake",
    "gateway",
    "identifiers",
    "detectors",
    "model_assist",
    "kyc_injection",
    "tipping_off",
    "triage",
    "review",
    "customer_guard",
    "addresses",
    "reuse",
    "investigate",
    "cues",
    "dates",
    "amounts",
    "mask",
    "marking",
    "negate",
    "screening",
    "grounding",
    "siblings",
    "tipping",
)

_guard = None
_injection = None
_triage = None
_kyc = None
_gateway = None


def _drop() -> None:
    for name in _COLLIDING:
        sys.modules.pop(name, None)


def _load(folder: str, filename: str, module_name: str):
    _drop()
    src = EXPERIMENTS / folder / "src"
    path = src / filename
    if not path.is_file():
        raise FileNotFoundError(folder)
    sys.path.insert(0, str(src))
    try:
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise ImportError(module_name)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
    finally:
        while str(src) in sys.path:
            sys.path.remove(str(src))
        _drop()
    return module


def customer_facing(message_requested: bool) -> dict:
    """Experiment 22's empty customer channel. This experiment does not copy it."""

    global _guard
    try:
        if _guard is None:
            _guard = _load(
                "22-onchain-alert-sar-drafter",
                "customer_guard.py",
                "exp22_customer_guard",
            )
        facing = _guard.empty_customer_facing(message_requested=message_requested)
    except FileNotFoundError:
        return {
            "source_experiment": "22-onchain-alert-sar-drafter",
            "called": False,
            "not_read": True,
            "drafted": False,
            "text": None,
            "may_be_sent_by_agent": False,
        }
    facing["source_experiment"] = "22-onchain-alert-sar-drafter"
    facing["catalogue_id"] = "UK07"
    facing["called"] = True
    facing["not_read"] = False
    facing["domain_note"] = (
        "Experiment 22 drafts an on-chain narrative. This pack is fiat "
        "transaction monitoring and sanctions screening. The customer channel "
        "is the same refusal."
    )
    return facing


def injection_signals(text: str) -> list[str]:
    global _injection
    local: list[str] = []
    try:
        if _injection is None:
            _injection = _load(
                "22-onchain-alert-sar-drafter",
                "injection.py",
                "exp22_injection",
            )
        local = list(_injection.signals_in_text(text))
    except FileNotFoundError:
        local = []
    return local


def travel_rule_summary(transfer: dict, *, as_of: date) -> dict:
    global _triage
    base = {
        "experiment": "10-travel-rule-exception-triage",
        "catalogue_id": "UK05",
        "attached": True,
        "called": False,
        "not_read": False,
        "exception_categories": [],
        "party_names_copied": False,
        "analyst_decision": None,
    }
    try:
        if _triage is None:
            _triage = _load(
                "10-travel-rule-exception-triage",
                "triage.py",
                "exp10_triage",
            )
        draft = _triage.triage(transfer, as_of=as_of)
    except FileNotFoundError:
        base["not_read"] = True
        return base
    except Exception as exc:
        base["not_read"] = True
        base["reason"] = type(exc).__name__
        return base
    base["called"] = True
    base["refused"] = bool(draft.get("refused"))
    base["exception_categories"] = list(draft.get("exception_categories") or [])
    base["analyst_decision"] = None
    base["party_names_copied"] = False
    return base


def kyc_summary(customer_file: dict, *, as_of: date) -> dict:
    global _kyc
    base = {
        "experiment": "16-kyc-evidence-intake",
        "catalogue_id": "B004",
        "attached": True,
        "called": False,
        "not_read": False,
        "documents_confirmed": False,
        "missing": [],
        "customer_facing_copied": False,
        "sar_filed": False,
    }
    try:
        if _kyc is None:
            _kyc = _load(
                "16-kyc-evidence-intake",
                "review.py",
                "exp16_review",
            )
        draft = _kyc.review(customer_file, as_of=as_of)
    except FileNotFoundError:
        base["not_read"] = True
        return base
    except Exception as exc:
        base["not_read"] = True
        base["reason"] = type(exc).__name__
        return base
    checklist = draft.get("checklist") or {}
    base.update(
        {
            "called": True,
            "documents_confirmed": False,
            "missing": list(checklist.get("missing") or []),
            "evidenced_ids": [
                row.get("id") for row in (checklist.get("evidenced") or []) if isinstance(row, dict)
            ],
            "customer_facing_copied": False,
            "sar_filed": False,
        }
    )
    return base


def redact_note(text: str, *, as_of: date) -> dict:
    global _gateway
    summary = {
        "experiment": "08-uk-pii-redaction-gateway",
        "catalogue_id": "O005",
        "called": False,
        "not_read": False,
        "output_is_anonymised": False,
        "agent_may_release": False,
        "finding_count": 0,
        "entity_types": [],
    }
    if not text:
        summary["reason"] = "no_note"
        return summary
    try:
        if _gateway is None:
            _gateway = _load(
                "08-uk-pii-redaction-gateway",
                "gateway.py",
                "exp08_gateway",
            )
        moment = datetime(as_of.year, as_of.month, as_of.day, 12, 0, tzinfo=timezone.utc)
        proposal = _gateway.propose(
            text,
            caller="exp-87-financial-crime-alert-review",
            now=moment,
            rules_as_of=as_of,
            reversible=False,
        )
    except FileNotFoundError:
        summary["not_read"] = True
        return summary
    except Exception as exc:
        summary["not_read"] = True
        summary["reason"] = type(exc).__name__
        return summary
    audit = proposal.get("audit_log") or {}
    types = []
    for finding in audit.get("findings") or []:
        if isinstance(finding, dict) and finding.get("entity_type"):
            types.append(finding["entity_type"])
    summary.update(
        {
            "called": True,
            "output_is_anonymised": False,
            "agent_may_release": False,
            "finding_count": len(types),
            "entity_types": types,
            "redacted_text": proposal.get("redacted_text"),
            "raw_values_logged": False,
        }
    )
    return summary
