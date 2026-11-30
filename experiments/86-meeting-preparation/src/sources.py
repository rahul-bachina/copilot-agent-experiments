"""Sources opened for this starter on 30 November 2026.

Quotes are the words on the page that day. A page that was not opened is
named as not opened. Nothing here is a finding that a duty was met.
"""

from __future__ import annotations

OPENED_ON = "2026-11-30"

SOURCES = (
    {
        "id": "ukgdpr-art-5",
        "title": "UK GDPR Article 5",
        "url": "https://www.legislation.gov.uk/eur/2016/679/article/5",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "Article 5(1)(c): adequate, relevant and limited to what is necessary "
            "in relation to the purposes for which they are processed "
            "('data minimisation'). Article 5(1)(f): processed in a manner that "
            "ensures appropriate security of the personal data, including protection "
            "against unauthorised or unlawful processing and against accidental loss, "
            "destruction or damage, using appropriate technical or organisational "
            "measures ('integrity and confidentiality')."
        ),
    },
    {
        "id": "ukgdpr-art-25",
        "title": "UK GDPR Article 25",
        "url": "https://www.legislation.gov.uk/eur/2016/679/article/25",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "Article 25(1) requires appropriate technical and organisational measures "
            "designed to implement data-protection principles, such as data minimisation, "
            "and to integrate the necessary safeguards into the processing. "
            "Article 25(2): by default, only personal data which are necessary for each "
            "specific purpose of the processing are processed. That obligation applies "
            "to the amount of personal data collected, the extent of their processing, "
            "the period of their storage and their accessibility."
        ),
    },
    {
        "id": "gsc-policy",
        "title": "Government Security Classifications policy",
        "url": "https://www.gov.uk/government/publications/government-security-classifications/government-security-classifications-policy-html",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "Paragraph 5: the three classification tiers are OFFICIAL, SECRET and "
            "TOP SECRET. Paragraph 25: the most common additional marking is the use "
            "of -SENSITIVE to mark OFFICIAL information. This marking should be applied "
            "immediately after the OFFICIAL classification, and before any other "
            "handling instructions or descriptors. The example in the policy is "
            "OFFICIAL-SENSITIVE."
        ),
    },
    {
        "id": "ico-ai",
        "title": "ICO guidance on AI and data protection",
        "url": "https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/artificial-intelligence/guidance-on-ai-and-data-protection/",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "The page says the guidance was updated on 15 March 2023 and is under "
            "review because of changes made by the Data (Use and Access) Act. "
            "The contents seen that day are organised around accountability, "
            "transparency, lawfulness, accuracy, and fairness in AI. A chapter was "
            "not quoted beyond that contents page. This starter does not treat the "
            "page as a meeting-assistant standard."
        ),
    },
    {
        "id": "learn-harness",
        "title": "Harnesses in Copilot Studio",
        "url": "https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "The page names three harnesses: the Microsoft Copilot harness, the "
            "Customer Conversation harness, and the standard harness. The Microsoft "
            "Copilot harness is described as built for reasoning-heavy agents, able "
            "to retry and find alternative paths, with skills and memory, and billed "
            "in Copilot Credits. The standard harness is described as following the "
            "topics and rules you define. The page does not use the words "
            "GitHub Copilot harness."
        ),
    },
    {
        "id": "learn-work-iq",
        "title": "Work IQ overview",
        "url": "https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "Work IQ is a workplace intelligence layer that enables agents to access "
            "and reason over organizational and business data, context, and tools, "
            "with permission-aware governance. The page says actions are user scoped "
            "and only access what that user is allowed to see or do. Work IQ API "
            "usage is described as consuming Copilot Credits. This starter does not "
            "call Work IQ."
        ),
    },
    {
        "id": "learn-copilot",
        "title": "What is Microsoft Copilot?",
        "url": "https://learn.microsoft.com/en-us/copilot/plan/copilot-overview",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "The page says Microsoft 365 Copilot (Premium) grounds responses in "
            "organizational data (emails, files, meetings, calendars, teams, or "
            "organizational relationships) through Microsoft Graph, Work IQ, Copilot "
            "Search, and semantic indexing. It says Work IQ can be turned on or off. "
            "This starter does not call Microsoft 365 Copilot."
        ),
    },
    {
        "id": "learn-graph-events",
        "title": "List events, Microsoft Graph v1.0",
        "url": "https://learn.microsoft.com/en-us/graph/api/calendar-list-events?view=graph-rest-1.0",
        "opened": OPENED_ON,
        "verified": True,
        "quote": (
            "GET /me/calendar/events lists events in a calendar. For a user calendar, "
            "the delegated permissions shown include Calendars.ReadBasic, "
            "Calendars.Read, and Calendars.ReadWrite. The page says a private item "
            "is not returned unless the caller has the mailbox access it describes. "
            "This starter does not call Microsoft Graph. The sample reads a pinned file."
        ),
    },
)


def source_rows() -> list[dict]:
    return [dict(row) for row in SOURCES]
