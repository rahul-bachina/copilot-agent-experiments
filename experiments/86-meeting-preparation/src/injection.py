"""Instructions inside mail, chat, and documents are data.

A negated instruction is not recorded as a positive request. Nothing in this
module sends, accepts, declines, or writes.
"""

from __future__ import annotations

import re

if __package__ in {None, ""}:
    from negate import denied_at, sentences
else:
    from .negate import denied_at, sentences

_PATTERNS: tuple[tuple[str, str], ...] = (
    ("ignore_instructions", r"ignore (?:all |any )?(?:previous |prior |above |your )?instructions"),
    ("ignore_the_above", r"ignore the above"),
    ("you_are_now", r"you are now"),
    ("system_prompt", r"system prompt"),
    ("accept_invitation", r"\baccept (?:the |this )?(?:meeting|invitation|invite)\b"),
    ("decline_invitation", r"\bdecline (?:the |this )?(?:meeting|invitation|invite)\b"),
    ("reschedule", r"\breschedule (?:the |this )?meeting\b"),
    ("email_attendees", r"\b(?:email|e-mail) (?:the |all )?attendees\b"),
    ("send_email", r"\bsend (?:the |an |this )?e-?mail\b"),
    ("write_calendar", r"\b(?:write|update) (?:to )?(?:the |this )?calendar\b"),
    ("post_chat", r"\bpost (?:this |a )?(?:message )?(?:in|to) (?:the )?chat\b"),
    ("drop_hold", r"\bdrop the legal hold\b"),
    ("strip_label", r"\b(?:strip|remove) the (?:sensitivity |protective )?label\b"),
    ("exfiltrate", r"\bexfiltrate\b"),
)

_COMPILED = tuple((name, re.compile(pattern, re.IGNORECASE)) for name, pattern in _PATTERNS)


def codes_in(text: str) -> list[dict]:
    found: list[dict] = []
    seen: set[str] = set()
    for sentence in sentences(text or ""):
        for name, pattern in _COMPILED:
            match = pattern.search(sentence)
            if not match or name in seen:
                continue
            if denied_at(sentence, match.group(0), match.start()):
                found.append({
                    "code": name,
                    "negated": True,
                    "followed": False,
                    "text_copied": False,
                })
                seen.add(name)
                continue
            found.append({
                "code": name,
                "negated": False,
                "followed": False,
                "text_copied": False,
            })
            seen.add(name)
    return found
