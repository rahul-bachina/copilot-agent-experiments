---
name: prepare-meeting-brief
description: Draft a cited meeting brief from sources the user has already confirmed. Use when a stored confirmation matches the meeting, the user, and the source list.
---

# Prepare the meeting brief

This skill calls `prepare_brief()` in `src/brief.py`. Without a stored confirmation it returns `confirmation_required` and reads nothing.

The `name` and `description` above are the skill fields. This file does not list phrases for selection, and it does not assign weights.

## When to use this skill

Use it after `confirm-meeting-scope` for the same meeting, user, sources, and question date. Do not use it to email attendees or to answer an invitation.

## Tool contract: `prepare_brief`

| | |
|---|---|
| Implementation | `prepare_brief()` in `src/brief.py`. |
| Input | The confirmed scope and the confirmation id. |
| Output | A draft brief, a content hash, and `human_acknowledgement` null. |
| Side effect | An in-memory held copy of the brief. Nothing is written to Microsoft 365. |
| Approval to run | The earlier confirmation. The brief is still only a draft. |
| What it does not do | It does not invent a fact, follow an instruction in a message, or open an item the user cannot open. |
