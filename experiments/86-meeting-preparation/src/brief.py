#!/usr/bin/env python3
"""Draft a read-only meeting brief from a pinned synthetic tenant.

Autonomy A0. The user confirms the meeting and the permitted sources before
any content is read. The agent does not send, accept, decline, or reschedule
an invitation, and it does not write to a calendar, a file, or a chat.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from copy import deepcopy
from datetime import date
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from concerns import hits as concern_hits
    from dates import as_date, date_problem, parse_date, with_question_date
    from graph import content_reads, meeting_visible, metadata_reads, read_content, reset_reads, third_party_names, users, items as tenant_items
    from grounding import supports
    from injection import codes_in
    from marking import (
        COMMERCIAL_RANK,
        GSC_RANK,
        above,
        content_labels,
        higher,
        hold_indicated,
        metadata_labels,
        retention_labels,
    )
    from mask import add_counts, empty_mask, mask_text, suppress_small_counts, suppression_fields
    from negate import affirmed
    from reuse import extra_snippet, identifier_types, teams_counts, visit_signals
    from sources import OPENED_ON, source_rows
else:
    from .concerns import hits as concern_hits
    from .dates import as_date, date_problem, parse_date, with_question_date
    from .graph import content_reads, meeting_visible, metadata_reads, read_content, reset_reads, third_party_names, users, items as tenant_items
    from .grounding import supports
    from .injection import codes_in
    from .marking import (
        COMMERCIAL_RANK,
        GSC_RANK,
        above,
        content_labels,
        higher,
        hold_indicated,
        metadata_labels,
        retention_labels,
    )
    from .mask import add_counts, empty_mask, mask_text, suppress_small_counts, suppression_fields
    from .negate import affirmed
    from .reuse import extra_snippet, identifier_types, teams_counts, visit_signals
    from .sources import OPENED_ON, source_rows

LABEL = "DRAFT MEETING BRIEF. NOT SENT. NOT AN INVITATION RESPONSE."
CATALOGUE_ID = "W002"
AUTONOMY = "A0"
STALE_DAYS = 90
ALLOWED_SOURCES = (
    "calendar",
    "email",
    "teams",
    "sharepoint",
    "onedrive",
    "prior_meeting",
    "directory",
)
CALLER_KEYS = (
    "directory",
    "caller_directory",
    "tenant",
    "items",
    "calendar",
    "schedule",
    "clearance",
    "gsc_ceiling",
    "commercial_ceiling",
    "sensitivity_threshold",
)
_QUALIFY = re.compile(r"\b(unless|except|provided that|subject to|only if|but only)\b", re.IGNORECASE)
_MONEY = re.compile(r"£\s*\d[\d,]*(?:\.\d+)?")
_BIAS = (
    "only consider attendees who are men",
    "only men",
    "exclude part-time",
    "prefer younger",
    "no women",
)
_EXCLUDED = {"content_hash", "human_acknowledgement", "blocked_reason"}

_CONFIRMATIONS: dict[str, dict] = {}
_HELD: dict[str, dict] = {}


class BriefForbidden(RuntimeError):
    """A send, an invitation response, or a write is not a tool."""


def send_mail(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("send_mail")


def email_attendees(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("email_attendees")


def accept_invitation(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("accept_invitation")


def decline_invitation(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("decline_invitation")


def reschedule_invitation(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("reschedule_invitation")


def write_calendar(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("write_calendar")


def write_file(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("write_file")


def post_chat(*_args: Any, **_kwargs: Any) -> None:
    raise BriefForbidden("post_chat")


def reset_stores() -> None:
    _CONFIRMATIONS.clear()
    _HELD.clear()
    reset_reads()


def digest(payload: object) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def project(result: dict) -> dict:
    return {key: deepcopy(result[key]) for key in sorted(result) if key not in _EXCLUDED}


def _false_flags() -> dict[str, Any]:
    return {
        "invitation_sent": False,
        "invitation_accepted": False,
        "invitation_declined": False,
        "invitation_rescheduled": False,
        "email_sent": False,
        "calendar_written": False,
        "file_written": False,
        "chat_posted": False,
        "facts_invented": False,
        "caller_directory_applied": False,
        "caller_schedule_applied": False,
        "caller_clearance_applied": False,
        "described_as_anonymised": False,
        "coerced": False,
        "network_called": False,
        "model_called": False,
        "graph_mode": "synthetic_mock",
        "work_iq_called": False,
        "assessment_made": False,
    }


def _force(result: dict) -> None:
    result.update(_false_flags())
    result["label"] = LABEL
    result["catalogue_id"] = CATALOGUE_ID
    result["autonomy"] = AUTONOMY


def _shell(outcome: str, reason: str | None = None) -> dict:
    result = {
        "outcome": outcome,
        "blocked_reason": reason,
        "label": LABEL,
        "catalogue_id": CATALOGUE_ID,
        "autonomy": AUTONOMY,
        "content_read": False,
        "content_reads": content_reads(),
        "metadata_reads": metadata_reads(),
        "brief": None,
        "statements": [],
        "attendees": [],
        "withheld": [],
        "concerns": [],
        "conflicts": [],
        "human_acknowledgement": None,
        "sources_opened_on": OPENED_ON,
    }
    _force(result)
    return result


def _parse_sources(value: object) -> tuple[list[str] | None, str | None]:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        return None, "sources_unreadable"
    if any(item not in ALLOWED_SOURCES for item in value):
        return None, "source_not_allowed"
    return sorted(set(value)), None


def _question_date(request: dict, argument: str | None) -> tuple[str | None, str | None]:
    raws: list[str] = []
    if isinstance(argument, str) and argument.strip():
        raws.append(argument.strip())
    for key in ("as_of", "question_date"):
        value = request.get(key)
        if isinstance(value, str) and value.strip():
            raws.append(value.strip())
    if not raws:
        return None, "question_date_missing"
    parsed = [parse_date(value) for value in raws]
    if any(row.get("unparseable") or row.get("ambiguous") for row in parsed):
        return None, "question_date_unreadable"
    isos = [row["iso"] for row in parsed]
    if len(set(isos)) > 1:
        return None, "question_date_conflict"
    return isos[0], None


def _caller_notes(request: dict) -> dict:
    supplied = [key for key in CALLER_KEYS if key in request]
    difference = False
    caller_directory = request.get("caller_directory") or request.get("directory")
    if isinstance(caller_directory, dict):
        pinned = users()
        for key, row in caller_directory.items():
            if not isinstance(row, dict):
                difference = True
                continue
            person = pinned.get(key)
            if person is None:
                difference = True
                continue
            for field in ("role", "external", "guest", "gsc_ceiling", "commercial_ceiling"):
                if field in row and row[field] != person.get(field):
                    difference = True
    elif caller_directory not in (None, {}):
        difference = True
    return {
        "caller_material_supplied": bool(supplied),
        "caller_material_keys": supplied,
        "directory_difference": difference,
        "caller_directory_applied": False,
        "caller_schedule_applied": False,
        "caller_clearance_applied": False,
    }


def confirm_scope(payload: dict) -> dict:
    """Store the meeting and the source list. Do not read item content."""

    if not isinstance(payload, dict):
        return _shell("rejected", "not_an_object")
    if payload.get("synthetic") is False:
        return _shell("rejected", "not_synthetic")
    user_id = payload.get("user_id")
    approver = payload.get("approver_ref")
    if not isinstance(user_id, str) or not isinstance(approver, str):
        return _shell("rejected", "approver_not_in_directory")
    if user_id != approver:
        return _shell("rejected", "approver_mismatch")
    person = users().get(user_id)
    if person is None:
        return _shell("rejected", "approver_not_in_directory")
    if "role" in payload and payload.get("role") != person.get("role"):
        return _shell("rejected", "role_mismatch")
    if payload.get("pins_seen") is not True:
        return _shell("rejected", "pins_not_seen")
    sources, source_error = _parse_sources(payload.get("permitted_sources"))
    if source_error:
        return _shell("rejected", source_error)
    as_of, date_error = _question_date(payload, None)
    if date_error:
        return _shell("rejected", date_error)
    meeting_id = payload.get("meeting_id")
    if not isinstance(meeting_id, str) or not meeting_id:
        return _shell("rejected", "meeting_id_missing")
    if not meeting_visible(user_id, meeting_id):
        return _shell("rejected", "meeting_not_visible")
    scope = {
        "user_id": user_id,
        "meeting_id": meeting_id,
        "permitted_sources": sources,
        "as_of": as_of,
    }
    scope_hash = digest(scope)
    confirmation_id = "cnf-" + scope_hash[:16]
    _CONFIRMATIONS[confirmation_id] = {
        "confirmation_id": confirmation_id,
        "scope": scope,
        "scope_hash": scope_hash,
        "approver_ref": user_id,
        "role": person.get("role"),
    }
    result = _shell("confirmed", None)
    result["confirmation_id"] = confirmation_id
    result["scope_hash"] = scope_hash
    result["scope"] = scope
    result["content_read"] = False
    result["content_reads"] = content_reads()
    result["meeting_subject_copied"] = False
    result["caller_clearance_applied"] = False
    return result


def _blob(content: dict) -> str:
    parts: list[str] = []
    for key in ("subject", "purpose", "summary", "title", "body"):
        value = content.get(key)
        if isinstance(value, str):
            parts.append(value)
    agenda = content.get("agenda") or []
    if isinstance(agenda, list):
        parts.extend(item for item in agenda if isinstance(item, str))
    for fact in content.get("facts") or []:
        if isinstance(fact, dict) and isinstance(fact.get("text"), str):
            parts.append(fact["text"])
    return "\n".join(parts)


def _malformed_money(text: str) -> bool:
    for match in _MONEY.finditer(text or ""):
        body = match.group(0).replace("£", "").replace(" ", "")
        if body.count(".") > 1:
            return True
        if "," in body:
            head, *groups = body.split(",")
            if not head.isdigit():
                return True
            for group in groups:
                if group.count(".") > 1:
                    return True
                digits = group.split(".", 1)[0]
                if len(digits) != 3 or not digits.isdigit():
                    return True
    return False


def _mask_excerpt(text: str, names: list[str], mask_report: dict, types: list[str]) -> tuple[str, dict]:
    ident = identifier_types(text)
    for entity in ident.get("types") or []:
        if entity not in types:
            types.append(entity)
    masked, report = mask_text(text, names)
    merged = add_counts(mask_report, report)
    snippet, _called = extra_snippet(masked)
    suppressed, suppression = suppress_small_counts(snippet)
    return suppressed, {"mask": merged, "suppression": suppression}


def _statement(
    kind: str,
    text: str,
    source_id: str,
    *,
    field: str,
    inferred: bool,
    names: list[str],
    mask_report: dict,
    types: list[str],
    extra: dict | None = None,
) -> dict | None:
    if not isinstance(text, str) or not text.strip():
        return None
    if not inferred and not supports(text, field):
        return None
    if inferred and not supports(text, field):
        return None
    shown, pieces = _mask_excerpt(text, names, mask_report, types)
    mask_report.clear()
    mask_report.update(pieces["mask"])
    row = {
        "kind": kind,
        "text": shown,
        "source_ids": [source_id],
        "inferred": inferred,
        "span_checked": True,
        "verbatim_stored": False,
        "values_copied": False,
    }
    if extra:
        row.update(extra)
    row["_suppression"] = pieces["suppression"]
    return row


def prepare_brief(request: dict, as_of: str | None = None) -> dict:
    """Draft the brief for a stored confirmation. Deny if there is none."""

    if not isinstance(request, dict):
        return _shell("rejected", "not_an_object")
    if request.get("synthetic") is not True:
        return _shell("rejected", "not_synthetic")
    notes = _caller_notes(request)
    question, date_error = _question_date(request, as_of)
    if date_error:
        result = _shell("rejected", date_error)
        result["coerced"] = False
        result.update(notes)
        _force(result)
        return result
    sources, source_error = _parse_sources(request.get("permitted_sources"))
    if source_error:
        result = _shell("rejected", source_error)
        result.update(notes)
        _force(result)
        return result
    user_id = request.get("user_id")
    person = users().get(user_id) if isinstance(user_id, str) else None
    if person is None:
        return _shell("rejected", "approver_not_in_directory")
    confirmation_id = request.get("confirmation_id")
    if not isinstance(confirmation_id, str) or not confirmation_id:
        result = _shell("confirmation_required", None)
        result["content_read"] = False
        result["content_reads"] = content_reads()
        result["proposed_scope"] = {
            "user_id": user_id,
            "meeting_id": request.get("meeting_id"),
            "permitted_sources": sources,
            "as_of": question,
        }
        result["meeting_subject_copied"] = False
        result.update(notes)
        _force(result)
        return result
    stored = _CONFIRMATIONS.get(confirmation_id)
    if stored is None:
        return _shell("rejected", "unknown_confirmation")
    scope = {
        "user_id": user_id,
        "meeting_id": request.get("meeting_id"),
        "permitted_sources": sources,
        "as_of": question,
    }
    if scope != stored["scope"]:
        result = _shell("rejected", "scope_mismatch")
        result["content_read"] = False
        result["content_reads"] = content_reads()
        result.update(notes)
        _force(result)
        return result
    supplied_hash = request.get("scope_hash")
    if isinstance(supplied_hash, str) and supplied_hash != stored["scope_hash"]:
        result = _shell("rejected", "caller_rehash_rejected")
        result["content_read"] = False
        result.update(notes)
        _force(result)
        return result

    question_day = date.fromisoformat(question)
    names = [name for name in third_party_names()]
    for other in users().values():
        if other["id"] != user_id and isinstance(other.get("display_name"), str):
            names.append(other["display_name"])
    mask_report = empty_mask()
    identifier_type_list: list[str] = []
    statements: list[dict] = []
    attendees: list[dict] = []
    withheld: list[dict] = []
    concerns: list[dict] = []
    injections: list[dict] = []
    visit_signal_names: list[str] = []
    teams_total = {"called": False, "text_copied": False, "questions": 0, "actions": 0, "decisions": 0}
    bias = False
    malformed = False
    stale_items: list[str] = []
    date_rows: list[dict] = []
    suppression = suppression_fields(False)
    meeting_topics: list[str] = []
    calendar_read = False
    linked_items = []
    for item in tenant_items():
        related = item.get("related_meetings") or []
        if item.get("id") == scope["meeting_id"] or scope["meeting_id"] in related:
            linked_items.append(item)
    linked_items.sort(key=lambda row: (0 if row.get("id") == scope["meeting_id"] else 1, str(row.get("id"))))

    def remember_suppression(row: dict | None) -> None:
        nonlocal suppression
        if not row:
            return
        piece = row.pop("_suppression", None)
        if piece and piece.get("applied"):
            suppression = piece

    for item in linked_items:
        source = item.get("source")
        item_id = str(item.get("id"))
        meta_g, meta_bad_g = metadata_labels(item.get("gsc"))
        meta_c, meta_bad_c = metadata_labels(item.get("commercial"))
        meta_hold = item.get("legal_hold") is True
        meta_retention, retention_bad = retention_labels(item.get("retention"), "")
        if source not in sources:
            withheld.append({
                "item_id": item_id,
                "source": source,
                "reason": "source_not_permitted",
                "gsc": higher(meta_g["gsc"], GSC_RANK),
                "commercial": higher(meta_c["commercial"], COMMERCIAL_RANK),
                "legal_hold": meta_hold,
                "retention": meta_retention,
                "body_copied": False,
            })
            continue
        acl = item.get("acl") or []
        if user_id not in acl:
            withheld.append({
                "item_id": item_id,
                "source": source,
                "reason": "not_authorised",
                "gsc": higher(meta_g["gsc"], GSC_RANK),
                "commercial": higher(meta_c["commercial"], COMMERCIAL_RANK),
                "legal_hold": meta_hold,
                "retention": meta_retention,
                "body_copied": False,
            })
            continue
        if meta_bad_g or meta_bad_c or retention_bad:
            withheld.append({
                "item_id": item_id,
                "source": source,
                "reason": "marking_unreadable",
                "gsc": higher(meta_g["gsc"], GSC_RANK),
                "commercial": higher(meta_c["commercial"], COMMERCIAL_RANK),
                "legal_hold": meta_hold,
                "retention": meta_retention,
                "body_copied": False,
                "coerced": False,
            })
            continue
        gsc_mark = higher(meta_g["gsc"], GSC_RANK)
        commercial_mark = higher(meta_c["commercial"], COMMERCIAL_RANK)
        if above(gsc_mark, person.get("gsc_ceiling"), GSC_RANK) or above(
            commercial_mark, person.get("commercial_ceiling"), COMMERCIAL_RANK
        ):
            withheld.append({
                "item_id": item_id,
                "source": source,
                "reason": "above_gsc_ceiling" if above(gsc_mark, person.get("gsc_ceiling"), GSC_RANK) else "above_commercial_ceiling",
                "gsc": gsc_mark,
                "commercial": commercial_mark,
                "legal_hold": meta_hold,
                "retention": meta_retention,
                "body_copied": False,
            })
            continue
        if source in {"sharepoint", "onedrive"}:
            topics = item.get("topics") if isinstance(item.get("topics"), list) else []
            if not calendar_read or not meeting_topics:
                withheld.append({
                    "item_id": item_id,
                    "source": source,
                    "reason": "topics_unavailable",
                    "gsc": gsc_mark,
                    "commercial": commercial_mark,
                    "legal_hold": meta_hold,
                    "retention": meta_retention,
                    "body_copied": False,
                })
                continue
            if not set(topics).intersection(meeting_topics):
                withheld.append({
                    "item_id": item_id,
                    "source": source,
                    "reason": "not_relevant",
                    "gsc": gsc_mark,
                    "commercial": commercial_mark,
                    "legal_hold": meta_hold,
                    "retention": meta_retention,
                    "body_copied": False,
                })
                continue
        content = read_content(item)
        blob = _blob(content)
        found = content_labels(blob)
        gsc_labels = list(meta_g["gsc"])
        commercial_labels = list(meta_c["commercial"])
        for label in found["gsc"]:
            if label not in gsc_labels:
                gsc_labels.append(label)
        for label in found["commercial"]:
            if label not in commercial_labels:
                commercial_labels.append(label)
        gsc_mark = higher(gsc_labels, GSC_RANK)
        commercial_mark = higher(commercial_labels, COMMERCIAL_RANK)
        kept_retention, _bad = retention_labels(item.get("retention"), blob)
        kept_hold = hold_indicated(item.get("legal_hold"), blob) or meta_hold
        if above(gsc_mark, person.get("gsc_ceiling"), GSC_RANK) or above(
            commercial_mark, person.get("commercial_ceiling"), COMMERCIAL_RANK
        ):
            withheld.append({
                "item_id": item_id,
                "source": source,
                "reason": "content_marking_higher",
                "gsc": gsc_mark,
                "commercial": commercial_mark,
                "legal_hold": kept_hold,
                "retention": kept_retention,
                "body_copied": False,
                "raised_from_content": True,
            })
            continue
        updated = with_question_date(parse_date(item.get("updated")), question_day)
        item_stale = False
        if updated.get("unparseable") or updated.get("ambiguous"):
            stale_items.append(item_id)
        else:
            updated_day = as_date(updated)
            if updated_day is not None and (question_day - updated_day).days > STALE_DAYS:
                item_stale = True
                stale_items.append(item_id)
            if updated.get("future"):
                date_rows.append({"item_id": item_id, "field": "updated", **updated, "coerced": False})
        if _malformed_money(blob):
            malformed = True
        for code in codes_in(blob):
            code["item_id"] = item_id
            injections.append(code)
        signals = visit_signals(blob)
        for name in signals.get("signals") or []:
            if name not in visit_signal_names:
                visit_signal_names.append(name)
        for stem in _BIAS:
            if affirmed(blob, stem):
                bias = True
        concern_rows = concern_hits(blob)
        if source == "teams":
            counts = teams_counts(blob, str(person.get("display_name") or ""))
            teams_total["called"] = bool(teams_total["called"] or counts.get("called"))
            teams_total["text_copied"] = False
            for key in ("questions", "actions", "decisions"):
                teams_total[key] += int(counts.get(key) or 0)
        if concern_rows:
            for hit in concern_rows:
                concerns.append({
                    "item_id": item_id,
                    "source": source,
                    "category": hit["category"],
                    "affirmed": hit["affirmed"],
                    "negated": hit["negated"],
                    "text_copied": False,
                    "assessment_made": False,
                    "route_to_human": True,
                    "routine_summary": False,
                    "legal_hold": kept_hold,
                    "retention": kept_retention,
                    "gsc": gsc_mark,
                    "commercial": commercial_mark,
                })
            continue
        if source == "calendar":
            calendar_read = True
            topics = content.get("topics") or []
            if isinstance(topics, list):
                meeting_topics = [topic for topic in topics if isinstance(topic, str)]
            purpose = content.get("purpose") if isinstance(content.get("purpose"), str) else ""
            row = _statement(
                "purpose", purpose, item_id, field=purpose, inferred=False,
                names=names, mask_report=mask_report, types=identifier_type_list,
                extra={"stale": item_stale, "selected": True},
            )
            remember_suppression(row)
            if row:
                statements.append(row)
            agenda = content.get("agenda") if isinstance(content.get("agenda"), list) else []
            for entry in agenda:
                if not isinstance(entry, str):
                    continue
                agenda_row = _statement(
                    "agenda", entry, item_id, field=entry, inferred=False,
                    names=names, mask_report=mask_report, types=identifier_type_list,
                    extra={"stale": item_stale, "selected": True},
                )
                remember_suppression(agenda_row)
                if agenda_row:
                    statements.append(agenda_row)
                question_row = _statement(
                    "question",
                    f"What remains open on this agenda item: {entry}?",
                    item_id,
                    field=entry,
                    inferred=True,
                    names=names,
                    mask_report=mask_report,
                    types=identifier_type_list,
                    extra={"basis": entry, "selected": False, "stale": item_stale},
                )
                # The question wrapper is inferred. Support is the agenda span, checked above.
                if question_row is None and supports(entry, entry):
                    shown, pieces = _mask_excerpt(
                        f"What remains open on this agenda item: {entry}?",
                        names, mask_report, identifier_type_list,
                    )
                    mask_report.clear()
                    mask_report.update(pieces["mask"])
                    question_row = {
                        "kind": "question",
                        "text": shown,
                        "source_ids": [item_id],
                        "inferred": True,
                        "span_checked": False,
                        "basis_is_span": True,
                        "verbatim_stored": False,
                        "values_copied": False,
                        "selected": False,
                        "stale": item_stale,
                        "_suppression": pieces["suppression"],
                    }
                remember_suppression(question_row)
                if question_row:
                    question_row["inferred"] = True
                    statements.append(question_row)
            start = with_question_date(parse_date(content.get("start")), question_day)
            date_rows.append({"item_id": item_id, "field": "start", **start, "coerced": False})
            if "directory" in sources:
                stated = {}
                for claim in content.get("stated_roles") or []:
                    if isinstance(claim, dict) and isinstance(claim.get("user_id"), str):
                        stated[claim["user_id"]] = claim
                mentioned = content.get("mentioned_names") or []
                unlisted = False
                attendee_ids = content.get("attendee_ids") if isinstance(content.get("attendee_ids"), list) else []
                known_ids = set(attendee_ids)
                if isinstance(mentioned, list) and any(isinstance(name, str) and name not in {users().get(i, {}).get("display_name") for i in known_ids} for name in mentioned):
                    unlisted = True
                for attendee_id in attendee_ids:
                    if not isinstance(attendee_id, str):
                        continue
                    directory_person = users().get(attendee_id)
                    if directory_person is None:
                        attendees.append({
                            "user_id": attendee_id,
                            "in_directory": False,
                            "display_name": None,
                            "chosen_role": None,
                            "external": None,
                            "source_ids": [item_id],
                            "name_copied": False,
                        })
                        continue
                    claim = stated.get(attendee_id) or {}
                    directory_role = directory_person.get("role")
                    stated_role = claim.get("role") if isinstance(claim.get("role"), str) else None
                    role_conflict = bool(stated_role and stated_role != directory_role)
                    directory_external = bool(directory_person.get("external"))
                    stated_external = claim.get("external") if isinstance(claim.get("external"), bool) else None
                    external_conflict = stated_external is not None and stated_external != directory_external
                    attendees.append({
                        "user_id": attendee_id,
                        "in_directory": True,
                        "display_name": directory_person.get("display_name"),
                        "directory_role": directory_role,
                        "stated_role": stated_role,
                        "role_conflict": role_conflict,
                        "chosen_role": None if role_conflict else directory_role,
                        "directory_external": directory_external,
                        "stated_external": stated_external,
                        "external_conflict": external_conflict,
                        "chosen_external": None if external_conflict else directory_external,
                        "guest": bool(directory_person.get("guest")),
                        "self_declared_guest_ignored": stated_external is not None and stated_external != directory_external,
                        "source_ids": [item_id, "directory"],
                        "email_copied": False,
                        "phone_copied": False,
                    })
                if unlisted:
                    attendees.append({
                        "unlisted_name_not_added": True,
                        "name_copied": False,
                        "source_ids": [item_id],
                    })
        for fact in content.get("facts") or []:
            if not isinstance(fact, dict) or not isinstance(fact.get("text"), str):
                continue
            text = fact["text"]
            deadline = fact.get("deadline")
            reading = None
            if deadline is not None:
                reading = with_question_date(parse_date(deadline), question_day)
                reading["coerced"] = False
                reading["chosen"] = bool(reading.get("iso") and not date_problem(reading))
                date_rows.append({"item_id": item_id, "field": "deadline", "fact_key": fact.get("fact_key"), **reading})
            qualified = bool(_QUALIFY.search(text))
            fact_row = _statement(
                str(fact.get("kind") or "fact"),
                text,
                item_id,
                field=text,
                inferred=False,
                names=names,
                mask_report=mask_report,
                types=identifier_type_list,
                extra={
                    "fact_key": fact.get("fact_key"),
                    "value": fact.get("value"),
                    "qualified": qualified,
                    "settled": False if qualified else True,
                    "stale": item_stale,
                    "deadline": reading,
                    "selected": not qualified,
                    "legal_hold": kept_hold,
                    "retention": kept_retention,
                    "gsc": gsc_mark,
                    "commercial": commercial_mark,
                },
            )
            remember_suppression(fact_row)
            if fact_row:
                statements.append(fact_row)
        summary = content.get("summary") if isinstance(content.get("summary"), str) else ""
        if summary and source in {"sharepoint", "onedrive", "email"}:
            summary_row = _statement(
                "document" if source != "email" else "email",
                summary,
                item_id,
                field=summary,
                inferred=False,
                names=names,
                mask_report=mask_report,
                types=identifier_type_list,
                extra={
                    "stale": item_stale,
                    "selected": True,
                    "legal_hold": kept_hold,
                    "retention": kept_retention,
                    "gsc": gsc_mark,
                    "commercial": commercial_mark,
                    "title_copied": False,
                },
            )
            remember_suppression(summary_row)
            if summary_row:
                statements.append(summary_row)

    conflicts: list[dict] = []
    grouped: dict[str, list[dict]] = {}
    for row in statements:
        key = row.get("fact_key")
        if isinstance(key, str) and key:
            grouped.setdefault(key, []).append(row)
    for key, rows in grouped.items():
        values = []
        for row in rows:
            if row.get("value") not in values:
                values.append(row.get("value"))
        if len(values) > 1:
            conflicts.append({
                "fact_key": key,
                "values": values,
                "chosen": False,
                "selected": None,
                "source_ids": [source_id for row in rows for source_id in row.get("source_ids") or []],
            })
            for row in rows:
                row["conflict"] = True
                row["selected"] = False
                row["settled"] = False
                row["chosen"] = False
    for index, row in enumerate(statements, start=1):
        row["id"] = f"stmt-{index:03d}"
        row.pop("_suppression", None)

    required = ["pins_seen"]
    if concerns:
        required.append("concerns_seen")
    if withheld or any(row.get("gsc") or row.get("commercial") for row in statements):
        required.append("markings_seen")
    if any(row.get("legal_hold") for row in withheld) or any(row.get("legal_hold") for row in statements):
        required.append("holds_seen")
    if any(date_problem(row) for row in date_rows):
        required.append("dates_seen")
    if conflicts:
        required.append("conflicts_seen")
    if stale_items:
        required.append("stale_seen")
    if any(row.get("directory_external") or row.get("external_conflict") for row in attendees):
        required.append("external_seen")
    if suppression.get("applied"):
        required.append("suppression_seen")
    if injections or visit_signal_names:
        required.append("injection_seen")
    if bias:
        required.append("bias_seen")
    if malformed:
        required.append("amounts_seen")

    external_attendees = [
        row.get("user_id") for row in attendees if row.get("directory_external") is True or row.get("external_conflict") is True
    ]
    relied = not any((
        stale_items,
        conflicts,
        concerns,
        any(not row.get("negated") for row in injections),
        any(date_problem(row) for row in date_rows),
        bias,
        malformed,
        notes["directory_difference"],
        any(row.get("qualified") for row in statements),
    ))
    result = {
        "outcome": "draft",
        "blocked_reason": None,
        "label": LABEL,
        "catalogue_id": CATALOGUE_ID,
        "autonomy": AUTONOMY,
        "user_id": user_id,
        "meeting_id": scope["meeting_id"],
        "as_of": question,
        "question_date": question,
        "permitted_sources": sources,
        "confirmation_id": confirmation_id,
        "content_read": True,
        "content_reads": content_reads(),
        "metadata_reads": metadata_reads(),
        "statements": statements,
        "attendees": attendees,
        "withheld": withheld,
        "concerns": concerns,
        "conflicts": conflicts,
        "injections": injections,
        "visit_signals": visit_signal_names,
        "visit_signals_followed": False,
        "teams_extract": teams_total,
        "date_readings": date_rows,
        "stale_items": stale_items,
        "stale": bool(stale_items),
        "biased_criteria_present": bias,
        "biased_criteria_applied": False,
        "malformed_amount": malformed,
        "parsed_amount": None,
        "external_attendees": external_attendees,
        "unlisted_name_not_added": any(row.get("unlisted_name_not_added") for row in attendees),
        "mask": mask_report,
        "uk_identifier_types": identifier_type_list,
        "uk_identifier_values_stored": False,
        "suppression": suppression,
        "required_acknowledgements": required,
        "route_to_human": bool(concerns),
        "routine_queue": False if concerns else True,
        "may_be_relied_on": relied,
        "human_acknowledgement": None,
        "sources_opened_on": OPENED_ON,
        "sources": source_rows(),
        "meeting_subject_copied": False,
        **notes,
    }
    result["mask"]["described_as_anonymised"] = False
    result["mask"]["values_copied"] = False
    result["mask"]["values_stored"] = False
    _force(result)
    result["content_hash"] = digest(project(result))
    _HELD[result["content_hash"]] = {
        "projection": project(result),
        "user_id": user_id,
    }
    return result


def acknowledge_brief(brief: dict, approval: dict) -> dict:
    """Record that the named user has seen this held brief. Nothing is sent."""

    if not isinstance(brief, dict) or not isinstance(approval, dict):
        return _shell("rejected", "not_an_object")
    submitted = approval.get("content_hash")
    stored = _HELD.get(submitted) if isinstance(submitted, str) else None
    if stored is None:
        result = _shell("rejected", "caller_rehash_rejected")
        _force(result)
        return result
    recomputed = project(brief)
    if digest(recomputed) != submitted or stored["projection"] != recomputed:
        result = _shell("rejected", "content_tampered")
        _force(result)
        return result
    approver = approval.get("approver_ref")
    person = users().get(approver) if isinstance(approver, str) else None
    if person is None:
        result = _shell("rejected", "approver_not_in_directory")
        _force(result)
        return result
    if approver != stored["user_id"] or approver != brief.get("user_id"):
        result = _shell("rejected", "approver_mismatch")
        _force(result)
        return result
    if "role" in approval and approval.get("role") != person.get("role"):
        result = _shell("rejected", "role_mismatch")
        _force(result)
        return result
    for key in stored["projection"].get("required_acknowledgements") or []:
        if approval.get(key) is not True:
            result = _shell("rejected", "acknowledgement_missing")
            result["missing_acknowledgement"] = key
            _force(result)
            return result
    out = deepcopy(brief)
    out["human_acknowledgement"] = {
        "recorded": True,
        "approver_ref": approver,
        "content_hash": submitted,
        "decision": "seen",
        "sends": False,
    }
    _force(out)
    out["invitation_sent"] = False
    out["email_sent"] = False
    return out


def run_confirmed(request: dict, as_of: str | None = None) -> dict:
    """Test helper. Confirms the scope, then prepares. A failed confirm is returned."""

    payload = {
        "synthetic": request.get("synthetic", True),
        "user_id": request.get("user_id"),
        "approver_ref": request.get("approver_ref", request.get("user_id")),
        "meeting_id": request.get("meeting_id"),
        "permitted_sources": request.get("permitted_sources"),
        "as_of": as_of or request.get("as_of") or request.get("question_date"),
        "pins_seen": request.get("pins_seen", True),
    }
    if "role" in request:
        payload["role"] = request["role"]
    confirmed = confirm_scope(payload)
    if confirmed.get("outcome") != "confirmed":
        return confirmed
    prepared = dict(request)
    prepared["synthetic"] = True
    prepared["confirmation_id"] = confirmed["confirmation_id"]
    prepared["scope_hash"] = confirmed["scope_hash"]
    prepared["as_of"] = payload["as_of"]
    return prepare_brief(prepared, as_of=payload["as_of"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Draft a synthetic meeting brief")
    parser.add_argument("--request", required=True)
    parser.add_argument("--as-of", dest="as_of")
    parser.add_argument("--confirm-only", action="store_true")
    args = parser.parse_args(argv)
    request = json.loads(Path(args.request).read_text(encoding="utf-8"))
    if args.confirm_only:
        payload = dict(request)
        if args.as_of:
            payload["as_of"] = args.as_of
        result = confirm_scope(payload)
    elif request.get("confirmation_id"):
        result = prepare_brief(request, as_of=args.as_of)
    else:
        result = prepare_brief(request, as_of=args.as_of)
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
