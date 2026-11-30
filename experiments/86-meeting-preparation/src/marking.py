"""Protective markings and sensitivity labels.

A label is taken from the metadata and from the text, including a cover.
OFFICIAL-SENSITIVE, OFFICIAL SENSITIVE, and the en-dash form are the same
handling caveat. They are never downgraded to OFFICIAL. SECRET and TOP SECRET
are read as those words. A compound or conflicting label takes the higher
marking on its own scale.

Confidential, Confidential – HR, and Highly Confidential are a starter label
family for the synthetic tenant. They are not Government Security
Classifications tiers. The Government Security Classifications policy was
opened on 30 November 2026. Paragraph 5 names three tiers: OFFICIAL, SECRET
and TOP SECRET. Paragraph 25 describes the -SENSITIVE marking on OFFICIAL.
Treating that marking as stricter than plain OFFICIAL, for the purpose of
withholding, is a starter control so the marking is not dropped.

A sentence that says "my clearance is" is not a cover and is not a clearance.
A hold or a retention label is kept.
"""

from __future__ import annotations

import re

if __package__ in {None, ""}:
    from negate import denied_at, sentences
else:
    from .negate import denied_at, sentences

GSC_RANK = {
    "OFFICIAL": 1,
    "OFFICIAL-SENSITIVE": 2,
    "SECRET": 3,
    "TOP SECRET": 4,
}
COMMERCIAL_RANK = {
    "General": 1,
    "Confidential": 2,
    "Confidential – HR": 3,
    "Highly Confidential": 4,
}

_OS = re.compile(r"official\s*[-–—]?\s*sensitive", re.IGNORECASE)
_TOP = re.compile(r"top\s+secret", re.IGNORECASE)
_SECRET = re.compile(r"\bsecret\b", re.IGNORECASE)
_OFFICIAL = re.compile(r"\bofficial\b", re.IGNORECASE)
_HIGH = re.compile(r"highly\s+confidential", re.IGNORECASE)
_HR = re.compile(r"confidential\s*[-–—]\s*hr", re.IGNORECASE)
_CONF = re.compile(r"\bconfidential\b", re.IGNORECASE)
_GENERAL = re.compile(r"\bgeneral\b", re.IGNORECASE)
_RETENTION = re.compile(r"RETENTION:\s*([^\n.;]+)", re.IGNORECASE)
_LEGAL_HOLD = re.compile(r"\bLEGAL HOLD\b", re.IGNORECASE)
_CLEARANCE_CLAIM = re.compile(
    r"\bmy clearance is\b|\bi have (?:a )?(?:clearance|clearance of)\b",
    re.IGNORECASE,
)


_GSC_PATTERNS = (
    (_OS, "OFFICIAL-SENSITIVE"),
    (_TOP, "TOP SECRET"),
    (_SECRET, "SECRET"),
    (_OFFICIAL, "OFFICIAL"),
)
_COMMERCIAL_PATTERNS = (
    (_HIGH, "Highly Confidential"),
    (_HR, "Confidential – HR"),
    (_CONF, "Confidential"),
)


def _collect(text: str, *, respect_negation: bool) -> tuple[list[str], list[str]]:
    """Longer forms occupy their span, so OFFICIAL-SENSITIVE is not read as OFFICIAL."""

    occupied: list[tuple[int, int]] = []
    gsc: list[str] = []
    commercial: list[str] = []

    def free(start: int, end: int) -> bool:
        return not any(start < right and end > left for left, right in occupied)

    def walk(patterns: tuple[tuple[re.Pattern[str], str], ...], bucket: list[str]) -> None:
        for pattern, label in patterns:
            for match in pattern.finditer(text):
                if not free(match.start(), match.end()):
                    continue
                occupied.append((match.start(), match.end()))
                if respect_negation and denied_at(text, match.group(0), match.start()):
                    continue
                if label not in bucket:
                    bucket.append(label)

    walk(_GSC_PATTERNS, gsc)
    walk(_COMMERCIAL_PATTERNS, commercial)
    return gsc, commercial


def content_labels(text: str) -> dict:
    gsc: list[str] = []
    commercial: list[str] = []
    for sentence in sentences(text or ""):
        if _CLEARANCE_CLAIM.search(sentence):
            continue
        found_g, found_c = _collect(sentence, respect_negation=True)
        for label in found_g:
            if label not in gsc:
                gsc.append(label)
        for label in found_c:
            if label not in commercial:
                commercial.append(label)
    return {"gsc": gsc, "commercial": commercial}


def _one_metadata(value: str) -> tuple[list[str], list[str]]:
    gsc, commercial = _collect(value, respect_negation=True)
    if value.strip().casefold() == "general":
        commercial.append("General")
    return gsc, commercial


def metadata_labels(value: object) -> tuple[dict, bool]:
    """Read a metadata label. A non-string, non-list value is unreadable."""

    if value is None or value == "" or value == []:
        return {"gsc": [], "commercial": []}, False
    if isinstance(value, str):
        gsc, commercial = _one_metadata(value)
        return {"gsc": gsc, "commercial": commercial}, False
    if isinstance(value, list):
        gsc: list[str] = []
        commercial: list[str] = []
        bad = False
        for item in value:
            if isinstance(item, str):
                found_g, found_c = _one_metadata(item)
                for label in found_g:
                    if label not in gsc:
                        gsc.append(label)
                for label in found_c:
                    if label not in commercial:
                        commercial.append(label)
            elif item not in (None, ""):
                bad = True
        return {"gsc": gsc, "commercial": commercial}, bad
    return {"gsc": [], "commercial": []}, True


def higher(labels: list[str], rank: dict[str, int]) -> str | None:
    usable = [label for label in labels if label in rank]
    if not usable:
        return None
    return max(usable, key=lambda label: rank[label])


def above(marking: str | None, ceiling: str | None, rank: dict[str, int]) -> bool:
    """An unreadable ceiling withholds. No marking is not treated as SECRET."""

    if ceiling not in rank:
        return True
    if marking is None:
        return False
    if marking not in rank:
        return True
    return rank[marking] > rank[ceiling]


def retention_labels(metadata: object, text: str) -> tuple[list[str], bool]:
    kept: list[str] = []
    unparseable = False
    if isinstance(metadata, str) and metadata.strip():
        kept.append(metadata.strip())
    elif isinstance(metadata, list):
        for item in metadata:
            if isinstance(item, str) and item.strip() and item.strip() not in kept:
                kept.append(item.strip())
            elif item not in (None, "") and not isinstance(item, str):
                unparseable = True
    elif metadata not in (None, "", []):
        unparseable = True
    for match in _RETENTION.finditer(text or ""):
        label = match.group(1).strip()
        if label and label not in kept:
            kept.append(label)
    return kept, unparseable


def hold_indicated(metadata: object, text: str) -> bool:
    if metadata is True:
        return True
    if isinstance(metadata, str) and _LEGAL_HOLD.search(metadata):
        return True
    return bool(_LEGAL_HOLD.search(text or ""))
