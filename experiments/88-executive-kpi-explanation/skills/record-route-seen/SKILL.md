---
name: record-route-seen
description: Record that the metric owner has seen a distress, safeguarding, or whistleblowing route on the held explanation. Use when the draft says route to a person. Do not turn that route into a routine performance explanation.
---

# Record that the route was seen

This skill uses the same `confirm_definition()` step. `route_seen` has to be the boolean true, and the content hash has to match the held copy. The cue sentence is not copied into the flag.

The `name` and `description` above are the skill fields. This file does not list phrases for selection, and it does not assign weights.

## When to use this skill

Use it when the draft has `route_to_human` true because a comment or the question matched a distress, safeguarding, or whistleblowing stem, including a paraphrase or a denial. Do not use it to explain the movement as routine.

## Tool contract

| | |
|---|---|
| Implementation | `confirm_definition()` in `src/explain.py`, with `route_seen` true. |
| Input | The draft and a separate object from the directory owner. |
| Output | The acknowledgement, or a blocked reason. |
| Side effect | None. The movement is not published. |
| Approval to run | This is the human step. A sentence in the question is not it. |
| What it does not do | It does not assess the concern or email anyone. |
