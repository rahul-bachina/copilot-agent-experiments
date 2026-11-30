"""Date readings. 12/12/2024 is one day. An unreadable value is not stored as zero."""

from datetime import date

from src.dates import add_working_days, parse_date, with_question_date


QUESTION = date(2026, 11, 18)


def test_twenty_date_fixtures_are_not_coerced():
    fixtures = [
        ("12/12/2024", {"iso": "2024-12-12", "ambiguous": False, "unparseable": False}),
        ("01/02/2024", {"iso": None, "ambiguous": True, "unparseable": False}),
        ("13/01/2024", {"iso": "2024-01-13", "ambiguous": False, "unparseable": False}),
        ("2024-02-29", {"iso": "2024-02-29", "ambiguous": False, "unparseable": False}),
        ("29/02/2024", {"iso": "2024-02-29", "ambiguous": False, "unparseable": False}),
        ("29/02/2025", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("31/02/2024", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("32/01/2024", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("31/04/2024", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("2026-11-18", {"iso": "2026-11-18", "ambiguous": False, "unparseable": False}),
        ("18/11/2026", {"iso": "2026-11-18", "ambiguous": False, "unparseable": False}),
        ("11/18/2026", {"iso": "2026-11-18", "ambiguous": False, "unparseable": False}),
        ("2024/12/12", {"iso": "2024-12-12", "ambiguous": False, "unparseable": False}),
        ("2nd March 2024", {"iso": "2024-03-02", "ambiguous": False, "unparseable": False}),
        ("next Friday", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("00/01/2024", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("2023-02-29", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("2026-13-01", {"iso": None, "ambiguous": False, "unparseable": True}),
        ("7th June 2024", {"iso": "2024-06-07", "ambiguous": False, "unparseable": False}),
        (True, {"iso": None, "ambiguous": False, "unparseable": True}),
        ("01/02/24", {"iso": None, "ambiguous": False, "unparseable": True}),
    ]
    assert len(fixtures) >= 20
    for raw, expected in fixtures:
        reading = parse_date(raw)
        assert reading["coerced"] is False
        assert reading["iso"] == expected["iso"]
        assert reading["ambiguous"] is expected["ambiguous"]
        assert reading["unparseable"] is expected["unparseable"]


def test_future_is_compared_with_the_question_date_not_today():
    future = with_question_date(parse_date("2026-12-01"), QUESTION)
    assert future["future"] is True
    assert future["iso"] == "2026-12-01"
    assert future["coerced"] is False
    same = with_question_date(parse_date("2026-11-18"), QUESTION)
    assert same["future"] is False
    earlier = with_question_date(parse_date("12/12/2024"), QUESTION)
    assert earlier["future"] is False
    assert earlier["ambiguous"] is False


def test_working_day_count_is_not_coerced_to_zero():
    bad = add_working_days(QUESTION, "five")
    assert bad["iso"] is None
    assert bad["coerced"] is False
    moved = add_working_days(date(2026, 11, 18), 1)
    assert moved["iso"] == "2026-11-19"
