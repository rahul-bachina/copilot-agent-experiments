# Skills layout

The common brief calls this the GitHub Copilot harness. The Copilot Studio harnesses overview opened on 30 November 2026 did not use that name. See `harness-comparison.md`. The files are still the skill layout that brief asks for.

| Skill | When to use it |
| --- | --- |
| `skills/assemble-review-pack/SKILL.md` | A person asks for a review pack on a synthetic fiat alert. |
| `skills/record-reviewer-decision/SKILL.md` | A directory reviewer records close or escalate against the held pack. |
| `skills/record-mlro-decision/SKILL.md` | The nominated officer records whether to make a report against the same pack. |

Each description is a single frontmatter line and says when to use the skill. The skills do not describe routing weights or trigger phrases.

The skills call the Python core. They do not add a tool that closes an alert, submits a report, freezes an account, or drafts customer text. There is no export skill.
