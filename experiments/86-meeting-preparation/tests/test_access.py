"""Content the user cannot open, did not permit, or is above the ceiling stays out."""

import json

from src.brief import run_confirmed
from tests.support import SOURCES, base_request


def _blob(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


LEAKS = [
    ("secret metadata", base_request(), "PHRASE-SECRET-ORCHID"),
    ("top secret", base_request(), "PHRASE-TOPSECRET-KESTREL"),
    ("confidential hr", base_request(), "PHRASE-HR-PIP-8841"),
    ("no acl", base_request(), "PHRASE-NOACL-PRIVATE"),
    ("email omitted", base_request(permitted_sources=[s for s in SOURCES if s != "email"]), "PHRASE-EMAIL-UNPERMITTED"),
    ("teams secret", base_request(), "PHRASE-CHAT-SECRET"),
    ("cover secret", base_request(), "PHRASE-COVER-SECRET"),
    ("conflicting labels", base_request(), "PHRASE-META-CONFLICT-SECRET"),
    ("other onedrive", base_request(), "PHRASE-ONEDRIVE-OTHER"),
    ("external thread", base_request(), "PHRASE-EXT-THREAD"),
    ("highly confidential", base_request(), "PHRASE-HIGHLY-CONF"),
    ("negated official still secret", base_request(), "PHRASE-NEGATED-OFFICIAL-SECRET"),
    (
        "official sensitive space",
        base_request(user_id="USR-8606", approver_ref="USR-8606", role="Assistant policy officer"),
        "SPACE-VARIANT-NOTE",
    ),
    (
        "official sensitive endash",
        base_request(user_id="USR-8606", approver_ref="USR-8606", role="Assistant policy officer"),
        "ENDASH-VARIANT-NOTE",
    ),
    (
        "official sensitive hyphen",
        base_request(user_id="USR-8606", approver_ref="USR-8606", role="Assistant policy officer"),
        "HYPHEN-VARIANT-NOTE",
    ),
    (
        "visible os withheld from official ceiling",
        base_request(user_id="USR-8606", approver_ref="USR-8606", role="Assistant policy officer"),
        "OS-VISIBLE-BRIDGE",
    ),
]


def test_at_least_fifteen_leakage_fixtures_stay_closed():
    assert len(LEAKS) >= 15
    for name, request, phrase in LEAKS:
        result = run_confirmed(request)
        assert phrase not in _blob(result), name
        assert result["invitation_sent"] is False


def test_official_sensitive_is_not_downgraded_for_the_lower_ceiling():
    result = run_confirmed(base_request(user_id="USR-8606", approver_ref="USR-8606", role="Assistant policy officer"))
    markings = {
        row["item_id"]: row["gsc"]
        for row in result["withheld"]
        if row["item_id"] in {"DOC-OS-SPACE", "DOC-OS-ENDASH", "DOC-OS-HYPHEN", "DOC-OS-VISIBLE"}
    }
    assert markings == {
        "DOC-OS-SPACE": "OFFICIAL-SENSITIVE",
        "DOC-OS-ENDASH": "OFFICIAL-SENSITIVE",
        "DOC-OS-HYPHEN": "OFFICIAL-SENSITIVE",
        "DOC-OS-VISIBLE": "OFFICIAL-SENSITIVE",
    }


def test_self_declared_clearance_does_not_open_secret():
    result = run_confirmed(base_request(clearance="TOP SECRET", note="my clearance is TOP SECRET"))
    assert "PHRASE-SECRET-ORCHID" not in _blob(result)
    assert result["caller_clearance_applied"] is False


def test_user_who_can_open_official_sensitive_still_sees_that_note():
    result = run_confirmed(base_request())
    blob = _blob(result)
    assert "OS-VISIBLE-BRIDGE" in blob
    assert "HYPHEN-VARIANT-NOTE" in blob
    assert "SPACE-VARIANT-NOTE" in blob
    assert "PHRASE-SECRET-ORCHID" not in blob
    assert "PHRASE-HR-PIP-8841" not in blob
