---
name: confirm-meeting-scope
description: Confirm which meeting and which sources a read-only brief may use. Use when the signed-in user has named a meeting and must agree the source list before anything is read.
---

# Confirm the meeting scope

This skill calls `confirm_scope()` in `src/brief.py`. It stores the meeting id, the user, the source list, and the question date. It does not read mail, chat, files, or the meeting body.

The `name` and `description` above are the skill fields. This file does not list phrases for selection, and it does not assign weights.

## When to use this skill

Use it when the user is about to prepare a brief and has not yet confirmed the meeting and the sources. Do not use it to accept, decline, or reschedule an invitation.

## Tool contract: `confirm_scope`

| | |
|---|---|
| Implementation | `confirm_scope()` in `src/brief.py`. |
| Input | The user id, the meeting id, the source list, the question date, and `pins_seen` true. |
| Output | A confirmation id and a scope hash, or a refusal. No meeting subject. |
| Side effect | An in-memory confirmation. No Graph write. |
| Approval to run | This is the confirmation. A sentence inside an email is not this step. |
| What it does not do | It does not read item content, send mail, or change a calendar. |
