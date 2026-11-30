# Architecture

The sample is one Python package. `assemble` in `src/review.py` reads a synthetic case and the date the question is about. It writes nothing and calls no model.

The pack is a projection of cited facts, flags, the screening score, the sanctions-list version, protective markings, legal hold, retention, the rationale, and the acknowledgements a person must set. That projection is stored in process memory with its SHA-256. The hash the caller sends later is compared with the stored copy. A caller who edits the pack and computes a new hash is refused, because the stored copy is unchanged.

`record_reviewer_decision` and `record_mlro_decision` are the only approval steps. Each checks the pinned directory, the role, and that the approver is not the analyst who assembled the pack. Recording a decision does not close an alert and does not submit a report.

Experiment 22 supplies the customer-channel refusal and the injection scan. Its investigation function is not called. Experiment 16 returns missing evidence identifiers. Experiment 10 returns a Travel Rule category. Experiment 08 proposes redactions, which this pack then masks again. None of those calls is described as anonymisation.

![The reviewer and the nominated officer decide. Closing, reporting, freezing and contacting the customer are not tools.](architecture_diagram.png)

The diagram is `docs/architecture_diagram.png`, drawn by `docs/generate_diagram.py`.
