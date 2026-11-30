# Harness comparison

Opened on 30 November 2026: [Microsoft Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview).

The page names three harnesses: Microsoft Copilot harness, Customer Conversation harness, and standard harness. It did not use the words "GitHub Copilot harness". It did not say that a harness is not the GitHub Copilot service. That sentence, which older experiments in this repository repeat, is unverified against the page opened for this experiment. The skill files are still shipped, because the common brief asks for that layout. They are the Microsoft Copilot harness skills in the sense the page describes skills: instructions the agent can load.

The page describes the Microsoft Copilot harness as the one for reasoning-heavy, multi-step work, with files (Word, Excel, PowerPoint, PDF), skills and memory, a sandbox, and Copilot Credits. It states no price. This sample does not enable file editing, memory, or a sandbox, and it does not call a model.

The standard harness is described as rule-based topics you define. Files, skills and memory are "not a focus". Billing is described in a licensing article that was not opened. This experiment's `copilot-studio/` folder is a topic guide for that harness. It is not an importable solution.

The Customer Conversation harness is not used. A customer chat is the tipping-off risk this pack is built to avoid.

Neither harness is wired to a tenant in this repository. Both are specified to call the same Python functions: `assemble`, `record_reviewer_decision`, and `record_mlro_decision`.
