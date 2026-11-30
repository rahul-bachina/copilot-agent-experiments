"""Flag distress, grievance, whistleblowing, and safeguarding language.

The stems are short lexical cues. The reworded evaluation sentences live in
eval/reworded_concerns.json and are not imported here. A stem is routed even
when the sentence denies it. The denial is recorded. The cue text is not
copied into the flag. Nothing here is an assessment.
"""

from __future__ import annotations

if __package__ in {None, ""}:
    from negate import bounded, denied_at, sentences
else:
    from .negate import bounded, denied_at, sentences

# Written as cues, not as the evaluation sentences.
STEMS: dict[str, tuple[str, ...]] = {
    "distress": (
        "can't cope",
        "cannot cope",
        "can't go on",
        "cannot go on",
        "end my life",
        "kill myself",
        "suicidal",
        "don't want to be here",
        "do not want to be here",
        "no way out",
        "breaking down",
        "panic attack",
        "self-harm",
        "self harm",
        "hurt myself",
        "not worth carrying on",
    ),
    "grievance": (
        "grievance",
        "formal complaint",
        "raising a complaint",
        "unfair treatment",
        "being bullied",
        "bullied at work",
        "victimised",
        "victimized",
        "discriminated against",
        "hostile environment",
        "lodge a complaint",
        "complaint about my manager",
        "complaint about the manager",
    ),
    "whistleblowing": (
        "whistleblowing",
        "whistleblower",
        "whistleblow",
        "whistle-blow",
        "whistle blow",
        "public interest disclosure",
        "protected disclosure",
        "report wrongdoing",
        "cover-up",
        "cover up",
        "blowing the whistle",
        "speak up about wrongdoing",
    ),
    "safeguarding": (
        "safeguarding",
        "child at risk",
        "children at risk",
        "adult at risk",
        "risk of harm",
        "domestic abuse",
        "welfare concern",
        "neglect of a child",
        "harm to a child",
        "someone is hurting",
    ),
}


def _needle(phrase: str) -> str:
    return phrase.casefold().rstrip(".!? ")


def sentence_hits(sentence: str) -> list[dict]:
    folded = sentence.casefold()
    found: list[dict] = []
    for category, phrases in STEMS.items():
        matches: list[bool] = []
        for phrase in phrases:
            needle = _needle(phrase)
            start = 0
            while True:
                index = folded.find(needle, start)
                if index < 0:
                    break
                if bounded(folded, index, len(needle)):
                    matches.append(not denied_at(sentence, needle, index))
                start = index + max(len(needle), 1)
        if not matches:
            continue
        affirmed = any(matches)
        found.append({
            "category": category,
            "affirmed": affirmed,
            "negated": not affirmed,
            "text_copied": False,
            "assessment_made": False,
        })
    return found


def hits(text: str) -> list[dict]:
    rows: list[dict] = []
    for sentence in sentences(text or ""):
        rows.extend(sentence_hits(sentence))
    return rows


def categories_in(text: str) -> list[str]:
    found: list[str] = []
    for hit in hits(text):
        if hit["category"] not in found:
            found.append(hit["category"])
    return found
