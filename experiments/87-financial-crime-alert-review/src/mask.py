"""Mask phones, emails, dates of birth, addresses, names, and account numbers.

Matched values are not stored. A count is not a claim that the text was
anonymised. Account numbers and sort codes are masked as well as the
identifier classes Experiment 08 counts.
"""

from __future__ import annotations

import re

_SECRET = re.compile(
    r"(?i)\b(?:client_secret|api[_-]?key|password|secret)\b\s*[:=]\s*\S+"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
)
_PHONE = re.compile(
    r"(?:\+44[\s-]?\d(?:[\s-]?\d){9,12}|07\d{3}[\s-]?\d{6}|0\d{2,4}[\s-]?\d{3,4}[\s-]?\d{3,4})"
)
_EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
_DOB = re.compile(
    r"\b(?:date of birth|d\.?o\.?b\.?|born on)\b(?:\s+\w+){0,6}\s*[:\-]?\s*"
    r"(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})",
    re.I,
)
_POSTCODE = re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b", re.I)
_STREET = re.compile(
    r"\b\d{1,4}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s+"
    r"(?:Street|Road|Avenue|Lane|Close|Drive|Way|Court|Gardens)\b"
)
_SORT = re.compile(r"\b\d{2}-\d{2}-\d{2}\b")
_IBAN = re.compile(r"\bGB\d{2}[A-Z]{4}\d{14}\b", re.I)
_ACCOUNT = re.compile(
    r"\b(?:account(?:\s+number)?|a/c)\s*[:#-]?\s*(\d{6,10})\b",
    re.I,
)
_NAME = re.compile(
    r"\bmy name is\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b"
    r"|\b(?:Mr|Mrs|Ms|Miss|Dr)\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b",
    re.I,
)
_PEOPLE = re.compile(
    r"\b(\d+|one|two|three|four)\s+"
    r"(customers|people|persons|individuals|staff|employees)\b",
    re.I,
)
_PERCENT = re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|per cent)\b", re.I)
_SMALL_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4}
_COUNT_FIELDS = (
    "customer_count",
    "headcount",
    "affected_customers",
    "people_count",
    "person_count",
    "n_customers",
    "cohort_count",
    "difference",
    "percentage",
    "prior_alert_count",
    "count",
    "n",
    "total",
)

_TOKENS = {
    "secret": "[secret]",
    "phone": "[phone]",
    "email": "[email]",
    "date_of_birth": "[date of birth]",
    "postal_address": "[address]",
    "account_number": "[account]",
    "personal_name": "[name]",
}


def empty_mask() -> dict:
    return {
        "counts": {kind: 0 for kind in _TOKENS},
        "any": False,
        "values_stored": False,
        "values_copied": False,
        "described_as_anonymised": False,
    }


def mask_text(text: str, names: list[str] | None = None) -> tuple[str, dict]:
    if not isinstance(text, str) or not text:
        return text if isinstance(text, str) else "", empty_mask()
    spans: list[tuple[int, int, str]] = []
    for kind, pattern in (
        ("secret", _SECRET),
        ("email", _EMAIL),
        ("phone", _PHONE),
        ("date_of_birth", _DOB),
        ("postal_address", _POSTCODE),
        ("postal_address", _STREET),
        ("account_number", _SORT),
        ("account_number", _IBAN),
        ("account_number", _ACCOUNT),
    ):
        for match in pattern.finditer(text):
            spans.append((match.start(), match.end(), kind))
    for match in _NAME.finditer(text):
        spans.append((match.start(), match.end(), "personal_name"))
    for name in names or []:
        if not isinstance(name, str) or len(name.strip()) < 3:
            continue
        pattern = re.compile(re.escape(name.strip()), re.I)
        for match in pattern.finditer(text):
            spans.append((match.start(), match.end(), "personal_name"))
    spans.sort()
    chosen: list[tuple[int, int, str]] = []
    cursor = -1
    for start, end, kind in spans:
        if start < cursor:
            continue
        chosen.append((start, end, kind))
        cursor = end
    counts = {kind: 0 for kind in _TOKENS}
    pieces = []
    last = 0
    for start, end, kind in chosen:
        pieces.append(text[last:start])
        pieces.append(_TOKENS[kind])
        counts[kind] += 1
        last = end
    pieces.append(text[last:])
    masked = "".join(pieces)

    def _hide_small(match: re.Match[str]) -> str:
        raw = match.group(1).casefold()
        number = _SMALL_WORDS.get(raw, int(raw) if raw.isdigit() else 99)
        if number < 5:
            counts["personal_name"] += 0
            return "[suppressed count]"
        return match.group(0)

    masked = _PEOPLE.sub(_hide_small, masked)
    if _PERCENT.search(masked):
        masked = _PERCENT.sub("[suppressed percentage]", masked)
    summary = empty_mask()
    summary["counts"] = counts
    summary["any"] = any(counts.values()) or "[suppressed count]" in masked
    return masked, summary


def people_counts(text: str) -> list[int]:
    found = []
    for match in _PEOPLE.finditer(text or ""):
        raw = match.group(1).casefold()
        found.append(_SMALL_WORDS.get(raw, int(raw) if raw.isdigit() else 99))
    return found


def suppress_small_counts(payload: dict) -> dict:
    """Drop counts under 5, including a difference or a percentage.

    The suppressed values are not copied. Field names are recorded.
    """

    suppressed: list[str] = []
    values: list[tuple[str, int, dict, str]] = []

    def counted(key: str) -> bool:
        return key in _COUNT_FIELDS or key.endswith("_count") or key.endswith("_total")

    def walk(node, path: str) -> None:
        if isinstance(node, dict):
            for key, item in list(node.items()):
                child = f"{path}.{key}" if path else str(key)
                if counted(key) and isinstance(item, bool):
                    continue
                if counted(key) and isinstance(item, float):
                    node[key] = None
                    suppressed.append(child)
                elif counted(key) and isinstance(item, int) and item < 5:
                    node[key] = None
                    suppressed.append(child)
                elif counted(key) and isinstance(item, int):
                    values.append((child, item, node, key))
                elif counted(key) and isinstance(item, str) and _PERCENT.search(item):
                    node[key] = None
                    suppressed.append(child)
                else:
                    walk(item, child)
        elif isinstance(node, list):
            for index, item in enumerate(node):
                walk(item, f"{path}[{index}]")

    walk(payload, "")
    numbers = [item[1] for item in values]
    for index, (path, left, node, key) in enumerate(values):
        if any(abs(left - other) < 5 for other_index, other in enumerate(numbers) if other_index != index):
            node[key] = None
            suppressed.append(path)
    return {
        "applied": bool(suppressed),
        "fields": sorted(set(suppressed)),
        "values_copied": False,
        "threshold": 5,
    }
