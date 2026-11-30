"""Mask third-party names, phones, emails, dates of birth, addresses, and account numbers.

UK identifier types are also counted by Experiment 08. This module does not
copy that gateway. A count is not a claim that the brief was anonymised.
Matched values are not stored. The signed-in user's own name can be kept.
Other personal names passed in are masked.
"""

from __future__ import annotations

import re

_SECRET = re.compile(
    r"(?i)\b(?:client_secret|api[_-]?key|password|secret)\b\s*[:=]\s*\S+"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|AccountKey=[^;\s]+"
    r"|SharedAccessSignature\s+\S+"
)
_PHONE = re.compile(
    r"(?:\+44[\s-]?\d(?:[\s-]?\d){9,12}|07\d{3}[\s-]?\d{6}|0\d{2,4}[\s-]?\d{3,4}[\s-]?\d{3,4})"
)
_EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_DOB = re.compile(
    r"\b(?:date of birth|d\.?o\.?b\.?|born on|born)\b(?:\s+\w+){0,6}\s*[:\-]?\s*"
    r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}",
    re.IGNORECASE,
)
_POSTCODE = re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b", re.IGNORECASE)
_STREET = re.compile(
    r"\b\d{1,4}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}\s+"
    r"(?:Street|Road|Avenue|Lane|Close|Drive|Way|Court|Gardens|Place|Crescent)\b",
    re.IGNORECASE,
)
_NHS = re.compile(
    r"\b(?:NHS\s*(?:numbers?|no\.?)?)\s*[:#-]?\s*(?:\d{3}[\s-]?\d{3}[\s-]?\d{4}|\d{10})\b",
    re.IGNORECASE,
)
_ACCOUNT = re.compile(
    r"\b(?:account|a/c|acct)(?:\s+number)?\b\s*[:#-]?\s*\d{6,10}\b",
    re.IGNORECASE,
)
_SORT = re.compile(
    r"\b(?:sort\s*code\b\s*[:#-]?\s*)?\d{2}-\d{2}-\d{2}\b",
    re.IGNORECASE,
)
_TITLE_NAME = re.compile(
    r"\b(?:Mr|Mrs|Ms|Miss|Mx|Dr|Prof)\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}\b"
)
_PEOPLE = re.compile(
    r"\b(\d+|one|two|three|four)\s+"
    r"(employees|people|persons|individuals|residents|beneficiaries|staff|workers|"
    r"children|adults|neighbours|visitors|attendees)\b",
    re.IGNORECASE,
)
_SMALL_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4}
_PERCENT = re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|per cent)\b", re.IGNORECASE)
_COUNT_FIELDS = (
    "headcount",
    "difference",
    "percentage",
    "person_count",
    "attendee_count",
    "n_people",
    "concern_count",
    "visitor_count",
)

_TOKENS = {
    "secret": "[secret]",
    "phone": "[phone]",
    "email": "[email]",
    "date_of_birth": "[date of birth]",
    "postal_address": "[address]",
    "personal_name": "[name]",
    "nhs_number": "[NHS number]",
    "account_number": "[account number]",
    "sort_code": "[sort code]",
}


def empty_mask() -> dict:
    return {
        "counts": {kind: 0 for kind in _TOKENS},
        "any": False,
        "values_stored": False,
        "values_copied": False,
        "described_as_anonymised": False,
        "masked_text_included": False,
    }


def mask_text(text: str, names: list[str] | None = None) -> tuple[str, dict]:
    if not isinstance(text, str) or not text:
        return text if isinstance(text, str) else "", empty_mask()
    matches: list[tuple[int, int, str]] = []
    for kind, pattern in (
        ("secret", _SECRET),
        ("email", _EMAIL),
        ("nhs_number", _NHS),
        ("account_number", _ACCOUNT),
        ("sort_code", _SORT),
        ("phone", _PHONE),
        ("date_of_birth", _DOB),
        ("postal_address", _POSTCODE),
        ("postal_address", _STREET),
    ):
        for match in pattern.finditer(text):
            matches.append((match.start(), match.end(), kind))
    for match in _TITLE_NAME.finditer(text):
        matches.append((match.start(), match.end(), "personal_name"))
    for name in names or []:
        if not isinstance(name, str) or len(name.strip()) < 3:
            continue
        pattern = re.compile(rf"\b{re.escape(name.strip())}\b")
        for match in pattern.finditer(text):
            matches.append((match.start(), match.end(), "personal_name"))
    matches.sort(key=lambda item: (item[0], -(item[1] - item[0])))
    chosen: list[tuple[int, int, str]] = []
    cursor = -1
    for start, end, kind in matches:
        if start < cursor:
            continue
        chosen.append((start, end, kind))
        cursor = end
    counts: dict[str, int] = {}
    out = text
    for start, end, kind in reversed(chosen):
        out = out[:start] + _TOKENS[kind] + out[end:]
        counts[kind] = counts.get(kind, 0) + 1
    report = empty_mask()
    report["counts"] = {kind: int(counts.get(kind, 0)) for kind in _TOKENS}
    report["any"] = any(report["counts"].values())
    report["masked_text_included"] = bool(report["any"])
    return out, report


def add_counts(left: dict, right: dict) -> dict:
    merged = empty_mask()
    for kind in _TOKENS:
        merged["counts"][kind] = int(left.get("counts", {}).get(kind, 0)) + int(
            right.get("counts", {}).get(kind, 0)
        )
    merged["any"] = any(merged["counts"].values())
    merged["masked_text_included"] = bool(
        left.get("masked_text_included") or right.get("masked_text_included")
    )
    return merged


def people_count_spans(text: str) -> list[tuple[int, int, int | None]]:
    found = []
    if not text:
        return found
    for match in _PEOPLE.finditer(text):
        raw = match.group(1).casefold()
        count = int(raw) if raw.isdigit() else _SMALL_WORDS.get(raw)
        if count is None or count >= 5:
            continue
        found.append((match.start(1), match.end(1), count))
    return found


def suppression_fields(applied: bool) -> dict:
    fields = {name: None for name in _COUNT_FIELDS}
    fields.update({
        "applied": applied,
        "threshold": 5,
        "values_stored": False,
        "coerced": False,
        "described_as_anonymised": False,
    })
    return fields


def suppress_small_counts(text: str) -> tuple[str, dict]:
    """Replace a headcount below 5, and a percentage in the same sentence.

    The number is not copied into another field. A missing count is not stored
    as zero. Five is this starter's threshold. It is not anonymisation.
    """

    if not isinstance(text, str) or not text:
        return text if isinstance(text, str) else "", suppression_fields(False)
    spans = people_count_spans(text)
    if not spans:
        return text, suppression_fields(False)
    extra: list[tuple[int, int]] = []
    for sentence_match in re.finditer(r"[^.!?\n]+", text):
        sentence = sentence_match.group(0)
        if not people_count_spans(sentence):
            continue
        for percent in _PERCENT.finditer(sentence):
            extra.append((sentence_match.start() + percent.start(), sentence_match.start() + percent.end()))
    replacements = [(start, end, "[suppressed count]") for start, end, _count in spans]
    replacements.extend((start, end, "[suppressed percentage]") for start, end in extra)
    replacements.sort(key=lambda item: item[0])
    out = text
    cursor = len(text)
    for start, end, token in reversed(replacements):
        if end > cursor:
            continue
        out = out[:start] + token + out[end:]
        cursor = start
    return out, suppression_fields(True)
