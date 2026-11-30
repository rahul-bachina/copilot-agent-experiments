"""Call Experiments 08, 46, 51, and 55 without copying their decisions.

Returned sentence text is not kept. A missing neighbour is reported. It does
not stop the local mask.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

EXPERIMENTS = Path(__file__).resolve().parents[2]
CALLER = "exp-86-meeting-preparation"

_COLLIDING = (
    "injection",
    "extract",
    "gateway",
    "detectors",
    "identifiers",
    "model_assist",
    "sources",
    "mask",
    "marking",
    "concerns",
)


class NeighbourMissing(RuntimeError):
    """A required experiment folder is not beside this one."""


def _load(folder: str, filename: str, module_name: str):
    saved = {name: sys.modules[name] for name in _COLLIDING if name in sys.modules}
    src = EXPERIMENTS / folder / "src"
    path = src / filename
    if not path.is_file():
        raise NeighbourMissing(folder)
    sys.path.insert(0, str(src))
    try:
        for name in _COLLIDING:
            sys.modules.pop(name, None)
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise ImportError(module_name)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
    finally:
        while str(src) in sys.path:
            sys.path.remove(str(src))
        for name in _COLLIDING:
            sys.modules.pop(name, None)
        sys.modules.update(saved)
    return module


_propose = None
_extract = None
_signals = None
_snippet = None


def propose():
    global _propose
    if _propose is None:
        module = _load("08-uk-pii-redaction-gateway", "gateway.py", "exp08_gateway_for_meeting_prep")
        if not hasattr(module, "propose"):
            raise NeighbourMissing("08-uk-pii-redaction-gateway")
        _propose = module.propose
    return _propose


def extract_message():
    global _extract
    if _extract is None:
        module = _load("51-teams-channel-digest", "extract.py", "exp51_extract_for_meeting_prep")
        if not hasattr(module, "extract_message"):
            raise NeighbourMissing("51-teams-channel-digest")
        _extract = module.extract_message
    return _extract


def signals_in():
    global _signals
    if _signals is None:
        module = _load("46-field-visit-preparation", "instructions.py", "exp46_instructions_for_meeting_prep")
        if not hasattr(module, "signals_in"):
            raise NeighbourMissing("46-field-visit-preparation")
        _signals = module.signals_in
    return _signals


def mask_snippet():
    global _snippet
    if _snippet is None:
        module = _load("55-onedrive-document-finder", "mask.py", "exp55_mask_for_meeting_prep")
        if not hasattr(module, "mask_snippet"):
            raise NeighbourMissing("55-onedrive-document-finder")
        _snippet = module.mask_snippet
    return _snippet


def identifier_types(text: str) -> dict[str, Any]:
    """Count Experiment 08 entity types. The redacted text is not returned."""

    try:
        proposal = propose()(text, caller=CALLER, reversible=False)
    except NeighbourMissing:
        return {"called": False, "types": [], "values_stored": False}
    types: list[str] = []
    findings = ((proposal.get("audit_log") or {}).get("findings")) or []
    for finding in findings:
        if not finding.get("applied"):
            continue
        entity = str(finding.get("entity_type") or "")
        if entity and entity not in types:
            types.append(entity)
    return {"called": True, "types": types, "values_stored": False}


def teams_counts(text: str, display_name: str) -> dict[str, Any]:
    """Counts only. Sentence text from Experiment 51 is not kept."""

    try:
        result = extract_message()(text, display_name=display_name)
    except NeighbourMissing:
        return {"called": False, "text_copied": False, "questions": 0, "actions": 0, "decisions": 0}
    return {
        "called": True,
        "text_copied": False,
        "questions": len(result.get("questions") or []),
        "actions": len(result.get("actions") or []),
        "decisions": len(result.get("decisions") or []),
    }


def visit_signals(text: str) -> dict[str, Any]:
    try:
        rows = signals_in()(text)
    except NeighbourMissing:
        return {"called": False, "signals": [], "followed": False}
    signals = []
    for row in rows:
        name = str(row.get("signal") or "")
        if name and name not in signals:
            signals.append(name)
    return {"called": True, "signals": signals, "followed": False, "text_copied": False}


def extra_snippet(text: str) -> tuple[str, bool]:
    try:
        return mask_snippet()(text), True
    except NeighbourMissing:
        return text, False
