# Security and permissions

Autonomy is A0. The agent prepares a brief. It does not take an action on the meeting.

## What is read

`confirm_scope()` reads the pinned directory and whether the meeting is visible to that user. It does not read the subject or the body.

`prepare_brief()` then reads items linked to that meeting, and only from sources named in the stored confirmation. An item is withheld, without its body, when:

- the source was not permitted
- the user is not on the item's access list
- the metadata label is unreadable
- the Government Security Classifications marking or the commercial label is above the directory ceiling
- a file's topics do not overlap the meeting, or the meeting topics were not read

The body is read only after those checks. The text is scanned again. A higher marking in the text, including a SECRET cover page and the forms OFFICIAL SENSITIVE, OFFICIAL-SENSITIVE, and OFFICIAL–SENSITIVE, withholds the body. The legal hold and the retention labels from that text are kept on the withheld row.

A directory, a schedule, or a clearance in the request is not used. A difference from the pinned directory is flagged.

## What is not a tool

Send, accept, decline, reschedule, calendar write, file write, and chat post raise `BriefForbidden`. `tools.writes.enabled` and `tools.sends.enabled` are false. The same flags stay false after `acknowledge_brief()`.

## The two human steps

1. The signed-in user confirms the meeting, the source list, and the question date. `pins_seen` has to be the boolean true. The user id has to match the pinned directory, and a supplied role has to match that row. The meeting has to be visible. The confirmation id is the hash of that scope.
2. The same user acknowledges the agent-held brief. Every required acknowledgement has to be the boolean true, and the content hash has to be the hash the core stored. A new hash of an edited brief is refused. A sentence inside an email is not this step.

## Personal data

Excerpts mask phones, emails, dates of birth, postal addresses, third-party names, account numbers, and sort codes. Experiment 08 `propose()` is called with `reversible` false. Matched values are not stored. The output is not described as anonymised. A count of people below 5, and a percentage in the same sentence, is replaced. The number is not copied into another field. Five is a starter threshold. The ICO anonymisation guidance was not opened.

## Markings

Paragraph 5 of the Government Security Classifications policy, opened on 30 November 2026, names three tiers: OFFICIAL, SECRET, and TOP SECRET. Paragraph 25 says -SENSITIVE is a marking on OFFICIAL, with the example OFFICIAL-SENSITIVE, and that it is not described there as a fourth tier. This starter still treats OFFICIAL-SENSITIVE as stricter than OFFICIAL when deciding what to withhold, so the marking is not dropped. That is a starter control.

Confidential, Confidential – HR, and Highly Confidential are labels on the synthetic tenant. They are not those three tiers.

## Unverified product controls

Entra Agent ID, Conditional Access for agents, Power Platform DLP as a configured policy, Microsoft Foundry prompt shields, Key Vault, Purview, and Application Insights were not opened on 30 November 2026. Do not treat them as configured by this folder.

UK GDPR Article 5(1)(c), Article 5(1)(f), and Article 25 were opened and are quoted in `src/sources.py`. Article 6 was not opened. No lawful basis is asserted. The quotes are not a finding that a controller has complied.
