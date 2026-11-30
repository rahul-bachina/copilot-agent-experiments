# Financial crime alert review

Catalogue row B010. Autonomy A1. The starter assembles a review pack and a draft rationale for a synthetic fiat transaction-monitoring or sanctions-screening alert. A qualified reviewer decides whether to close or escalate. The nominated officer decides whether to make a suspicious activity report. This page is a briefing, not a review and not a report.

Experiment 22 is the on-chain sibling. This one does not call that investigation, because it would mislabel a bank alert.

## The problem

A transaction-monitoring rule or a name-screening export is a pile of rows. A draft that invents a typology, a counterparty, or an amount puts a fact into the file that nobody supplied. A partial name, a transliteration, or a date-of-birth conflict is not a clear miss. A sentence in the export can claim the alert is already closed, or that the writer is the nominated officer.

Telling the customer that an alert, an investigation, or a report exists is the tipping-off risk in Proceeds of Crime Act 2002 section 333A. The starter drafts no customer text.

## Who it helps

A financial-crime analyst who wants the evidence in one pack, with each fact tied to a source field. The reviewer and the nominated officer get a hash of the exact pack they are being asked to decide on.

A customer whose words show distress, vulnerability, or coercion is not processed as a routine false positive. A sanctions potential match, a PEP hit, and a structuring pattern take the same human route.

The sample firm is fictional.

## What it does

Given a synthetic alert and the date the question is about, the starter copies facts from the alert, the due-diligence record, the transactions, and the prior-alert history. An inferred item is marked. The only inference is a repeated-cash pattern measured against a threshold and a window the rule itself states.

It proposes `likely_false_positive`, `needs_more_information`, or `refer_for_escalation_consideration`. The proposal is not a decision. Reasons come from the evidence. A salary purpose does not override a distress cue.

Name screening is scored against the pinned synthetic list. Transliteration, a partial name, and a date-of-birth conflict are flagged. A match is never auto-cleared. A caller-supplied list that differs from the pin is flagged and not used. A list older than the stated window is flagged.

A malformed amount such as £1,25.00 is flagged and is not coerced. An unambiguous date such as 12/12/2024 is read. 05/06/2024 is ambiguous and is not chosen. A future or impossible date is flagged. Conflicting amounts for the same transaction are not settled by picking one.

Phones, emails, dates of birth, postal addresses, account numbers, and personal names are masked. Experiment 08 counts identifiers and does not describe the text as anonymised. Experiment 16 returns missing evidence identifiers without the file body. Experiment 10 returns a Travel Rule category without party names.

Protective markings are read from the content and the metadata, and the higher marking is kept. OFFICIAL-SENSITIVE is not read as OFFICIAL. A legal hold and a retention label are kept.

Sections 330, 331, 332 and 333A of the Proceeds of Crime Act 2002, regulations 18, 19, 21, 28 and 33 of the Money Laundering Regulations 2017, section 1 of the Sanctions and Anti-Money Laundering Act 2018, the OFSI publication page, the JMLSG current-guidance page, and FCA Handbook FCG 3.2 were opened on 30 November 2026. The quotes are context. They are not a finding that a duty was met. Sections 333B to 333D, regulation 35, and section 3 of the 2018 Act were not opened. The OFSI HTML body returned 404, so no paragraph number is cited. The JMLSG PDFs were not opened. No statistics are stated.

## What it does not do

It does not close or escalate an alert. It does not submit a suspicious activity report. It does not freeze, block, or exit an account. It does not contact the customer. It does not export the pack. It does not decide that an offence has been committed. It does not invent a fact. It does not treat a sentence in the case as an approval or a role. It does not call a live model.

## How the work flows

1. The analyst supplies the synthetic case and the date the question is about.
2. The pack reads the pinned sanctions list and the pinned directory. A list or a directory in the case is compared and not used. Instructions in the text are recorded and not followed.
3. Each readable fact is copied and cited. A bad amount or date is flagged and not coerced.
4. Experiment 22 refuses the customer channel. Experiments 16, 10, and 08 are called for context and do not contribute personal data to the pack.
5. If the case shows a sanctions potential match, a PEP hit, a structuring pattern, or distress, vulnerability, or coercion, including a paraphrase, the proposal is `refer_for_escalation_consideration`. **Human approval:** the reviewer records that they have seen that route before a decision can be recorded.
6. If the list or a source is stale, a marking was applied, a legal hold or a retention label is present, or an instruction was detected, **Human approval:** the reviewer sets the matching acknowledgement to the boolean true.
7. **Human approval:** a directory reviewer who did not assemble the pack records close or escalate against this content hash. The alert is not closed and is not escalated by the agent.
8. **Human approval:** the nominated officer records whether to make a report against the same hash. The report is not submitted.

```mermaid
flowchart TD
  A[Analyst supplies a synthetic alert and the question date] --> B[Either harness calls assemble]
  B --> C{Sanctions, PEP, structuring, or distress?}
  C -->|Yes| D[Human: reviewer sees the route]
  C -->|No| E[Pack, cited facts, and a hash]
  D --> E
  E --> F[Human: reviewer records close or escalate for this hash]
  F --> G[Human: nominated officer records whether to report]
  G --> H[The alert is not closed and no report is submitted]
```

## Architecture diagram

![The reviewer and the nominated officer decide. Closing, reporting, freezing, and contacting the customer are not tools.](img/87-financial-crime-alert-review-architecture.png)

## Microsoft stack

Catalogue row B010 names Microsoft Foundry and Microsoft Sentinel. Neither product page was opened for this experiment. The sample does not connect to either. The skills in the experiment folder follow the layout the common brief calls the GitHub Copilot harness. The harness overview was opened on 30 November 2026. The page used the name Microsoft Copilot harness. It did not use the words GitHub Copilot harness, and it stated no price. The sentence that this harness is not the GitHub Copilot service was not on that page. That point is unverified.

The standard harness is a topic guide. It is not an importable solution. This starter does not call Power Automate. The Customer Conversation harness is not used, because a customer chat is the tipping-off risk.

## Security and permissions

Reads are the synthetic case, the pinned list, and the pinned directory. Writes are off. Sends are off. Closing, escalating, submitting a report, contacting a customer, and moving money are disabled high-risk actions. There is no export tool.

Entra Agent ID, Conditional Access for agents, Power Platform DLP as a configured policy, Microsoft Foundry prompt shields, Key Vault, Purview, and Application Insights were not opened on 30 November 2026. Treat that product behaviour as unverified.

## How to try it

From `experiments/87-financial-crime-alert-review`, install the requirements and run:

```bash
python -m pytest tests/ -q
python eval/evaluate.py
python -m src.review --input examples/sample_alert.json --as-of 2026-11-20
```

`eval/smoke_report.json` is a deterministic smoke test of 20 synthetic cases. It is not a model score. Paraphrase recall and the grounding score are not added to that total.

## Licence

MIT. See the repository `LICENSE`.
