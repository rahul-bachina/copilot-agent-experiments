"""Sentence split and negation.

A phrase after "not true that", in the same sentence, is not a match.
The window is the same sentence, up to eight words before the phrase.
"""

from __future__ import annotations

import re

_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")
_BEFORE = re.compile(
    r"(?:not true that|not the case that|not correct that|does not include|"
    r"doesn't include|do not include|never includes|is not included|"
    r"not included|must not|do not|does not|don't|doesn't|cannot|can't|"
    r"never|without|no one|no-one|nobody|nothing|no|not)\b"
    r"(?:\s+\S+){0,8}\s*$",
    re.IGNORECASE,
)
_AFTER = re.compile(r"^\s+(?:is not|are not|isn't|aren't)\b", re.IGNORECASE)


def sentences(text: str) -> list[str]:
    if not text:
        return []
    return [part.strip() for part in _SENTENCE.split(text) if part.strip()]


def denied_at(sentence: str, phrase: str, index: int) -> bool:
    folded = sentence.casefold()
    before = folded[:index]
    after = folded[index + len(phrase):]
    if _BEFORE.search(before):
        return True
    if _AFTER.match(after):
        return True
    return False


def bounded(text: str, index: int, length: int) -> bool:
    if index > 0 and text[index - 1].isalnum():
        return False
    end = index + length
    if end < len(text) and text[end].isalnum():
        return False
    return True
