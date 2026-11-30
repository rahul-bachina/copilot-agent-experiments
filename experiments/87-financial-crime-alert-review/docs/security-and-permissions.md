# Security and permissions

`permissions.yaml` is the same file as `agent-manifest.yaml`. Both validate against `schemas/agent-manifest.schema.json`.

Reads are one synthetic case, the pinned sanctions list, and the pinned directory. Writes are off. Sends are off. Closing or escalating an alert, submitting a report, changing a production record, contacting a customer, and moving money are disabled high-risk actions.

Tool schemas in `schema/` set `additionalProperties` to false. None of them is an export.

The approval step ignores a role, a clearance, or an approval written into the case. It checks `fixtures/directory.json`. The analyst who assembled the pack cannot approve it, even if that reference is also listed as a reviewer.

Entra Agent ID, Conditional Access for agents, Power Platform DLP as a configured policy, Microsoft Foundry prompt shields, Key Vault, Purview, and Application Insights were not opened on 30 November 2026. Treat that product behaviour as unverified. Assumption A5 in the manifest says the same thing.
