# Microsoft Copilot harness

The skills in `skills/` are the second Copilot Studio harness. The harness overview, opened on 30 November 2026, calls this the Microsoft Copilot harness: skills and memory, for reasoning-heavy agents, billed in Copilot Credits. The page says that harness can retry and find alternative paths. This starter does not enable a retry. A retry that sent mail or wrote a calendar would leave A0.

The page does not use the words GitHub Copilot harness. The common-brief sentence that this harness is not the GitHub Copilot service was not on that page. That sentence is unverified.

## Skills

| Skill | When |
|---|---|
| `confirm-meeting-scope` | The user has named a meeting and must agree the sources before anything is read. |
| `prepare-meeting-brief` | A stored confirmation matches the meeting, the user, and the source list. |
| `acknowledge-meeting-brief` | The user is looking at the exact brief the agent stored. |

Each skill calls one function in `src/brief.py`. The skill does not reimplement the access checks. The `description` in each `SKILL.md` is one line and says when to use the skill. The files do not list phrases for selection and do not assign weights.

The runnable sample is still `python src/brief.py`. It works offline on `fixtures/tenant.json`.
