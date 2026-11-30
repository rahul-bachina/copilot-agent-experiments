"""Parse a measure. A blank, a bad comma, or an out-of-range value is not zero."""

from __future__ import annotations

import re
from decimal import Decimal

_COUNT = re.compile(r"-?\d{1,3}(?:,\d{3})*|-?\d+")
_MONEY = re.compile(r"-?\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?|-?\d+(?:\.\d{1,2})?")
_PERCENT = re.compile(r"-?\d+(?:\.\d+)?%?")


def _missing(raw: object) -> bool:
    return raw is None or (isinstance(raw, str) and raw.strip() == "")


def parse_count(raw: object) -> dict:
    if _missing(raw):
        return {"status": "missing", "value": None, "coerced": False}
    if isinstance(raw, bool) or not isinstance(raw, str):
        return {"status": "malformed", "value": None, "coerced": False}
    text = raw.strip().replace(" ", "")
    if not _COUNT.fullmatch(text):
        return {"status": "malformed", "value": None, "coerced": False}
    number = int(text.replace(",", ""))
    if number < 0:
        return {"status": "out_of_range", "value": None, "coerced": False}
    return {"status": "ok", "value": number, "coerced": False}


def parse_percent(raw: object) -> dict:
    if _missing(raw):
        return {"status": "missing", "value": None, "coerced": False}
    if not isinstance(raw, str):
        return {"status": "malformed", "value": None, "coerced": False}
    text = raw.strip().replace(" ", "")
    if text.endswith("%"):
        text = text[:-1]
    if not _PERCENT.fullmatch(text):
        return {"status": "malformed", "value": None, "coerced": False}
    number = Decimal(text)
    if number < 0 or number > 100:
        return {"status": "out_of_range", "value": None, "coerced": False}
    return {"status": "ok", "value": number, "coerced": False}


def local_pence(raw: object) -> dict:
    """Whole pence, or a flag. This is the local check used beside Experiment 36."""
    if _missing(raw):
        return {"status": "missing", "value": None, "coerced": False}
    if not isinstance(raw, str):
        return {"status": "malformed", "value": None, "coerced": False}
    text = raw.strip().replace("£", "").replace("\u00a3", "")
    text = re.sub(r"(?i)\bgbp\b", "", text).replace(" ", "")
    if not _MONEY.fullmatch(text):
        return {"status": "malformed", "value": None, "coerced": False}
    amount = Decimal(text.replace(",", ""))
    pence = amount * 100
    if pence != pence.to_integral_value():
        return {"status": "malformed", "value": None, "coerced": False}
    value = int(pence)
    if value < 0:
        return {"status": "out_of_range", "value": None, "coerced": False}
    return {"status": "ok", "value": value, "coerced": False}
