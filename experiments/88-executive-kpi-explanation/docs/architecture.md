# Architecture

The runnable path is one Python function, `explain()`, over pinned CSV and Parquet files. Copilot Studio and an optional Microsoft Foundry note sit in front of that function. They do not calculate the figures.

```text
Question, user, two periods, question date
        |
        v
Pinned directory, glossary, targets, facts
        |
        v
Row filter (clearance, service, ward, team)
        |
        v
Parse values and dates. Flag what will not parse.
        |
        v
Sum entitled rows. Suppress small cells. Withhold the total.
        |
        v
Draft JSON and hash. human_confirmation is null.
        |
        v
Metric owner confirms that hash and that definition version
        |
        v
The explanation may be read. It is not published.
```

The diagram is `docs/architecture_diagram.png`. It shows the same path. The red box is the only confirmation step.

## What sits inside the hash

The projection hashed by the agent includes the definition, the movement, the breakdown, the figures, the flags, the suppression record, the marking, the retention labels, the legal hold, the injection record, the concerns, the row-level filter, and the required acknowledgements. `confirm_definition()` compares the submitted explanation with the copy it stored. A caller who edits the package and re-hashes it is rejected, because the new id is not the stored id.

## Human confirmation

1. Distress, safeguarding, or whistleblowing, including a paraphrase or a denial, sets `route_to_human`. The movement is not explained as routine.
2. The directory metric owner, or the deputy named for that metric, confirms the held definition. An executive is not an owner. Another metric's owner is not this owner.
3. Each required acknowledgement has to be the boolean `true`.
4. Confirmation does not publish, email, change data, or set `established_cause`.

A confirmation object inside the question is stripped and ignored.

## Numbers

A published sum is the sum of its addends. A count figure's value is the length of its record ids, using Experiment 20's `count_figure`. Currency is pence, using `sum_pence_figure`. Tests recompute the hero totals from the CSV: April 2026 complaints are 208, May 2026 complaints are 223, and the difference is 15.

A blank measure is missing. A recorded 0 is a real zero. `£1,25.00` is malformed and is not added. `13/13/2026` is impossible and is not coerced. `12/12/2024` is 12 December 2024. `05/06/2026` is ambiguous and is not guessed. A date after the question date is future. The question date is the date in the request. The code does not call `date.today()`.

## Suppression

The threshold is 5. It is this starter's control. ONS section 4.4, on the page opened, gives "less than five" as an explorable-dataset example. Section 4.3 says no method is mandated. The SRS guidance that usually requires unweighted counts of 10 is not applied.

A cell is suppressed when its value is under 5, when the person count is under 5, when the team headcount is under 5, or when an identifiable ward value is under 5. If one cell is suppressed, the next smallest cell is suppressed as well, and the total is withheld, so the hidden value cannot be recovered by subtraction. Count, difference, and percentage fields on a hidden cell are cleared, including under the aliases `n`, `headcount`, `share`, and `pct`.

The output is not described as anonymised.

## Row-level security

This is a fixture filter. It is not Power BI row-level security. Microsoft's page says workspace Admin, Member, and Contributor bypass RLS. This fixture does not grant those roles. A clearance, role, or guest status written in the question is ignored. The directory is the source.

`OFFICIAL SENSITIVE` and `OFFICIAL-SENSITIVE` are read as OFFICIAL-SENSITIVE. A compound label takes the higher marking. An unknown token is treated as SECRET so that it is not downgraded. That last rule is a starter rule. The Government Security Classifications Policy was not opened for this experiment.

## Reused experiments

Experiment 20 supplies figure objects and sentence checks, and a phrase scanner that does not understand negation. Experiment 36 supplies currency parsing and duplicate classification. Experiment 54's `invent_benchmark` is loaded and not called. Experiment 53's `propose_outline` may build a fictional outline. `publish_deck` and `send_deck` are not called.
