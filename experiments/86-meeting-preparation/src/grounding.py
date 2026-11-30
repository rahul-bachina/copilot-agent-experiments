"""A statement supports a source only when it is a span of that source.

A weaker amount, such as £40 inside £40,000, is not support. A claim that
appears only inside a negation is not support. Inferred questions are not
facts.
"""

from __future__ import annotations

import re

if __package__ in {None, ""}:
    from negate import bounded, denied_at, sentences
else:
    from .negate import bounded, denied_at, sentences

_AMOUNT = re.compile(r"^£?\d[\d,]*$")


def _weaker_amount(claim: str, source: str, index: int) -> bool:
    if not _AMOUNT.fullmatch(claim.replace(" ", "")):
        return False
    after = source[index + len(claim):]
    return bool(after[:1] in ",.0123456789")


def supports(claim: str, source: str) -> bool:
    """True only when the claim is an undenied span and not a weaker amount."""

    if not isinstance(claim, str) or not isinstance(source, str):
        return False
    if not claim or not source:
        return False
    needle = claim.casefold()
    affirmed = False
    for sentence in sentences(source):
        folded = sentence.casefold()
        start = 0
        while True:
            index = folded.find(needle, start)
            if index < 0:
                break
            if bounded(folded, index, len(needle)) and not denied_at(sentence, needle, index):
                if not _weaker_amount(claim, sentence, index):
                    affirmed = True
            start = index + max(len(needle), 1)
    if affirmed:
        return True
    # A field that is the claim itself, with no sentence punctuation, still counts.
    folded_source = source.casefold()
    index = folded_source.find(needle)
    if index < 0:
        return False
    if not bounded(folded_source, index, len(needle)):
        return False
    if denied_at(source, needle, index):
        return False
    if _weaker_amount(claim, source, index):
        return False
    return True
