# Copilot Studio standard harness

This folder is the standard harness: topics that collect a metric, a user, two periods, and a question date, then call the Python core. The sample that runs without a tenant is:

```bash
python3 src/explain.py --request examples/sample_request.json --as-of 2026-06-15
```

The topics do not calculate a total. They do not publish a report.

See `system-prompt.md` for the instructions, and `power-automate-flow.md` for the confirmation step. The confirmation is deterministic. A message in the chat is not the confirmation.
