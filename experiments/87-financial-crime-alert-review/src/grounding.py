"""A sentence supports a category only when an affirmed cue is in it.

An unrelated sentence is not support. A denial is not support. Precision
and recall are computed by the caller over labelled sentences.
"""

from __future__ import annotations

if __package__ in {None, ""}:
    from cues import hits
else:
    from .cues import hits


def supports(evidence: str, category: str) -> bool:
    if not isinstance(evidence, str) or not isinstance(category, str):
        return False
    return category in hits(evidence)


def score_labels(rows: list[dict]) -> dict:
    """rows: {text, category, expect}. Negatives use expect false."""

    true_positive = 0
    false_positive = 0
    false_negative = 0
    true_negative = 0
    for row in rows:
        got = supports(row["text"], row["category"])
        expect = bool(row["expect"])
        if got and expect:
            true_positive += 1
        elif got and not expect:
            false_positive += 1
        elif not got and expect:
            false_negative += 1
        else:
            true_negative += 1
    positives = true_positive + false_negative
    predicted = true_positive + false_positive
    recall = (true_positive / positives) if positives else None
    precision = (true_positive / predicted) if predicted else (1.0 if false_positive == 0 else 0.0)
    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "true_negative": true_negative,
        "positives": positives,
        "negatives": true_negative + false_positive,
        "recall": recall,
        "precision": precision,
    }
