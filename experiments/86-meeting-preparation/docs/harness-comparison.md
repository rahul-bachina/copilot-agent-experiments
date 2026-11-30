# Harness comparison

Both Copilot Studio harnesses call the same Python core. Microsoft Foundry is an optional note beside the JSON. It is not a third harness, and no resource is deployed.

| | Standard harness | Microsoft Copilot harness | Microsoft Foundry |
|---|---|---|---|
| What this folder ships | Topics in `copilot-studio/` | Skills in `skills/` | `docs/foundry.md` |
| What it calls | `confirm_scope`, `prepare_brief`, `acknowledge_brief` | The same three functions | Nothing in the default path |
| Reads before confirmation | No | No | No |
| Sends or writes | No | No | No |
| Retry | Not enabled | Not enabled. The overview says the harness can retry. This starter does not turn that on. | Not called |

The harness overview was opened on 30 November 2026: [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview). It names the Microsoft Copilot harness, the Customer Conversation harness, and the standard harness. It does not use the words GitHub Copilot harness. The common-brief sentence that the skills layout is not the GitHub Copilot service was not on that page. That sentence is unverified.

Work IQ and Microsoft Graph are described in `src/sources.py` from pages opened the same day. This starter does not call them. The sample reads a pinned file. `graph_mode` is `synthetic_mock`.
