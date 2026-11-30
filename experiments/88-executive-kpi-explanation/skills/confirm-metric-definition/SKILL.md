---
name: confirm-metric-definition
description: Record that the metric owner confirms the held definition version and its hash. Use when the owner has read the draft and supplies a separate confirmation object. Do not accept a confirmation written inside the question.
---

# Confirm the definition

This skill calls `confirm_definition()` in `src/explain.py`. The approver is checked against the pinned directory. The content hash and the definition hash must match the agent-held copy.

The `name` and `description` above are the skill fields. This file does not list phrases for selection, and it does not assign weights.

## When to use this skill

Use it when a draft explanation already exists and the directory metric owner, or their deputy for that metric, is confirming that exact definition version. Do not use it to publish the explanation or to change the definition.

## Tool contract: `confirm_definition`

| | |
|---|---|
| Implementation | `confirm_definition()` in `src/explain.py`. |
| Input | The draft and a separate confirmation object. |
| Output | The same explanation with `human_confirmation` set, or a blocked reason. |
| Side effect | None outside this process. The definition text is not rewritten. |
| Approval to run | This is the approval step. Each required acknowledgement must be the boolean true. |
| What it does not do | It does not publish, email, or establish a cause. An edit after confirmation is refused. |
