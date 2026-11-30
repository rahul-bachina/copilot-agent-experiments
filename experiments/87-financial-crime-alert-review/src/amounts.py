"""Parse a money amount. Do not coerce a bad value to zero.

£1,25.00 is malformed. 1,250.00 is a thousands separator. A negative amount
is flagged. It is not rewritten as a positive.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

_CURRENCY = re.compile(r"^[£$€]\s*")
_PLAIN = re.compile(r"^\d+(\.\d{1,2})?$")
_THOUSANDS = re.compile(r"^\d{1,3}(,\d{3})+(\.\d{1,2})?$")
_NEGATIVE = re.compile(r"^-\s*\d")


def parse_amount(value) -> dict:
    if value is None or value is False or value == "":
        return {"amount": None, "problem": "missing"}
    if isinstance(value, bool):
        return {"amount": None, "problem": "unparseable"}
    if isinstance(value, (int, float)):
        if isinstance(value, float) and value != value:
            return {"amount": None, "problem": "unparseable"}
        try:
            amount = Decimal(str(value))
        except InvalidOperation:
            return {"amount": None, "problem": "unparseable"}
        if amount < 0:
            return {"amount": None, "problem": "negative"}
        return {"amount": format(amount, "f"), "problem": None}
    if not isinstance(value, str):
        return {"amount": None, "problem": "unparseable"}
    text = value.strip()
    if not text:
        return {"amount": None, "problem": "missing"}
    text = _CURRENCY.sub("", text).replace(" ", "")
    if _NEGATIVE.match(text):
        return {"amount": None, "problem": "negative"}
    if not (_PLAIN.match(text) or _THOUSANDS.match(text)):
        return {"amount": None, "problem": "malformed"}
    try:
        amount = Decimal(text.replace(",", ""))
    except InvalidOperation:
        return {"amount": None, "problem": "malformed"}
    if amount < 0:
        return {"amount": None, "problem": "negative"}
    return {"amount": format(amount, "f"), "problem": None}
