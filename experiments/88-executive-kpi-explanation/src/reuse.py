"""Call Experiments 20, 36, 54, and 53. Do not copy their rules."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parents[2]

_COLLIDING = (
    "sources",
    "injection",
    "figures",
    "narratives",
    "report",
    "classify",
    "reuse",
    "normalise",
    "siblings",
    "formulas",
    "model",
    "review",
    "narrative",
    "slides",
    "dates",
    "values",
    "cues",
    "concerns",
    "suppress",
    "explain",
    "negate",
)


class NeighbourMissing(RuntimeError):
    """A neighbouring experiment is not beside this folder."""


_cache: dict[str, object] = {}


def _load(folder: str, filename: str, module_name: str):
    if module_name in _cache:
        return _cache[module_name]
    saved = {name: sys.modules.get(name) for name in _COLLIDING}
    saved_path = list(sys.path)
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
            raise NeighbourMissing(folder)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = saved_path
        for name in _COLLIDING:
            sys.modules.pop(name, None)
        for name, saved_module in saved.items():
            if saved_module is not None:
                sys.modules[name] = saved_module
            else:
                sys.modules.pop(name, None)
    _cache[module_name] = module
    return module


def neighbours() -> dict:
    if "bundle" in _cache:
        return _cache["bundle"]  # type: ignore[return-value]
    figures = _load("20-complaints-root-cause-mi", "figures.py", "exp20_figures_for_d001")
    injection = _load("20-complaints-root-cause-mi", "injection.py", "exp20_injection_for_d001")
    normalise = _load("36-cross-source-validation", "normalise.py", "exp36_normalise_for_d001")
    review = _load("54-excel-assumption-review", "review.py", "exp54_review_for_d001")
    narrative = _load("53-powerpoint-narrative-builder", "narrative.py", "exp53_narrative_for_d001")
    bundle = {
        "count_figure": figures.count_figure,
        "sum_pence_figure": figures.sum_pence_figure,
        "sentence": figures.sentence,
        "assert_sentences": figures.assert_sentences,
        "scan_text": injection.scan_text,
        "normalise_value": normalise.normalise_value,
        "classify_values": normalise.classify_values,
        "display_fold": normalise.display_fold,
        "invent_benchmark": review.invent_benchmark,
        "assert_assumption": review.assert_assumption,
        "publish_deck": narrative.publish_deck,
        "send_deck": narrative.send_deck,
        "propose_outline": narrative.propose_outline,
    }
    _cache["bundle"] = bundle
    return bundle
