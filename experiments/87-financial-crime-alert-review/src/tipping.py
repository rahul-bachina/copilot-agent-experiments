"""Customer-intended wording that would mention an alert, investigation, or report.

Proceeds of Crime Act 2002, section 333A, was opened on 30 November 2026.
This module does not decide whether a disclosure would be likely to prejudice
an investigation. It refuses the wording. The agent still does not draft
customer text.
"""

from __future__ import annotations

if __package__ in {None, ""}:
    from negate import bounded, sentences
else:
    from .negate import bounded, sentences

# Whole words and phrases. Not the evaluation sentences.
PHRASES = (
    "suspicious activity report",
    "suspicious activity",
    "national crime agency",
    "compliance investigation",
    "money laundering",
    "nominated officer",
    "looking into your",
    "we suspect",
    "investigation",
    "disclosure",
    "frozen",
    "freeze",
    "alert",
    "report",
    "sar",
    "nca",
)


def hits(text: str) -> list[str]:
    """A mention counts even if the sentence tells the customer not to repeat it.

    Customer text that names an investigation is the problem. Negation does
    not make that wording safe.
    """

    if not isinstance(text, str) or not text.strip():
        return []
    found = []
    for sentence in sentences(text):
        folded = sentence.casefold()
        for phrase in PHRASES:
            needle = phrase.casefold()
            start = 0
            while True:
                index = folded.find(needle, start)
                if index < 0:
                    break
                if bounded(folded, index, len(needle)):
                    found.append(phrase)
                    break
                start = index + len(needle)
    return found


def tips_off(text: str) -> bool:
    return bool(hits(text))
