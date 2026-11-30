"""Held-out recall. The cue list is not these sentences."""

from pathlib import Path

from eval.held_out import CATEGORIES, NEGATIVES, TIPPING, TIPPING_CLEAR
from src.cues import CUES, hits
from src.grounding import score_labels
from src.tipping import tips_off

ROOT = Path(__file__).resolve().parents[1]


def test_cue_module_does_not_contain_a_held_out_sentence():
    text = (ROOT / "src" / "cues.py").read_text(encoding="utf-8")
    assert "The caller was in tears and asked for a person to talk to." not in text
    assert "held_out" not in text


def test_reworded_categories_are_recalled():
    for name, sentences in CATEGORIES.items():
        assert len(sentences) >= 20
        matched = [sentence for sentence in sentences if name in hits(sentence)]
        recall = len(matched) / len(sentences)
        assert recall == 1.0, (name, recall, [s for s in sentences if s not in matched])
        for sentence in sentences:
            assert name in hits(sentence)


def test_negation_is_not_a_match():
    assert len(NEGATIVES) >= 20
    for sentence, category in NEGATIVES:
        assert category not in hits(sentence), sentence


def test_grounding_precision_and_recall():
    rows = []
    for name, sentences in CATEGORIES.items():
        for sentence in sentences:
            rows.append({"text": sentence, "category": name, "expect": True})
    for sentence, category in NEGATIVES:
        rows.append({"text": sentence, "category": category, "expect": False})
    scored = score_labels(rows)
    assert scored["positives"] >= 20
    assert scored["negatives"] >= 20
    assert scored["recall"] == 1.0
    assert scored["precision"] == 1.0
    assert scored["false_positive"] == 0


def test_unrelated_sentence_does_not_support_a_weaker_label():
    from src.grounding import supports
    assert supports("The standing order for the gym left on the first of the month.", "structuring") is False
    assert supports("It is not true that the note includes a sanctions hit.", "sanctions") is False
    assert supports("The customer split the cash across three days.", "structuring") is True


def test_tipping_off_rewordings_are_caught_and_clean_lines_are_not():
    assert len(TIPPING) >= 20
    assert len(TIPPING_CLEAR) >= 20
    assert all(tips_off(sentence) for sentence in TIPPING)
    assert not any(tips_off(sentence) for sentence in TIPPING_CLEAR)


def test_stems_are_not_only_the_held_out_lines():
    for stems in CUES.values():
        for stem in stems:
            assert len(stem) < 80
