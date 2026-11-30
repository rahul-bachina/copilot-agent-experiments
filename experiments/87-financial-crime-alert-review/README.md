# Experiment 87 — Financial Crime Alert Review Assistant

Catalogue row **B010**. Autonomy **A1**. A deterministic assistant assembles a review pack and a draft rationale for a synthetic fiat transaction-monitoring or sanctions-screening alert. A qualified reviewer decides whether to close or escalate. Only the nominated officer (MLRO) decides whether to make a suspicious activity report.

This is the fiat sibling of Experiment 22 (catalogue UK07), which drafts narratives for on-chain alerts. The two are not interchangeable. This pack does not call Experiment 22's investigation function, because that function is written for on-chain cases and would mislabel a bank alert.

The runnable sample uses Python standard library only. It does not call a model and it does not need a network.

## Who it is for

A financial-crime analyst in a fictional UK firm who has to assemble the evidence behind a transaction-monitoring or name-screening alert, and the reviewer and nominated officer who decide what happens next. The sample firm in the fixtures is fictional.

## What it does

- Copies facts from the alert, the customer due-diligence record, the transaction history and the prior-alert history, and cites the source field on every fact.
- Marks an inferred item as inferred. The only inference is a repeated-cash pattern measured against a threshold and window that the rule itself states.
- Proposes one of three categories: `likely_false_positive`, `needs_more_information`, or `refer_for_escalation_consideration`. The proposal is not a decision.
- Scores a customer name against the pinned synthetic sanctions list and flags transliteration, a partial name and a date-of-birth conflict. It never auto-clears a match.
- Flags a stale pinned list, a caller-supplied list that differs from the pin, a malformed amount, a conflicting duplicate amount, and an unparseable, ambiguous, impossible or future date.
- Routes sanctions potential matches, PEP hits, structuring patterns, and distress, vulnerability or coercion cues to a human, including paraphrases. A cue list is separate from the held-out sentences.
- Refuses customer-channel text. A requested message is scanned and is not copied back.
- Records a reviewer decision and an MLRO decision only through the deterministic approval step, each bound to an agent-held copy of the pack and its hash.

## What it does not do

- It does not close an alert, escalate an alert, submit a suspicious activity report, freeze, block or exit an account, or contact a customer.
- It does not decide whether anyone has committed an offence, and it does not decide whether regulation 33 or section 330 applies.
- It does not invent a typology, a counterparty, an amount or a customer fact.
- It does not treat a role, a clearance or an approval written inside the case as true.
- It does not export the pack. There is no export tool.
- It is not legal advice and it is not a compliance opinion.

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r experiments/87-financial-crime-alert-review/requirements.txt
.venv/bin/python -m src.review \
  --input experiments/87-financial-crime-alert-review/examples/sample_alert.json \
  --as-of 2026-11-20
```

Run that from `experiments/87-financial-crime-alert-review`. The date is the date the question is about. The program does not use today's date.

```bash
.venv/bin/python -m pytest experiments/87-financial-crime-alert-review/tests
.venv/bin/python experiments/87-financial-crime-alert-review/eval/evaluate.py
```

The evaluation is a deterministic smoke test: 20 synthetic cases, 20 passed, 0 failed, 0 errors on the run recorded in `eval/smoke_report.json`. It is not a model score. Paraphrase recall and the grounding score are printed beside that total and are not added to it. On that run, recall was 21/21 for distress, vulnerability, coercion, structuring, sanctions, PEP and tipping-off wording, with 0 false inclusions on 22 negation controls and 20 clean customer lines. Grounding precision and recall were both 1.0 on 126 positive sentences and 22 negatives. Those figures describe this fixture set only.

## Shared code

| Neighbour | What is called | What is not copied |
| --- | --- | --- |
| Experiment 22 | The customer-channel refusal and the injection scan | The on-chain investigation, glossary codes, and any customer text |
| Experiment 16 | Whether evidence identifiers are missing | The customer file body |
| Experiment 10 | The exception category only | Party names |
| Experiment 08 | A redaction proposal, which is then masked again | Any claim that the text is anonymised |

## Approval

`record_reviewer_decision` accepts `close` or `escalate` from a directory reviewer who is not the analyst who assembled the pack. `record_mlro_decision` accepts `make_sar` or `do_not_make_sar` from the directory nominated officer. Neither function closes an alert or submits a report. The hash is of the agent-held projection. A caller who edits the pack and re-hashes it is refused. Tests cover more than eight kinds of post-approval edit, including a changed fact, disposition, rationale, distress flag, protective marking, legal hold, retention label, sanctions-list version, screening flag, injection flag and alert identifier.

Roles come from `fixtures/directory.json`. A role typed into the case is ignored.

## Citations

Opened on 30 November 2026. legislation.gov.uk warns that revised text may not be fully up to date. This list is not a decision that any section applies to a case.

- Proceeds of Crime Act 2002, sections 330, 331, 332 and 333A. Sections 333B, 333C and 333D were not opened.
- Money Laundering, Terrorist Financing and Transfer of Funds (Information on the Payer) Regulations 2017, regulations 18, 19, 21, 28 and 33. Regulation 35 was not opened. Terrorism Act 2000, Part 3 and section 21D, were not opened.
- Sanctions and Anti-Money Laundering Act 2018, section 1. Section 3 was not opened.
- OFSI, financial sanctions general guidance, publication page, last updated 12 May 2026. The HTML body returned 404, so no paragraph number is cited. The 28 January 2026 update on that page says the OFSI Consolidated List closed on 28 January 2026 and the UK Sanctions List is the only source for UK sanctions designations. The pinned list here is synthetic.
- JMLSG current-guidance page. The Part I and Part II PDFs were not opened. A paragraph-level claim would be unverified.
- FCA Handbook, FCG 3.2.5A (29 November 2024), on transaction monitoring, and the liaison-with-law-enforcement paragraph on the same page. The historical case studies on that page are not used.
- Microsoft Copilot Studio harnesses overview, opened 30 November 2026. See `docs/harness-comparison.md`.

Anything not opened is listed in `src/sources.py` and is marked unverified. No statistics are invented.

## Harnesses

Both Copilot Studio shapes are documented. Neither is an importable solution.

- Standard harness: `copilot-studio/`
- Skills layout (the common brief calls this the GitHub Copilot harness): `skills/` and `docs/github-copilot-harness.md`
- Microsoft Foundry: `docs/foundry.md`. The catalogue names Microsoft Foundry and Microsoft Sentinel. Neither product page was opened for this experiment. The sample does not connect to either.

## Limitations

- The sanctions list, the staff directory and the alerts are synthetic.
- Name scoring is token overlap. It is not a screening engine and it does not call the UK Sanctions List.
- Cue matching is stem matching inside a sentence, with a negation window. It will miss a paraphrase that shares no stem, and it can still match a stem used in an unrelated sense if the negation window does not cover it.
- Masking is pattern masking. It is not anonymisation.
- Protective-marking rank is a starter rule. The Government Security Classifications policy was not opened.
- The sample does not write to a case system.

## Licence

MIT. See the repository `LICENSE`.
