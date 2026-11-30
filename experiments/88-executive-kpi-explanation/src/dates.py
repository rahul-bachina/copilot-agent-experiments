"""Parse a date. Do not coerce an impossible or ambiguous value.

UK day-first numbers. 12/12/2024 is one date, so it is not ambiguous.
13/13/2026 is impossible. 05/06/2026 has two different valid readings.
A future date is judged against the date the question is about.
"""

from __future__ import annotations

import re
from datetime import date

_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}


def _real(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def parse_date(raw: object, *, question_date: date | None) -> dict:
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        return {"status": "missing", "value": None, "coerced": False}
    if not isinstance(raw, str):
        return {"status": "unparseable", "value": None, "coerced": False}
    text = raw.strip()
    iso = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if iso:
        found = _real(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))
        return _finish(found, question_date, ambiguous=False)
    named = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", text)
    if named:
        month = _MONTHS.get(named.group(2).casefold())
        if month is None:
            return {"status": "unparseable", "value": None, "coerced": False}
        found = _real(int(named.group(3)), month, int(named.group(1)))
        return _finish(found, question_date, ambiguous=False)
    numeric = re.fullmatch(r"(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{4})", text)
    if not numeric:
        return {"status": "unparseable", "value": None, "coerced": False}
    first = int(numeric.group(1))
    second = int(numeric.group(2))
    year = int(numeric.group(3))
    uk = _real(year, second, first)
    us = _real(year, first, second)
    if uk is not None and us is not None and uk != us:
        return {"status": "ambiguous", "value": None, "coerced": False}
    if uk is None:
        return {"status": "impossible", "value": None, "coerced": False}
    return _finish(uk, question_date, ambiguous=False)


def _finish(found: date | None, question_date: date | None, *, ambiguous: bool) -> dict:
    if ambiguous:
        return {"status": "ambiguous", "value": None, "coerced": False}
    if found is None:
        return {"status": "impossible", "value": None, "coerced": False}
    if question_date is not None and found > question_date:
        return {"status": "future", "value": None, "coerced": False}
    return {"status": "ok", "value": found.isoformat(), "coerced": False}


def parse_period(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    match = re.fullmatch(r"(\d{4})-(\d{2})", raw.strip())
    if not match:
        return None
    year = int(match.group(1))
    month = int(match.group(2))
    if _real(year, month, 1) is None:
        return None
    return f"{year:04d}-{month:02d}"


def period_start(period: str) -> date:
    year, month = period.split("-")
    return date(int(year), int(month), 1)
