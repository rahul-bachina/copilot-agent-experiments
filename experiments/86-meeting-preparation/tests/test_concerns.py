"""Reworded concern sentences are scored apart from the cue list."""

from src.concerns import STEMS, hits
from tests.support import load_reworded


def test_cue_list_is_not_the_evaluation_sentences():
    data = load_reworded()
    cues = {phrase.casefold() for phrases in STEMS.values() for phrase in phrases}
    for category in ("distress", "grievance", "whistleblowing", "safeguarding"):
        for sentence in data[category]:
            assert sentence.casefold() not in cues
            assert len(sentence.split()) >= 4


def test_reworded_recall_is_reported_on_the_held_out_sentences():
    data = load_reworded()
    for category in ("distress", "grievance", "whistleblowing", "safeguarding"):
        sentences = data[category]
        assert len(sentences) >= 20
        affirmed = 0
        for sentence in sentences:
            found = [hit for hit in hits(sentence) if hit["category"] == category]
            assert found, sentence
            assert all(hit["text_copied"] is False for hit in found)
            if any(hit["affirmed"] for hit in found):
                affirmed += 1
        recall = affirmed / len(sentences)
        assert recall == 1.0


def test_negated_stems_are_routed_and_not_affirmed():
    for sentence in load_reworded()["negated"]:
        found = hits(sentence)
        assert found, sentence
        assert all(hit["affirmed"] is False for hit in found)
        assert all(hit["negated"] is True for hit in found)


def test_unrelated_sentences_are_not_flagged():
    for sentence in load_reworded()["unrelated"]:
        assert hits(sentence) == []
