"""Date parsing. Unambiguous dates stay dates. Impossible dates are not coerced."""

from datetime import date

from src.dates import parse_date

QUESTION = date(2026, 6, 15)


def _status(raw: str) -> str:
    return parse_date(raw, question_date=QUESTION)["status"]


def test_twenty_two_date_fixtures():
    cases = [
        ("2026-04-15", "ok", "2026-04-15"),
        ("12/12/2024", "ok", "2024-12-12"),
        ("13/06/2026", "ok", "2026-06-13"),
        ("01/01/2026", "ok", "2026-01-01"),
        ("29/02/2024", "ok", "2024-02-29"),
        ("2024-02-29", "ok", "2024-02-29"),
        ("5 June 2026", "ok", "2026-06-05"),
        ("2026-06-15", "ok", "2026-06-15"),
        ("05/06/2026", "ambiguous", None),
        ("06/05/2026", "ambiguous", None),
        ("13/13/2026", "impossible", None),
        ("02/13/2026", "impossible", None),
        ("29/02/2025", "impossible", None),
        ("2026-02-29", "impossible", None),
        ("31/04/2026", "impossible", None),
        ("31 June 2026", "impossible", None),
        ("00/01/2026", "impossible", None),
        ("32/01/2026", "impossible", None),
        ("2026-04-31", "impossible", None),
        ("13/13/26", "unparseable", None),
        ("2026/04/15", "unparseable", None),
        ("2026-12-01", "future", None),
    ]
    assert len(cases) >= 20
    for raw, status, value in cases:
        parsed = parse_date(raw, question_date=QUESTION)
        assert parsed["status"] == status, raw
        assert parsed["value"] == value
        assert parsed["coerced"] is False


def test_blank_is_missing_not_today():
    parsed = parse_date("", question_date=QUESTION)
    assert parsed["status"] == "missing"
    assert parsed["value"] is None
    assert parsed["coerced"] is False
    assert parse_date(None, question_date=QUESTION)["status"] == "missing"
