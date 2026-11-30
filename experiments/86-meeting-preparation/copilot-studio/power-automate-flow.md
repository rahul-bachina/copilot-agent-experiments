# Power Automate

Catalogue row W002 names Microsoft 365 and Work IQ. This folder does not import a flow, and it does not call Work IQ.

A flow, if someone builds one later, may call `confirm_scope` and then `prepare_brief`, and show the JSON to the signed-in user. It must not send mail, accept or decline an invitation, or write a calendar, a file, or a chat. The acknowledgement stays the Python step `acknowledge_brief`, bound to the held hash.

No connector in this starter has a write privilege. `tools.writes.enabled` is false. `tools.sends.enabled` is false. The sample reads `fixtures/tenant.json`. `graph_mode` stays `synthetic_mock`.
