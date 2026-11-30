"""Date fixtures, including leap years and unambiguous numeric dates."""

from datetime import date

from src.dates import annotate, parse_date

CASES = [
    ("2024-02-29", "2024-02-29", None),
    ("2023-02-29", None, "impossible"),
    ("2024-02-30", None, "impossible"),
    ("12/12/2024", "2024-12-12", None),
    ("12-12-2024", "2024-12-12", None),
    ("13/01/2024", "2024-01-13", None),
    ("01/13/2024", "2024-01-13", None),
    ("05/06/2024", None, "ambiguous"),
    ("29/02/2024", "2024-02-29", None),
    ("29/02/2023", None, "impossible"),
    ("31/04/2024", None, "impossible"),
    ("00/01/2024", None, "impossible"),
    ("32/01/2024", None, "impossible"),
    ("12 December 2024", "2024-12-12", None),
    ("December 12, 2024", "2024-12-12", None),
    ("29 February 2024", "2024-02-29", None),
    ("29 February 2023", None, "impossible"),
    ("", None, "missing"),
    (None, None, "missing"),
    ("not a date", None, "unparseable"),
    ("2024-13-01", None, "impossible"),
    ("2026-11-20", "2026-11-20", None),
]


def test_twenty_date_fixtures():
    assert len(CASES) >= 20
    for raw, expected, problem in CASES:
        parsed = parse_date(raw)
        assert parsed["date"] == expected, raw
        assert parsed["problem"] == problem, raw
        if problem == "ambiguous":
            assert parsed["ambiguous"] is True
        if expected is not None:
            assert parsed["date"] != "0"


def test_future_and_leap_day_against_the_question_date():
    future = annotate("2026-12-01", date(2026, 11, 20))
    assert future["date"] == "2026-12-01"
    assert future["future"] is True
    same = annotate("12/12/2024", date(2026, 11, 20))
    assert same["ambiguous"] is False
    assert same["future"] is False
    leap = annotate("29/02/2024", date(2024, 3, 1))
    assert leap["date"] == "2024-02-29"
    assert leap["problem"] is None
