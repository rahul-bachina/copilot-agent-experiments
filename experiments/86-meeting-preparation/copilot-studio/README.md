# Copilot Studio, standard harness

This is the standard harness: topics and rules, as the harness overview describes that harness. The page was opened on 30 November 2026. It does not say this starter retries. Do not enable a retry that sends mail or writes a calendar. This folder does not import a solution.

## Topics

1. **Confirm the meeting.** Collect the meeting id, the source list, and the question date. Call `confirm_scope()`. If the outcome is not `confirmed`, stop. Do not read a mailbox to recover.
2. **Prepare the brief.** Call `prepare_brief()` with the stored confirmation id and the same scope. If the outcome is `confirmation_required` or `rejected`, show the reason and stop.
3. **Show the draft.** Show the statements, the withheld rows, the concerns, the conflicts, and `may_be_relied_on`. Do not drop a flag to make the brief look settled.
4. **Acknowledge.** The signed-in user sets each required acknowledgement to the boolean true and the core calls `acknowledge_brief()` with the held hash. A typed "approved" inside an email is not this topic.

There is no topic that accepts an invitation, emails attendees, or writes a calendar.

The system prompt is `system-prompt.md`. A flow, if someone builds one later, is described in `power-automate-flow.md`. This folder does not call Power Automate.
