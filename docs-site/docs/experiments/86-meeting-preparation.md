# Meeting preparation assistant

Catalogue row W002. Autonomy A0. The starter drafts a read-only meeting brief from a synthetic Microsoft 365 tenant. The signed-in user confirms the meeting and the sources before anything is read. This page is a briefing, not a brief and not an invitation response.

## The problem

Someone preparing for a meeting needs the purpose, the agenda, the people, the open actions, and the relevant documents, each tied to a source. The same tenant also holds items they cannot open, items above a sensitivity label, two figures for one fact, and mail that tells an agent to accept the meeting or to email the attendees.

## Who it helps

A signed-in user who wants a first draft they can check before the meeting. The organisation gets a record that the source list was confirmed before the read, and that seeing the draft did not send it or change the meeting.

A person whose message shows distress, a grievance, whistleblowing, or a safeguarding concern is not turned into a routine agenda line. The cue is flagged for the user. The cue text is not copied into the flag.

Reedham Shared Services is fictional.

## What it does

After the user confirms the meeting and the sources, the starter drafts the purpose, the agenda, attendees and roles from the pinned directory, open actions and decisions, relevant documents, and suggested questions. A factual statement is a span of the cited field. An inferred question is marked inferred. A conflicting value is shown twice and not chosen. A stale item, an external attendee, a malformed amount, and an unreadable or ambiguous date are flagged.

Content the user cannot open, content from a source they did not permit, and content above their directory ceiling is withheld. OFFICIAL-SENSITIVE, including OFFICIAL SENSITIVE and the en-dash form, is not downgraded to OFFICIAL. A SECRET cover page is caught from the text. A legal hold and a retention label are kept.

Phones, emails, dates of birth, postal addresses, third-party names in excerpts, and account numbers are masked. A count of people below 5 is not published. Instructions inside mail, chat, or a document are recorded and not followed.

UK GDPR Article 5(1)(c), Article 5(1)(f), and Article 25, the Government Security Classifications policy paragraphs 5 and 25, and the ICO guidance on AI and data protection were opened on 30 November 2026. Microsoft 365 Copilot, Work IQ, and the Graph list-events page were opened the same day. This starter does not call them. The quotes are in `src/sources.py`. They are not a finding that a duty was met.

## What it does not do

It does not send mail or email attendees. It does not accept, decline, or reschedule an invitation. It does not write to a calendar, a file, or a chat. It does not invent a fact, a decision, an attendee, or a quote. It does not read before the user confirms the meeting and the sources. It does not apply a caller-supplied directory, schedule, or clearance. It does not treat a sentence in a message as the confirmation. It does not drop a protective marking, a legal hold, or a retention label.

## How the work flows

1. The signed-in user names the meeting, the sources, and the date the question is about.
2. **Human approval:** `confirm_scope()` stores that scope only when the user is on the pinned directory, any supplied role matches, `pins_seen` is the boolean true, and the meeting is visible to them. The subject is not copied. If this step is missing, nothing is read.
3. `prepare_brief()` reads linked items from the confirmed sources. An item the user cannot open, did not permit, or that sits above the directory ceiling is withheld. The body is not copied. A hold and a retention label are kept.
4. Statements cite the source. Conflicts are not resolved. Inferred questions are marked. Personal data in excerpts is masked. A small headcount is not published.
5. If the text shows distress, a grievance, whistleblowing, or safeguarding, including a paraphrase or a denial, **Human approval:** the user has to see that route. It is not a routine summary. The same applies to a stale item, a hold, an unreadable date, a conflict, an injection, a biased criterion, and a malformed amount. Those flags sit inside the content hash.
6. **Human approval:** the signed-in user acknowledges this held hash. Every required acknowledgement has to be the boolean true. An edited brief, even if the caller hashes the edit, is refused. Acknowledgement does not send the brief and does not change the meeting.

```mermaid
flowchart TD
  A[User names a meeting and a source list] --> B[Human: confirm the meeting and the sources]
  B -->|Missing or refused| Z[No content is read]
  B -->|Confirmed| C[Draft from permitted items the user can open]
  C --> D{Concern, hold, stale item, conflict, unreadable date, injection, or personal data?}
  D -->|Yes| E[Human: see that flag inside the hash]
  D -->|No| F[Draft brief and content hash]
  E --> F
  F --> G[Human: signed-in user acknowledges this hash]
  G --> H[Nothing is sent, accepted, or written]
```

## Architecture diagram

![The user confirms the meeting and the sources before the draft is read, then acknowledges the held hash. Sending, accepting, and writing are not tools.](img/86-meeting-preparation-architecture.png)

## Microsoft stack

Catalogue row W002 names Microsoft 365 and Work IQ. The skills in the experiment folder are the Microsoft Copilot harness, in the layout the common brief calls the GitHub Copilot harness. The harness overview was opened on 30 November 2026. The page used the name Microsoft Copilot harness. It did not use the words GitHub Copilot harness. The page says that harness retries and finds alternative paths. This starter does not enable that. The sentence that this harness is not the GitHub Copilot service was not on that page. That point is unverified.

The standard harness is a topic guide. It is not an importable solution. This starter does not call Power Automate. Microsoft Foundry is an optional note beside the JSON. It is not a third harness, and no resource is deployed. Work IQ and Microsoft Graph are not called. The sample reads a pinned file.

## Security and permissions

Reads, after confirmation, are the synthetic calendar, mail, chat, and files linked to that meeting, plus the pinned directory. A caller-supplied directory, schedule, or clearance is not a read that changes access. Writes are off. Sends are off. Sending, accepting, declining, rescheduling, and writing a calendar, a file, or a chat are disabled high-risk actions.

Entra Agent ID, Conditional Access for agents, Power Platform DLP as a configured policy, Microsoft Foundry prompt shields, Key Vault, Purview, and Application Insights were not opened on 30 November 2026. Treat that product behaviour as unverified.

## How to try it

From `experiments/86-meeting-preparation`, install the requirements and run:

```bash
python -m pytest tests/ -q
python eval/evaluate.py
python src/brief.py --request examples/sample_request.json --as-of 2026-11-18
```

The sample request has no confirmation, so the last command reads nothing. `eval/smoke_report.json` is a deterministic smoke test of 20 synthetic cases. It is not a model score. Paraphrase recall, the grounding score, and the leakage fixtures are not added to that total.

## Limitations

The paraphrase set is a fixture of 22 sentences in each of four categories, not a live recall rate. Unseen wording is not flagged. The grounding score is the labelled fixture, not a model. The tenant is synthetic. Masking does not claim the text is anonymised. The small-number threshold of 5 is a starter control. Treating OFFICIAL-SENSITIVE as stricter than OFFICIAL, when withholding, is a starter control: policy paragraph 5 names three tiers, and paragraph 25 describes -SENSITIVE as a marking on OFFICIAL. Commercial labels on the tenant are not those tiers. UK GDPR Article 6 was not opened. No lawful basis is asserted. The full sample is not to be relied on, because it contains a stale note, a conflict, a concern, an ambiguous date, a qualified decision, and a malformed amount. No tenant is configured.

## Source

The folder is [experiments/86-meeting-preparation](https://github.com/rahul-bachina/copilot-agent-experiments/tree/main/experiments/86-meeting-preparation) on GitHub. The runnable draft is `src/brief.py`. The licence is MIT.
