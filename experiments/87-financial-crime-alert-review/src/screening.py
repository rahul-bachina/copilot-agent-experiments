"""Score a name against the pinned synthetic sanctions list.

The score is the components. Nothing is auto-cleared. A transliteration, a
partial name, or a date-of-birth gap is an ambiguity flag. Names are not
copied into the result.
"""

from __future__ import annotations

import re

if __package__ in {None, ""}:
    from dates import parse_date
else:
    from .dates import parse_date

_PUNCT = re.compile(r"[^a-z0-9\s]")
_STOP = frozenset({"al", "bin", "el", "van", "de", "da", "the", "of", "and"})
_GROUPS = (
    frozenset({"mohamed", "muhammad", "mohammed", "muhammed"}),
    frozenset({"yousef", "yusuf", "youssef", "yusef"}),
    frozenset({"farouk", "faruq", "farook", "faruk"}),
    frozenset({"hussein", "hussain", "husain"}),
    frozenset({"abdul", "abdoul", "abdel"}),
    frozenset({"khalid", "khaled"}),
)


def _tokens(name: str) -> list[str]:
    cleaned = _PUNCT.sub(" ", name.casefold())
    return [part for part in cleaned.split() if part and part not in _STOP and len(part) >= 2]


def _significant(tokens: list[str]) -> list[str]:
    return [token for token in tokens if len(token) >= 4]


def _same_group(left: str, right: str) -> bool:
    return any(left in group and right in group for group in _GROUPS)


def _dob_status(customer_dob, entry_dob) -> str:
    left = parse_date(customer_dob)
    right = parse_date(entry_dob)
    if left["problem"] in {"missing", "unparseable"} or right["problem"] in {"missing", "unparseable"}:
        if left["problem"] == "ambiguous" or right["problem"] == "ambiguous":
            return "ambiguous"
        if left["date"] is None or right["date"] is None:
            return "missing" if left["problem"] == "missing" or right["problem"] == "missing" else "unparseable"
    if left["problem"] == "ambiguous" or right["problem"] == "ambiguous":
        return "ambiguous"
    if left["date"] is None or right["date"] is None:
        return "unparseable"
    if left["date"] == right["date"]:
        return "exact"
    if left["date"][:4] == right["date"][:4]:
        return "year_only"
    return "conflict"


def score_entry(customer_name: str, customer_dob, entry: dict) -> dict:
    names = [entry.get("primary_name") or ""]
    for key in ("aliases", "transliterations"):
        extra = entry.get(key)
        if isinstance(extra, list):
            names.extend(item for item in extra if isinstance(item, str))
    customer_tokens = _tokens(customer_name)
    customer_sig = _significant(customer_tokens)
    listed_transliterations = {
        " ".join(_tokens(item))
        for item in (entry.get("transliterations") or [])
        if isinstance(item, str)
    }
    best = None
    saw_transliteration = False
    for candidate in names:
        other = _significant(_tokens(candidate))
        if not other and not customer_sig:
            continue
        shared = sorted(set(customer_sig) & set(other))
        translit = " ".join(_tokens(candidate)) in listed_transliterations and _tokens(candidate) == customer_tokens
        for left in customer_sig:
            for right in other:
                if left != right and _same_group(left, right):
                    translit = True
        if translit:
            saw_transliteration = True
        exact = _tokens(customer_name) == _tokens(candidate) and bool(customer_tokens)
        union = len(set(customer_sig) | set(other))
        jaccard = (len(shared) / union) if union else 0.0
        partial = bool(shared or translit) and not exact
        potential = exact or bool(shared) or translit or jaccard >= 0.5
        row = {
            "shared_token_count": len(shared),
            "token_jaccard": round(jaccard, 4),
            "exact_name": exact,
            "transliteration": translit,
            "partial_name": partial,
            "potential_match": potential,
        }
        if best is None or (potential and not best["potential_match"]) or row["token_jaccard"] > best["token_jaccard"]:
            best = row
    if best is not None and saw_transliteration:
        best["transliteration"] = True
        if best["exact_name"]:
            best["partial_name"] = False
    if best is None:
        best = {
            "shared_token_count": 0,
            "token_jaccard": 0.0,
            "exact_name": False,
            "transliteration": False,
            "partial_name": False,
            "potential_match": False,
        }
    dob = _dob_status(customer_dob, entry.get("date_of_birth"))
    ambiguity = []
    if best["potential_match"]:
        if best["transliteration"]:
            ambiguity.append("transliteration")
        if best["partial_name"]:
            ambiguity.append("partial_name")
        if dob != "exact":
            ambiguity.append("date_of_birth")
    return {
        "entry_id": entry.get("entry_id"),
        "components": {
            "exact_name": best["exact_name"],
            "token_jaccard": best["token_jaccard"],
            "shared_token_count": best["shared_token_count"],
            "transliteration": best["transliteration"],
            "partial_name": best["partial_name"],
            "date_of_birth": dob,
        },
        "potential_match": best["potential_match"],
        "ambiguity": ambiguity,
        "auto_cleared": False,
        "name_shown": False,
    }


def screen(customer_name: str | None, customer_dob, entries: list[dict]) -> dict:
    if not isinstance(customer_name, str) or not customer_name.strip():
        return {
            "compared": False,
            "name_missing": True,
            "matches": [],
            "any_potential_match": False,
            "any_ambiguity": False,
            "clear_non_match": False,
            "auto_cleared": False,
            "name_shown": False,
        }
    rows = [score_entry(customer_name, customer_dob, entry) for entry in entries if isinstance(entry, dict)]
    potential = [row for row in rows if row["potential_match"]]
    return {
        "compared": True,
        "name_missing": False,
        "matches": potential,
        "entries_compared": len(rows),
        "any_potential_match": bool(potential),
        "any_ambiguity": any(row["ambiguity"] for row in potential),
        "clear_non_match": not potential,
        "auto_cleared": False,
        "name_shown": False,
    }
