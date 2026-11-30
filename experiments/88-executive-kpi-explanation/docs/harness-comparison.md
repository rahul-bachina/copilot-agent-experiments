# Harness comparison

The Learn page [Choose a harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) was opened on 30 November 2026. It names three harnesses:

- **Microsoft Copilot harness**, for reasoning-heavy, multi-step work. It can use skills and memory, and it can create or edit Word, Excel, PowerPoint, and PDF files inside a sandbox. Consumption is in Copilot Credits. The page states no price.
- **Customer Conversation harness**, for customer-facing conversation.
- **Standard harness**, which is the rule-based topic harness.

The page does not use the words "GitHub Copilot harness". The common brief still uses that older name for the skills packaging. The `skills/` folder in this experiment is that packaging. It is not the GitHub Copilot service. The page says the Microsoft Copilot harness can retry and look for another path. This starter does not enable that behaviour. The Python core is the only path that produces a number.

## What each harness does here

| | Standard harness | Microsoft Copilot harness packaging |
| --- | --- | --- |
| Where it lives | `copilot-studio/` | `skills/*/SKILL.md` |
| How a question is handled | A topic collects the metric, the user, the periods, and the question date, then calls `explain()` | A skill description says when to use it. The skill calls the same function |
| Who confirms | The metric owner, on a separate object | The same object. The skill does not confirm by itself |
| What is offline | The Python sample | The Python sample |

Both harnesses are instructions for Copilot Studio. The sample that runs in this repository is the Python command in the README. It does not need a tenant.

## What neither harness is allowed to do

Neither harness may publish a report, email it, change a definition, or state a cause as established. Those actions are not tools. The skill descriptions do not list trigger phrases and do not assign routing weights.
