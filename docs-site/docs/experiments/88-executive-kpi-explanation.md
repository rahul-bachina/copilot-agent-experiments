# Executive KPI explanation

An executive asks why a KPI moved. This starter answers from a pinned synthetic semantic model. Every published number is a sum, a count, or a pinned target. A suggested driver is a hypothesis for the metric owner. It is not an established cause.

Catalogue row D001. Autonomy A0. Status: Available. The Python sample runs offline on synthetic data.

Harbeck Borough Council is invented. No customer or live Fabric result is stated.

## The problem

A language-model answer can fill a gap with general knowledge. Microsoft's page on Copilot in Power BI, opened on 30 November 2026, says that when a question is not about data in the semantic model, Copilot can answer from general knowledge. That is the wrong behaviour for a board figure. This starter says when the model cannot support an answer.

## Who it helps

An executive who wants a movement explained from the rows they are allowed to see. A metric owner who has to confirm the definition before anyone relies on the explanation. An organisation that needs the definition version, the refresh, and the disclosure rules to stay visible.

## What it does

It computes the period-over-period movement and breaks it down by a dimension the model holds. It flags a definition change, an unconfirmed or stale definition, a late or partial refresh, a small base, a seasonal month, a one-off outlier, a malformed value, a missing value, and a conflicting duplicate. It suppresses a cell that could identify a person or a small team, and it withholds the total so the cell cannot be recovered by subtraction. It routes distress, safeguarding, and whistleblowing, including a paraphrase, to a person.

## What it does not do

- It does not change data, a definition, a target, or a dashboard.
- It does not publish or email a report.
- It does not present a cause as established, or say that a target was met or missed.
- It does not call Microsoft Fabric, Power BI, Copilot, or Microsoft Graph.
- It does not describe the output as anonymised.
- It does not accept a glossary, a directory, or a confirmation written in the question.

## How the work flows

1. The person names a metric, a user, two periods, and the question date.
2. The core loads the pinned model. A glossary or directory in the request is ignored.
3. Rows the user is not entitled to see are withheld. Their values are not copied.
4. Values and dates that will not parse are flagged. They are not coerced to zero.
5. Entitled rows are summed. Small cells are suppressed. The draft is hashed. `human_confirmation` is null.
6. If the question or a comment shows distress, safeguarding, or whistleblowing, the draft is a route to a person, not a routine explanation. The metric owner records that they have seen it.
7. The directory metric owner, or their deputy for that metric, confirms the held definition version and the held hash, or returns the draft.
8. The explanation may be read. It is not published. `established_cause` stays false.

```mermaid
flowchart TD
    ask[Question, user, two periods, question date] --> load[Load the pinned model]
    load --> filter[Keep only entitled rows]
    filter --> parse[Parse values and dates]
    parse --> flags{Bad value, stale definition, or a route?}
    flags -->|Route| humanRoute[Metric owner sees the route]
    flags -->|Data flag| draft[Draft the movement and the hash]
    flags -->|Usable rows| draft
    humanRoute --> confirm[Metric owner confirms this hash and this definition]
    draft --> confirm
    confirm --> read[The explanation may be read]
    read --> stop[Nothing is published]
    classDef human fill:#fdecea,stroke:#8a1f11,stroke-width:2px
    class humanRoute,confirm human
```

## Architecture diagram

![Boxes for the pinned model, either Copilot Studio harness, the draft explanation, and the metric owner's confirmation. A separate box lists the actions that are not tools: changing data, changing a definition, publishing, and establishing a cause.](../img/88-executive-kpi-explanation-architecture.png)

The source image is `experiments/88-executive-kpi-explanation/docs/architecture_diagram.png`. The site build copies it.

## Microsoft stack

The design stack is Microsoft Fabric and Microsoft 365. The runnable sample is Python over CSV and Parquet.

Copilot Studio is described in two packagings. The standard harness is `copilot-studio/`: topics that collect the question and call `explain()`. The skills in `skills/` are the packaging the common brief calls the GitHub Copilot harness. The Learn page opened on 30 November 2026 names that harness the Microsoft Copilot harness. It does not use the words "GitHub Copilot harness", and it is not the GitHub Copilot service.

Microsoft Foundry is optional and is not called. The current product name is Microsoft Foundry. The page that describes the portal rename was opened on 30 November 2026.

## Security and permissions

Writes are off. Sends are off. Autonomy is A0. The metric owner confirms the agent-held copy. Tests refuse at least eight kinds of edit after that confirmation, including a caller who re-hashes a changed package.

The threshold of 5 is this starter's disclosure control. The ONS birth-and-death policy, section 4.3, says no method is mandated. Section 4.4 gives an explorable-dataset example of less than five. The SRS guidance that usually requires unweighted counts of 10 is not applied. The output is not described as anonymised.

UK GDPR Article 5(1)(a), (c), (d), and (e) were opened. Article 5(1)(e) refers to Article 84B, which was not opened. Article 6 was not opened. No lawful basis is asserted.

The Code of Practice for Statistics PDF, Edition 2.0, February 2018, was opened. A later edition was not opened. This page does not claim that PDF is the current edition.

Entra Agent ID, Conditional Access, Power Platform DLP as a configured policy, prompt shields, Key Vault, Purview, and Application Insights were not opened. Treat that product behaviour as unverified.

## How to try it

From `experiments/88-executive-kpi-explanation`:

```bash
python3 -m pip install -r requirements.txt
python3 src/explain.py --request examples/sample_request.json --as-of 2026-06-15
python3 eval/evaluate.py
```

The sample is complaints received, April 2026 against May 2026. The pinned rows sum to 208 and 223. The difference is 15. `eval/smoke_report.json` is a deterministic smoke test, not a model score. Forty-two cases are scored. Paraphrase recall is reported beside that total and is not added to it.

## Limitations

- The model is synthetic. It is not a Fabric semantic model, and the row filter is not Power BI row-level security. Microsoft's page says workspace Admin, Member, and Contributor bypass RLS. This fixture does not grant those roles.
- A paraphrase that uses none of the stems is not flagged. Recall on the held-out set is reported in the smoke file. It is not a claim about every possible wording.
- The confirmation lives in process memory. A new process does not remember it.
- Currency sentences do not contain a pound sign, because the reused sentence check rejects one. Amounts are in pence in the figure objects.
- A later edition of the Code of Practice was not opened. Article 6 and Article 84B were not opened.

## Source

[experiments/88-executive-kpi-explanation](https://github.com/rahul-bachina/copilot-agent-experiments/tree/main/experiments/88-executive-kpi-explanation)
