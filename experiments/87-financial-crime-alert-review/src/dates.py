"""Parse a date. Do not coerce an unreadable or impossible value.

12/12/2024 is one calendar day in either order, so it is not ambiguous.
05/06/2024 is ambiguous and is not chosen. 29/02/2024 is a leap day.
29/02/2023 is impossible. A future date is flagged against the as-of date
the caller named. Today's date is not used.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, datetime

_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}
_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_SLASH = re.compile(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$")
_D_MON_Y = re.compile(r"^(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})$")
_MON_D_Y = re.compile(r"^([A-Za-z]+)\s+(\d{1,2}),?\s+(\d{4})$")


def as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    parsed = parse_date(value)
    if parsed["date"] is None:
        raise ValueError(parsed["problem"] or "unparseable")
    return date.fromisoformat(parsed["date"])


def _valid(year: int, month: int, day: int) -> date | None:
    if month < 1 or month > 12 or day < 1 or year < 1900 or year > 2100:
        return None
    if day > calendar.monthrange(year, month)[1]:
        return None
    return date(year, month, day)


def _pack(found: date | None, problem: str | None, *, ambiguous: bool = False) -> dict:
    return {
        "date": found.isoformat() if found else None,
        "problem": problem,
        "ambiguous": ambiguous,
        "impossible": problem == "impossible",
        "unparseable": problem in {"unparseable", "missing"},
    }


def parse_date(value) -> dict:
    if value is None or value is False or value == "":
        return _pack(None, "missing")
    if isinstance(value, datetime):
        return _pack(value.date(), None)
    if isinstance(value, date):
        return _pack(value, None)
    if isinstance(value, (int, float)) or not isinstance(value, str):
        return _pack(None, "unparseable")
    text = value.strip()
    if not text:
        return _pack(None, "missing")

    iso = _ISO.match(text)
    if iso:
        found = _valid(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))
        if found is None:
            return _pack(None, "impossible")
        return _pack(found, None)

    named = _D_MON_Y.match(text)
    if named:
        month = _MONTHS.get(named.group(2).casefold())
        if month is None:
            return _pack(None, "unparseable")
        found = _valid(int(named.group(3)), month, int(named.group(1)))
        if found is None:
            return _pack(None, "impossible")
        return _pack(found, None)

    named = _MON_D_Y.match(text)
    if named:
        month = _MONTHS.get(named.group(1).casefold())
        if month is None:
            return _pack(None, "unparseable")
        found = _valid(int(named.group(3)), month, int(named.group(2)))
        if found is None:
            return _pack(None, "impossible")
        return _pack(found, None)

    slash = _SLASH.match(text)
    if slash:
        first, second, year = int(slash.group(1)), int(slash.group(2)), int(slash.group(3))
        if first == second:
            found = _valid(year, second, first)
            if found is None:
                return _pack(None, "impossible")
            return _pack(found, None)
        day_first = _valid(year, second, first)
        month_first = _valid(year, first, second)
        if day_first and month_first:
            return _pack(None, "ambiguous", ambiguous=True)
        if day_first:
            return _pack(day_first, None)
        if month_first:
            return _pack(month_first, None)
        return _pack(None, "impossible")

    return _pack(None, "unparseable")


def annotate(value, as_of: date | None) -> dict:
    parsed = parse_date(value)
    parsed["future"] = False
    if parsed["date"] and as_of is not None:
        parsed["future"] = date.fromisoformat(parsed["date"]) > as_of
    return parsed
