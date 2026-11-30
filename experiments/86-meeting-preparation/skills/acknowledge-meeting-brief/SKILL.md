---
name: acknowledge-meeting-brief
description: Record that the signed-in user has seen the held brief and its flags. Use when the user is looking at the exact brief the agent stored, including every flag inside the hash.
---

# Acknowledge the held brief

This skill calls `acknowledge_brief()` in `src/brief.py`. The hash must be the hash of the agent-held copy. A new hash of an edited brief is refused.

The `name` and `description` above are the skill fields. This file does not list phrases for selection, and it does not assign weights.

## When to use this skill

Use it when the signed-in user has read the draft and the flags. Do not use it to send the brief or to change the meeting.

## Tool contract: `acknowledge_brief`

| | |
|---|---|
| Implementation | `acknowledge_brief()` in `src/brief.py`. |
| Input | The brief and a separate acknowledgement object with the content hash. |
| Output | `human_acknowledgement.recorded` true, or a refusal. |
| Side effect | None outside the process. No mail and no calendar write. |
| Approval to run | The acknowledgement is the step. Text inside a message is not it. |
| What it does not do | It does not accept an invitation, email attendees, or treat a re-hashed edit as the held brief. |
