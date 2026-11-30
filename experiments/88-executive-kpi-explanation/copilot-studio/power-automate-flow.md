# Confirmation step

The confirmation is a separate object passed to `confirm_definition()`. It is not a sentence in the chat.

The flow, if an organisation builds one, does this and nothing else:

1. Take the `explanation_id` and `content_hash` from the draft the Python core returned.
2. Ask the directory metric owner, or the deputy named for that metric, to confirm that definition version.
3. Require each acknowledgement listed on the draft to be the boolean true.
4. Call `confirm_definition(draft, approval)`.
5. If `blocked_reason` is set, show it. Do not publish.
6. If the decision is approve, the explanation may be read. `published` and `emailed` stay false. `established_cause` stays false.

Do not let the flow write back to a semantic model, a dashboard, or a mailbox. Do not accept an approval that the user typed into the question.
