# Power Automate

This sample does not call Power Automate. No flow is deployed.

A team that later wraps the Python core would keep the same boundary: the flow may pass the case and the as-of date to `assemble`, and it may pass a separate approval object to `record_reviewer_decision` or `record_mlro_decision`. It would not add an action that writes to a case system, submits a report, or sends a customer message.

That flow is not in this folder. The product behaviour of Power Automate was not opened for this experiment.
