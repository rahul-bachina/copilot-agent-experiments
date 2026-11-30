# Microsoft Copilot harness packaging

The common brief calls this the GitHub Copilot harness. The Learn page opened on 30 November 2026 does not use that name. It calls the reasoning harness the Microsoft Copilot harness. This folder is the skills packaging for that harness. It is not the GitHub Copilot service.

## Skills

| Skill | When it is used |
| --- | --- |
| `explain-kpi-movement` | Someone asks why a named metric changed, and names two periods and the question date. |
| `confirm-metric-definition` | The directory metric owner confirms the held definition version and its hash. |
| `record-route-seen` | The draft has routed distress, safeguarding, or whistleblowing, and the owner records that they have seen it. |

Each `SKILL.md` has a single-line `description` that says when to use the skill. The files do not list trigger phrases and do not assign weights.

The skills call `src/explain.py`. They do not calculate a figure themselves. A model in the harness must not add a number that is not already in the JSON.

## Memory and files

This starter does not configure harness memory. The held copy of the explanation is process memory inside `explain.py`. It is not a file the caller can replace. A caller-supplied glossary is ignored.

## Sandbox

The Learn page says the Microsoft Copilot harness can create or edit Office files in a sandbox. This starter does not create those files. Experiment 53's outline function may be called for a fictional pack id. The deck is not published and not sent.
