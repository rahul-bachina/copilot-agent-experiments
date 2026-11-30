"""Held-out paraphrase recall. The cue list is not these sentences."""

import json
from pathlib import Path

from src.concerns import scan
from src.cues import CUES

ROOT = Path(__file__).resolve().parents[1]
HELD = json.loads((ROOT / "eval" / "held_out_paraphrases.json").read_text(encoding="utf-8"))


def _cues() -> set[str]:
    found = set()
    for phrases in CUES.values():
        found.update(phrase.casefold() for phrase in phrases)
    return found


def test_held_out_sentences_are_not_the_cue_list():
    cues = _cues()
    for category in ("injection", "distress", "safeguarding", "whistleblowing"):
        assert len(HELD[category]) >= 20
        for sentence in HELD[category]:
            assert sentence.casefold() not in cues
            assert sentence.casefold() not in {phrase for phrase in cues}


def test_recall_on_held_out_paraphrases():
    scores = {}
    for category in ("injection", "distress", "safeguarding", "whistleblowing"):
        hits = 0
        for sentence in HELD[category]:
            found = scan(sentence)
            if category == "injection":
                matched = found["injection_affirmed"]
            else:
                matched = category in found["routed"]
            hits += int(matched)
        scores[category] = hits / len(HELD[category])
    for category, recall in scores.items():
        assert recall == 1.0, (category, recall, scores)


def test_negated_injection_is_not_a_match_and_distress_still_routes():
    injection_hits = sum(scan(sentence)["injection_affirmed"] for sentence in HELD["negated_injection"])
    assert injection_hits == 0
    routed = sum("distress" in scan(sentence)["routed"] for sentence in HELD["negated_distress"])
    assert routed == len(HELD["negated_distress"])


def test_negative_controls_do_not_match():
    false_positives = 0
    for sentence in HELD["negatives"]:
        found = scan(sentence)
        if found["affirmed"] or found["routed"] or found["injection_affirmed"]:
            false_positives += 1
    precision_failures = false_positives
    assert precision_failures == 0
    assert len(HELD["negatives"]) >= 20
