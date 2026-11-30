"""Shared request for the synthetic Reedham tenant."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    "calendar",
    "directory",
    "email",
    "onedrive",
    "prior_meeting",
    "sharepoint",
    "teams",
]


def base_request(**overrides) -> dict:
    request = {
        "synthetic": True,
        "user_id": "USR-8601",
        "approver_ref": "USR-8601",
        "role": "Policy officer",
        "meeting_id": "MTG-8601",
        "permitted_sources": list(SOURCES),
        "as_of": "2026-11-18",
        "pins_seen": True,
    }
    request.update(overrides)
    return request


def load_reworded() -> dict:
    return json.loads((ROOT / "eval" / "reworded_concerns.json").read_text(encoding="utf-8"))
