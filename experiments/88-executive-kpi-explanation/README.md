# Experiment 88: Executive KPI Explanation Assistant

Catalogue row **D001**. Autonomy **A0**. Stack: Microsoft Fabric and Microsoft 365, as a design. The runnable sample does not call Fabric, Power BI, Copilot, or a model. It reads a pinned synthetic semantic model.

Status: **Available**. The Python command below runs offline.

Harbeck Borough Council is invented. The people, phone number, and email address in the fixtures are not real. No customer, case study, or live result is stated.

## The problem

An executive asks why a KPI moved. A language model can answer from general knowledge when the question is not in the semantic model. That is the behaviour Microsoft documents for Copilot in Power BI, and it is the behaviour this starter refuses. Every number has to come from the pinned rows. A suggested driver is a hypothesis for the metric owner. It is not an established cause.

## Who it is for

A metric owner who has to confirm the definition before anyone relies on the explanation, and an executive who is entitled to some rows and not others.

## What it does

Given two periods and a question date, it:

- sums the rows the user is entitled to see, and breaks the movement down by a dimension the model holds
- keeps a recorded zero, and flags a blank, a malformed amount such as `£1,25.00`, an impossible date such as `13/13/2026`, and a value outside the allowed range
- flags a definition change, an unconfirmed or stale definition, a late or partial refresh, a small base, a seasonal month, and a one-off outlier
- suppresses a cell that could identify a person or a small team, withholds the total, and clears difference, percentage, and count aliases
- reports both values when two rows at the same grain disagree
- routes distress, safeguarding, and whistleblowing, including a paraphrase or a denial, to a person

The metric owner confirms the exact definition version through `confirm_definition()`. The confirmation is bound to an agent-held copy and its hash. A sentence in the question is not that step.

## What it does not do

- It does not change data, a definition, a target, or a dashboard.
- It does not publish or email a report.
- It does not present a cause as established, or say that a target was met or missed.
- It does not call Microsoft Fabric, Power BI, Copilot, or Microsoft Graph.
- It does not treat a caller-supplied glossary, directory, or approval as authoritative.
- It does not describe the output as anonymised.

## How to run

```bash
cd experiments/88-executive-kpi-explanation
python3 -m pip install -r requirements.txt
python3 fixtures/build_model.py
python3 src/explain.py --request examples/sample_request.json --as-of 2026-06-15
python3 -m pytest tests/ -q
python3 eval/evaluate.py
```

`eval/smoke_report.json` is a **DETERMINISTIC SMOKE TEST**. It is not a model score. Paraphrase recall is reported beside the case total and is not added to it.

The sample question is complaints received, April 2026 against May 2026, for user `USR-8801`. The pinned rows sum to 208 and 223. The difference is 15. Housing contributes 15. Revenues contributes 0, which is a recorded zero.

## Reuse

The core calls functions from other experiments. It does not copy their rule text.

- Experiment 20: `count_figure`, `sum_pence_figure`, `sentence`, `assert_sentences`, and `scan_text`. Sentence checks reject a pound sign or a percent sign that is not a cited figure.
- Experiment 36: `normalise_value` and `classify_values`. A currency that does not parse is not stored as zero. Disagreeing duplicates are not reduced to one value.
- Experiment 54: `invent_benchmark` is loaded and is not called. It raises if something tries to invent a benchmark.
- Experiment 53: `propose_outline` may be called for a fictional pack. `publish_deck` and `send_deck` are not called. The narrative flags stay unpublished.

Experiment 20's injection scanner does not apply negation. This starter keeps a phrase from that scanner only when its own sentence window also affirms the phrase.

## UK sources

These pages were the ones used while writing this starter on 30 November 2026.

- Code of Practice for Statistics, Edition 2.0, February 2018, PDF: [code.statisticsauthority.gov.uk](https://code.statisticsauthority.gov.uk/wp-content/uploads/sites/3/2018/02/Code-of-Practice-for-Statistics.pdf). Paragraph xii names the pillars Trustworthiness, Quality, and Value. T1.4 is impartial and objective presentation. Q1.1 is definitions. Q1.5 is bias and uncertainty. Q1.7 is changes over time. Q2 is sound methods. V3.2 is not materially misleading. V3.4 is advice on appropriate use. A later edition was not opened. This starter does not claim the 2018 PDF is the current edition.
- ONS policy on protecting confidentiality in tables of birth and death statistics, [ons.gov.uk](https://www.ons.gov.uk/methodology/methodologytopicsandstatisticalconcepts/disclosurecontrol/policyonprotectingconfidentialityintablesofbirthanddeathstatistics). Section 4.3 says no method is mandated and that very small numbers, usually less than three, are often suppressed, with secondary suppression so a value cannot be recovered by differencing. Section 4.4 gives an explorable-dataset example of less than five. The threshold of 5 in this starter is that example, applied as a starter control. It is not an ONS mandate. The SRS output-checking guidance (September 2025) usually requires unweighted counts of 10, including percentages. That threshold is not applied here.
- UK GDPR Article 5, [legislation.gov.uk](https://www.legislation.gov.uk/eur/2016/679/article/5). Article 5(1)(a) is lawfulness, fairness, and transparency. Article 5(1)(c) is data minimisation. Article 5(1)(d) is accuracy. Article 5(1)(e) is storage limitation and, on the page opened, refers to Article 84B. Article 84B was not opened. Data Protection Act 2018 section 1(2) says most processing is subject to the UK GDPR. Article 6 was not opened. No lawful basis is asserted.

## Microsoft sources

Opened on 30 November 2026:

- [Copilot Studio harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview). The page names the Microsoft Copilot harness, the Customer Conversation harness, and the standard harness. It does not use the words "GitHub Copilot harness". The skills folder in this experiment is the packaging the common brief calls the GitHub Copilot harness. It is not the GitHub Copilot service. The page states no price.
- [Copilot in Power BI](https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction). When a question relates to data in the semantic model, Copilot uses the model. Otherwise it can answer from the model's general knowledge. This starter does not do that. It says when the model cannot support an answer.
- [Row-level security in Power BI](https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security). RLS restricts rows for the Viewer role. Workspace Admin, Member, and Contributor bypass RLS. This starter's filter is a fixture. It does not grant those roles.
- [Microsoft Foundry, from the classic portal](https://learn.microsoft.com/en-us/azure/foundry/how-to/navigate-from-classic). The current name is Microsoft Foundry. This document does not use the retired product name.

Entra Agent ID, Conditional Access, Power Platform DLP as a configured policy, prompt shields, Key Vault, Purview, and Application Insights were not opened. Treat that product behaviour as unverified.

## Layout

| Path | What it is |
| --- | --- |
| `src/explain.py` | The explainer and `confirm_definition()` |
| `fixtures/` | The pinned model. Regenerate with `fixtures/build_model.py` |
| `skills/` | Three skills for the Microsoft Copilot harness packaging |
| `copilot-studio/` | The standard-harness topics, as instructions |
| `eval/` | 42 questions and the smoke scorer |
| `docs/` | Architecture, harnesses, Foundry, and permissions |

## Licence

MIT. See the repository `LICENSE`.
