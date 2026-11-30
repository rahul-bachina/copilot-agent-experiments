"""Read the pinned synthetic tenant. There is no network and no live Graph call.

A path, a directory, or a tenant in the request is not opened. Content fields
are counted only when read_content is called.
"""

from __future__ import annotations

import json
from pathlib import Path

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "tenant.json"
_TENANT: dict | None = None
_CONTENT_READS = 0
_METADATA_READS = 0


class GraphError(RuntimeError):
    """The synthetic tenant cannot be read."""


def reset_reads() -> None:
    global _CONTENT_READS, _METADATA_READS
    _CONTENT_READS = 0
    _METADATA_READS = 0


def content_reads() -> int:
    return _CONTENT_READS


def metadata_reads() -> int:
    return _METADATA_READS


def tenant() -> dict:
    global _TENANT
    if _TENANT is None:
        if not _FIXTURE.is_file():
            raise GraphError("pinned tenant missing")
        loaded = json.loads(_FIXTURE.read_text(encoding="utf-8"))
        if loaded.get("synthetic") is not True:
            raise GraphError("pinned tenant is not marked synthetic")
        _TENANT = loaded
    return _TENANT


def users() -> dict[str, dict]:
    reset = tenant()
    found = {}
    for person in reset["users"]:
        found[person["id"]] = person
    return found


def third_party_names() -> list[str]:
    names = tenant().get("third_party_names") or []
    return [name for name in names if isinstance(name, str)]


def items() -> list[dict]:
    global _METADATA_READS
    _METADATA_READS += 1
    return list(tenant()["items"])


def meeting_visible(user_id: str, meeting_id: str) -> bool:
    """ACL check only. The subject and the body are not returned."""

    global _METADATA_READS
    _METADATA_READS += 1
    for item in tenant()["items"]:
        if item.get("id") == meeting_id and item.get("source") == "calendar":
            acl = item.get("acl") or []
            return user_id in acl
    return False


def read_content(item: dict) -> dict:
    """Copy the content fields and count one content read."""

    global _CONTENT_READS
    _CONTENT_READS += 1
    keys = (
        "subject", "purpose", "summary", "title", "body", "agenda",
        "attendee_ids", "start", "end", "facts", "stated_roles", "mentioned_names",
        "topics",
    )
    return {key: item.get(key) for key in keys}
