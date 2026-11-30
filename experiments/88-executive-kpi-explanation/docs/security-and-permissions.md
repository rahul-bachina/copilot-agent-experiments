# Security and permissions

The permissions file is `permissions.yaml`. It is the same file as `agent-manifest.yaml`. Writes are off. Sends are off. Autonomy is A0.

## Least privilege

`explain()` reads the pinned fixtures. The tool schema does not accept a glossary, a directory, a fact table, or an approval. Extra keys on a request are stripped and listed under `caller_sources_ignored`. They are not applied.

`confirm_definition()` accepts one item, `definition-confirmation`, from a directory owner or deputy for that metric. The content hash, the explanation id, the definition version, and the definition hash must match the held copy.

## Confirmation binding

The agent stores the projection and its SHA-256. These edits are refused. Tests cover at least these eight:

1. Changing the movement difference.
2. Changing the definition text.
3. Changing the definition version.
4. Editing the package and supplying a new hash. The new id is not stored, so this is rejected as a caller re-hash.
5. Setting an instruction as followed.
6. Clearing the legal hold and the retention labels.
7. Setting `established_cause` to true.
8. Downgrading the marking or changing the owner reference.

A string `"true"` is not an acknowledgement. A confirmation inside the question is not the step.

## Disclosure and personal data

Comment text is not copied. A phone number, an email address, a date of birth, a postal address, and a personal name in a comment do not appear in the explanation.

Small-number suppression uses a threshold of 5. That is this starter's control. The ONS birth-and-death policy, section 4.3, says no method is mandated and describes suppression of very small numbers, usually less than three, plus secondary suppression against differencing. Section 4.4's explorable-dataset example is "less than five". The SRS output-checking guidance of September 2025, which usually requires unweighted counts of 10 including percentages, is not applied. `described_as_anonymised` stays false.

UK GDPR Article 5(1)(a), (c), (d), and (e) were opened on legislation.gov.uk. Article 5(1)(e) refers to Article 84B. Article 84B was not opened. Article 6 was not opened. No lawful basis is asserted. Data Protection Act 2018 section 1(2) says most processing is subject to the UK GDPR.

## Markings, holds, and dates

`OFFICIAL`, `OFFICIAL-SENSITIVE`, and `OFFICIAL SENSITIVE` are read as written. A compound label takes the higher marking. A self-declared clearance in the question is ignored.

A legal hold and every retention label are kept on the result and inside the hash, including when the row's value is withheld.

Dates are UK day-first. `12/12/2024` is unambiguous. `05/06/2026` is ambiguous. `13/13/2026` and `02/13/2026` are impossible and are not read as US dates. A future date, compared with the question date, is flagged. Nothing is coerced to zero.

## Statistics practice

The Code of Practice for Statistics, Edition 2.0, February 2018, was opened as a PDF. Paragraph xii names Trustworthiness, Quality, and Value. The explanation is meant to support T1.4 (impartial presentation), Q1.1 (definitions), Q1.5 (bias and uncertainty), Q1.7 (changes over time), Q2 (sound methods), V3.2 (not materially misleading), and V3.4 (advice on use). A definition change is flagged rather than explained as one movement. A later edition of the Code was not opened.

## Not verified

Entra Agent ID, Conditional Access for agents, Power Platform DLP as a configured policy, Microsoft Foundry prompt shields, Key Vault, Purview, and Application Insights were not opened on 30 November 2026. The Government Security Classifications Policy was not opened. Do not treat this starter as evidence of how those products behave.

## Kill switch

Turn the Copilot Studio agent off, or revoke any optional Foundry credential. This repository has no live credential.
