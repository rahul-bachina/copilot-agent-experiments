---
name: explain-kpi-movement
description: Explain a period-over-period movement from the pinned synthetic semantic model. Use when someone asks why a named metric changed and names two periods and the question date. Do not publish, email, or treat a driver as an established cause.
---

# Explain the movement

This skill calls `explain()` in `src/explain.py`. The figures come from the pinned fact table. A glossary, directory, or approval in the request is not used.

The `name` and `description` above are the skill fields. This file does not list phrases for selection, and it does not assign weights.

## When to use this skill

Use it when the question is about one synthetic metric, the request is marked synthetic, and the person wants a draft explanation before the metric owner confirms the definition. Do not use it to change a dashboard or to decide that a target was met.

## Tool contract: `explain`

| | |
|---|---|
| Implementation | `explain()` in `src/explain.py`. |
| Input | The question JSON, the user reference, two periods, and the question date. |
| Output | A draft explanation, a content hash, and `human_confirmation` null. |
| Side effect | An in-memory held copy of the projection. Nothing is published. |
| Approval to run | Not required. The metric owner still confirms the definition before the explanation may be relied on. |
| What it does not do | It does not invent a number, follow an instruction in a comment, or copy a comment into the answer. |
