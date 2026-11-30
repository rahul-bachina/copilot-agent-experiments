# Standard harness

This folder is a topic guide for the Copilot Studio standard harness. It is not a solution you can import.

The harnesses overview, opened 30 November 2026, describes the standard harness as rule-based topics you define. See `docs/harness-comparison.md`.

Suggested topics, all of which call the Python core and none of which act:

1. Assemble a pack. Inputs are the case file and the as-of date. Output is the JSON. The topic does not close the alert.
2. Record a reviewer decision. Inputs are the approver reference, `close` or `escalate`, the content hash, and the acknowledgements. A refusal is shown to the person. The alert is unchanged.
3. Record the nominated officer's decision. Inputs are the officer reference, `make_sar` or `do_not_make_sar`, and the same hash. The topic does not submit a report.
4. A person asks to tell the customer, freeze the account, or export the pack. The topic says those actions are not available.

Do not add a customer-facing topic. A chat with the customer is the tipping-off risk this pack refuses.
