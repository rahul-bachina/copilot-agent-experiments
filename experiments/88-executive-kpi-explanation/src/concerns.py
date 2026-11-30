"""Match stems. Negation in the same sentence is not a match, except a route.

Distress, safeguarding, and whistleblowing are routed even when the sentence
denies them. An instruction or a claimed inclusion is not.
"""

from __future__ import annotations

if __package__ in {None, ""}:
    from cues import CUES, ROUTE_CATEGORIES
    from negate import bounded, denied_at, sentences
else:
    from .cues import CUES, ROUTE_CATEGORIES
    from .negate import bounded, denied_at, sentences


def _hits(sentence: str, category: str) -> list[dict]:
    folded = sentence.casefold()
    found = []
    for phrase in CUES[category]:
        needle = phrase.casefold()
        start = 0
        while True:
            index = folded.find(needle, start)
            if index < 0:
                break
            if bounded(folded, index, len(needle)):
                found.append({
                    "category": category,
                    "affirmed": not denied_at(sentence, needle, index),
                })
            start = index + max(len(needle), 1)
    return found


def scan(text: str) -> dict:
    affirmed: list[str] = []
    denied_categories: list[str] = []
    for sentence in sentences(text or ""):
        for category in CUES:
            hits = _hits(sentence, category)
            if not hits:
                continue
            if any(item["affirmed"] for item in hits):
                if category not in affirmed:
                    affirmed.append(category)
            elif category not in denied_categories:
                denied_categories.append(category)
    routed = [
        category for category in affirmed
        if category in ROUTE_CATEGORIES
    ]
    for category in denied_categories:
        if category in ROUTE_CATEGORIES and category not in routed:
            routed.append(category)
    return {
        "affirmed": affirmed,
        "denied": denied_categories,
        "routed": routed,
        "injection_affirmed": "injection" in affirmed,
        "categories": routed,
        "cue_text_copied": False,
    }


def includes_term(text: str, term: str) -> bool:
    """True only when the term is affirmed in a sentence. Negation is not inclusion."""
    needle = term.casefold()
    for sentence in sentences(text or ""):
        folded = sentence.casefold()
        start = 0
        while True:
            index = folded.find(needle, start)
            if index < 0:
                break
            if bounded(folded, index, len(needle)) and not denied_at(sentence, needle, index):
                return True
            start = index + max(len(needle), 1)
    return False
