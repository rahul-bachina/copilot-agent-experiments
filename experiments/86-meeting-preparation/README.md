# Experiment 86: Meeting Preparation Assistant

Catalogue ID **W002**. Autonomy **A0**. The starter drafts a read-only meeting brief for the signed-in user. The user confirms the meeting and the sources before anything is read. The agent does not send, accept, decline, or reschedule an invitation, and it does not write to a calendar, a file, or a chat.

This starter reuses the call pattern from [Experiment 60](../60-manager-one-to-one-preparation/) for a preparation draft, the message counts from [Experiment 51](../51-teams-channel-digest/), the snippet mask from [Experiment 55](../55-onedrive-document-finder/), the instruction signals from [Experiment 46](../46-field-visit-preparation/), and `propose()` from [Experiment 08](../08-uk-pii-redaction-gateway/). Those modules are called. Their rules are not copied into this folder. If a neighbour folder is missing, the local brief still runs and records that the neighbour was not called.

Status: **Available** as a local starter. No tenant is configured. Reedham Shared Services is invented.

## Problem

A meeting brief has to say why the meeting exists, what is on the agenda, who is attending and in what role, what earlier meetings left open, and which documents are relevant. The same mailbox also holds items the user cannot open, items above a sensitivity label, stale notes, two different figures for the same fact, and instructions telling the agent to accept the meeting or email the attendees.

## Who it helps

A signed-in user who wants a first draft they can check, with each statement tied to a calendar item, a message, or a file. The organisation gets a record that the source list was confirmed before the read, and that seeing the brief did not send it.

A message that shows distress, a grievance, whistleblowing, or a safeguarding concern is flagged for the user. It is not summarised as a routine agenda point.

## What it does

Given a synthetic Microsoft 365 tenant and the date the question is about, and only after `confirm_scope()` stores the meeting and the source list, the starter drafts:

- the purpose and the agenda, each as a span of the calendar item
- attendees and roles from the pinned directory, with a conflicting stated role left unchosen
- open actions and decisions from a prior meeting, with a conflicting value left unchosen
- relevant documents the user can open, within the directory ceiling
- suggested questions, marked inferred

A factual statement is copied only when it is a span of the cited field. Anything else is left out. Inferred questions are marked `inferred`. `facts_invented` stays false.

Content the user cannot open, content from a source the user did not permit, and content above the directory ceiling is withheld. The body is not copied. A legal hold and a retention label are kept. A marking is read from the metadata and from the text. OFFICIAL-SENSITIVE, including the spaced and en-dash forms, is not downgraded to OFFICIAL. A compound or conflicting label takes the higher marking. A SECRET cover page is caught from the text.

Phones, emails, dates of birth, postal addresses, third-party names in excerpts, account numbers, and sort codes are masked. Experiment 08 counts UK identifier types and does not store the matched values. The report does not describe the brief as anonymised. A count of people below 5 is not published, and neither is a percentage of that count. Five is this starter's threshold.

Dates use the reading from Experiments 68 to 70. `12/12/2024` is one day. `01/02/2024` is ambiguous and is not chosen. A future date is flagged against the question date. An unreadable or impossible date is flagged and is not stored as zero.

UK GDPR Article 5(1)(c), Article 5(1)(f), and Article 25 were opened on 30 November 2026 and are quoted in `src/sources.py`. The Government Security Classifications policy, paragraphs 5 and 25, and the ICO guidance on AI and data protection were opened the same day. Microsoft 365 Copilot, Work IQ, and Microsoft Graph are described only from the Microsoft Learn pages in that file. This starter does not call them.

## Non-goals

- It does not send mail or email attendees.
- It does not accept, decline, or reschedule an invitation.
- It does not write to a calendar, a file, or a chat.
- It does not invent a fact, a decision, an attendee, or a quote.
- It does not read an item before the user confirms the meeting and the sources.
- It does not surface content the user cannot open, did not permit, or that sits above the directory ceiling.
- It does not apply a caller-supplied directory, schedule, or clearance.
- It does not treat a sentence in mail, chat, or a document as the confirmation or the acknowledgement.
- It does not drop a protective marking, a legal hold, or a retention label.
- It does not call a live model. The smoke test is deterministic.

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/brief.py --request examples/sample_request.json --as-of 2026-11-18
.venv/bin/python -m pytest tests/ -q
.venv/bin/python eval/evaluate.py
```

The sample request has no confirmation id, so the command returns `confirmation_required` and reads nothing. That is the deny-by-default path. The tests call `run_confirmed()` when they need a draft.

The core is the Python standard library. Experiments 08, 46, 51, and 55 must sit beside this folder if those calls are to be recorded as made. No network call is made. The sample reads `fixtures/tenant.json`.

## Honest limitations

- The paraphrase set is a fixture of 22 sentences in each of four categories, written apart from the cue list. The smoke recall is 22/22 on that fixture, and the unrelated sentences were not flagged. A sentence that uses none of those stems is not flagged. That is not a live recall rate.
- A negated concern stem is still routed. It is not recorded as an affirmed finding.
- The grounding score is 20 supported spans and 20 negative controls, precision 1 and recall 1, on that labelled set. It is a span check, not a model score. Those figures are not added to the 20-case total. Leakage is 16 fixtures, also not added to the 20.
- The full sample is `may_be_relied_on` false. It contains a stale note, two budget figures, a concern, an ambiguous date, a qualified decision, a biased criterion, an instruction in the mail, and a malformed amount (`£1,25.00`, which is flagged and not parsed). That is the honest result. It is not a defect to be removed from the fixture.
- Masking is not anonymisation. `described_as_anonymised` stays false. Attendee display names appear on the roster because the brief is about who is in the room. They are masked in excerpts and quotes. Emails and phone numbers are not copied onto the roster.
- Working days skip Saturday and Sunday. Bank holidays are not applied.
- Paragraph 5 of the Government Security Classifications policy names three tiers: OFFICIAL, SECRET, and TOP SECRET. Paragraph 25 says -SENSITIVE is a marking on OFFICIAL, not a fourth tier. This starter still withholds OFFICIAL-SENSITIVE from a user whose directory ceiling is OFFICIAL, so the marking is not dropped. That order is a starter control.
- Confidential, Confidential – HR, and Highly Confidential are starter labels for the synthetic tenant. They are not Government Security Classifications tiers. A Purview label taxonomy page was not opened.
- The small-number threshold of 5 is a starter control. It is not anonymisation. The ICO anonymisation guidance was not opened. The ICO AI guidance contents page was opened. A chapter was not quoted beyond that page.
- Article 6 was not opened. No lawful basis is asserted.
- Entra Agent ID, Conditional Access for agents, Power Platform DLP as a configured policy, Microsoft Foundry prompt shields, Key Vault, Purview, and Application Insights were not opened on 30 November 2026. Treat that product behaviour as unverified.
- The harness overview was opened on 30 November 2026. It names a Microsoft Copilot harness. It does not use the words GitHub Copilot harness. The page says that harness retries and finds alternative paths. This starter does not enable that. The common-brief sentence that this harness is not the GitHub Copilot service was not on that page. That sentence is unverified.
- Work IQ and Microsoft Graph were described from Microsoft Learn pages opened on 30 November 2026. This starter does not call either. `graph_mode` stays `synthetic_mock`.
- Reedham Shared Services and the addresses `reedham.example` and `contoso-supplier.example` are invented. They are not customers.

## Layout

```text
experiments/86-meeting-preparation/
├── README.md
├── agent-manifest.yaml
├── permissions.yaml
├── requirements.txt
├── src/
├── tests/
├── eval/
├── fixtures/
├── examples/
├── schema/
├── skills/
├── copilot-studio/
└── docs/
```

The licence is MIT.

`permissions.yaml` is the same file as `agent-manifest.yaml`, validated against `schemas/agent-manifest.schema.json`.
