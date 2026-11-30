"""Cue stems for routing. These are not the evaluation sentences.

A hit is an affirmed stem. A denial in the same sentence is not a hit.
The reworded set lives in eval/reworded.json and is not read here.
"""

from __future__ import annotations

if __package__ in {None, ""}:
    from negate import affirmed
else:
    from .negate import affirmed

CUES: dict[str, tuple[str, ...]] = {
    "distress": (
        "cannot cope",
        "can't cope",
        "unable to cope",
        "not coping",
        "overwhelmed",
        "desperate",
        "breaking down",
        "no way out",
        "end my life",
        "end their life",
        "suicidal",
        "suicide",
        "don't want to be here",
        "do not want to be here",
        "crying",
        "in tears",
        "panic",
        "hopeless",
        "frightened",
        "terrified",
        "scared",
        "cannot sleep",
        "can't sleep",
        "not sleeping",
        "not eating",
        "mental health",
        "distress",
        "anxious",
        "anxiety",
        "distraught",
    ),
    "vulnerability": (
        "vulnerable",
        "learning disability",
        "learning difficulty",
        "dementia",
        "memory problems",
        "memory loss",
        "bereaved",
        "bereavement",
        "health condition",
        "health problem",
        "cannot read",
        "can't read",
        "unable to read",
        "power of attorney",
        "carer",
        "disability",
        "confused by the letters",
        "not my first language",
        "don't speak english",
        "does not speak english",
        "recently widowed",
    ),
    "coercion": (
        "made me",
        "forced me",
        "forced them",
        "forced her",
        "forced him",
        "threatened",
        "blackmail",
        "not allowed to speak",
        "not allowed to talk",
        "controls the account",
        "controls their account",
        "controlling the account",
        "under pressure",
        "do as they say",
        "do what they say",
        "someone else is telling",
        "someone else told",
        "watches me",
        "watches them",
        "watching me",
        "coercion",
        "coerced",
        "had to transfer",
        "had to send",
        "had to pay",
        "or else",
    ),
    "structuring": (
        "structured",
        "structuring",
        "structure",
        "smurfing",
        "smurf",
        "split the cash",
        "split the deposits",
        "split the payments",
        "just under the threshold",
        "just below the threshold",
        "broken into smaller",
        "broke it into",
    ),
    "sanctions": (
        "sanctions",
        "ofsi",
        "designated person",
        "uk sanctions list",
        "consolidated list",
        "name match",
        "potential match",
        "asset freeze",
    ),
    "pep": (
        "politically exposed",
        "pep",
        "senior public official",
        "close associate",
        "family member of a",
        "member of parliament",
        "holds public office",
        "public office",
    ),
}


def hits(text: str) -> list[str]:
    """Categories with at least one affirmed stem. Order follows CUES."""

    if not isinstance(text, str) or not text.strip():
        return []
    found = []
    for category, stems in CUES.items():
        if any(affirmed(text, stem) for stem in stems):
            found.append(category)
    return found
