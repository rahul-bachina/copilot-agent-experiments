"""Sources opened on 30 November 2026. The core does not download them.

legislation.gov.uk warns that revised legislation on the site may not be
fully up to date. The in-force banners below are the banners on the pages
that were opened. They are not a statement that nothing has changed since.
"""

from __future__ import annotations

from datetime import date

OPENED_ON = "2026-11-30"
STALE_AFTER_DAYS = 30

SOURCES = (
    {
        "id": "poca-330",
        "title": "Proceeds of Crime Act 2002, section 330",
        "url": "https://www.legislation.gov.uk/ukpga/2002/29/section/330",
        "opened": True,
        "in_force_banner": "on or before 27 November 2026",
        "used_for": (
            "Failure to disclose in the regulated sector. The conditions include "
            "knowledge or suspicion, or reasonable grounds for knowing or suspecting, "
            "that another person is engaged in money laundering, where the information "
            "came in the course of a business in the regulated sector. The required "
            "disclosure goes to a nominated officer, or to a person authorised for "
            "that Part by the Director General of the National Crime Agency, as soon "
            "as is practicable. This starter does not decide that the conditions are met."
        ),
    },
    {
        "id": "poca-331",
        "title": "Proceeds of Crime Act 2002, section 331",
        "url": "https://www.legislation.gov.uk/ukpga/2002/29/section/331",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Failure to disclose by a nominated officer in the regulated sector, "
            "where the information came in consequence of a disclosure under section 330. "
            "The onward disclosure is to a person authorised by the Director General of "
            "the National Crime Agency. This starter does not make that disclosure."
        ),
    },
    {
        "id": "poca-332",
        "title": "Proceeds of Crime Act 2002, section 332",
        "url": "https://www.legislation.gov.uk/ukpga/2002/29/section/332",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Failure to disclose by a nominated officer who received a disclosure "
            "under section 337 or 338. The first condition on the page is knowledge "
            "or suspicion, without the reasonable-grounds limb used in section 330. "
            "This starter does not apply section 332 and does not decide it."
        ),
    },
    {
        "id": "poca-333a",
        "title": "Proceeds of Crime Act 2002, section 333A",
        "url": "https://www.legislation.gov.uk/ukpga/2002/29/section/333A",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Tipping off in the regulated sector. Subsection (1) covers disclosing "
            "that a disclosure under that Part has been made, where that is likely "
            "to prejudice an investigation. Subsection (3) covers disclosing that an "
            "investigation is being contemplated or is being carried out, where that "
            "is likely to prejudice the investigation. The agent does not decide the "
            "likelihood. It drafts no customer text. Subsections (5) names sections "
            "333B, 333C, and 333D. Those sections were not opened and are not applied."
        ),
    },
    {
        "id": "mlr-18",
        "title": "Money Laundering Regulations 2017, regulation 18",
        "url": "https://www.legislation.gov.uk/uksi/2017/692/regulation/18",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "A relevant person must take appropriate steps to identify and assess "
            "the risks of money laundering and terrorist financing to which its "
            "business is subject. This pack is not that risk assessment."
        ),
    },
    {
        "id": "mlr-19",
        "title": "Money Laundering Regulations 2017, regulation 19",
        "url": "https://www.legislation.gov.uk/uksi/2017/692/regulation/19",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Policies, controls and procedures. Regulation 19(4)(a) includes "
            "scrutiny of a transaction that is unusually complex or unusually large, "
            "an unusual pattern, or a transaction with no apparent economic or legal "
            "purpose. Regulation 19(4)(d) requires anyone who knows or suspects, or "
            "has reasonable grounds, to comply with Part 3 of the Terrorism Act 2000 "
            "or Part 7 of the Proceeds of Crime Act 2002. Part 3 of the Terrorism Act "
            "was not opened."
        ),
    },
    {
        "id": "mlr-21",
        "title": "Money Laundering Regulations 2017, regulation 21",
        "url": "https://www.legislation.gov.uk/uksi/2017/692/regulation/21",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Regulation 21(3) requires a nominated officer. Regulation 21(5) says "
            "that where a disclosure is made to that officer, the officer must "
            "consider it in the light of any relevant information available to the "
            "relevant person and determine whether it gives rise to knowledge or "
            "suspicion or reasonable grounds for knowledge or suspicion. The "
            "determination is the officer's. The agent records a decision only "
            "through the separate approval step, and it does not submit a report."
        ),
    },
    {
        "id": "mlr-28",
        "title": "Money Laundering Regulations 2017, regulation 28",
        "url": "https://www.legislation.gov.uk/uksi/2017/692/regulation/28",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Customer due diligence measures, including regulation 28(11) ongoing "
            "monitoring. Regulation 28(15) says due diligence under paragraph (2) "
            "or (10) need not continue where a required disclosure has been made "
            "under the Terrorism Act 2000 or the Proceeds of Crime Act 2002 and "
            "continuing would result in an offence under section 21D or section 333A. "
            "This agent does not contact the customer."
        ),
    },
    {
        "id": "mlr-33",
        "title": "Money Laundering Regulations 2017, regulation 33",
        "url": "https://www.legislation.gov.uk/uksi/2017/692/regulation/33",
        "opened": True,
        "in_force_banner": "on or before 26 November 2026",
        "used_for": (
            "Enhanced due diligence. Regulation 33(1)(d) covers a PEP, or a family "
            "member or known close associate of a PEP, in accordance with regulation 35. "
            "Regulation 35 was not opened. Regulation 33(1)(f) covers a transaction "
            "that is unusually complex or unusually large, an unusual pattern, or a "
            "transaction with no apparent economic or legal purpose. A PEP cue is "
            "routed to a person. It is not a finding that regulation 33 applies."
        ),
    },
    {
        "id": "samla-1",
        "title": "Sanctions and Anti-Money Laundering Act 2018, section 1",
        "url": "https://www.legislation.gov.uk/ukpga/2018/13/section/1",
        "opened": True,
        "in_force_banner": "No outstanding-effects banner of the POCA kind was on the page. The page said there are currently no known outstanding effects for section 1.",
        "used_for": (
            "An appropriate Minister may make sanctions regulations for the purposes "
            "in section 1. Section 1(5)(a) says those regulations may impose financial "
            "sanctions, and it points to section 3. Section 3 was not opened. This "
            "starter does not say what a financial sanction requires beyond that "
            "cross-reference, and it does not freeze or block an account."
        ),
    },
    {
        "id": "ofsi-publication",
        "title": "OFSI, Financial sanctions general guidance (publication page)",
        "url": "https://www.gov.uk/government/publications/financial-sanctions-general-guidance",
        "opened": True,
        "in_force_banner": "Publication page last updated 12 May 2026. The HTML guidance itself was not opened.",
        "used_for": (
            "The 28 January 2026 update on that page says it was updated to reflect "
            "the closure of the OFSI Consolidated List on 28 January 2026, and that "
            "the UK Sanctions List is now the only source for all UK sanctions "
            "designations. No section number from the guidance HTML is quoted. "
            "The pinned list in this folder is synthetic. It is not the UK Sanctions List."
        ),
    },
    {
        "id": "jmlsg-current",
        "title": "JMLSG current guidance landing page",
        "url": "https://www.jmlsg.org.uk/guidance/current-guidance/",
        "opened": True,
        "in_force_banner": "Part I and Part II PDFs were not opened. Part III was described on the page as under review.",
        "used_for": (
            "The page says the guidance sets out what is expected of firms and their "
            "staff in relation to the prevention of money laundering and terrorist "
            "financing, and that it allows discretion in how the requirements are "
            "applied. No paragraph number is quoted. A paragraph-level JMLSG claim "
            "would be unverified."
        ),
    },
    {
        "id": "fca-fcg-3-2",
        "title": "FCA Handbook, FCG 3.2 Themes",
        "url": "https://www.handbook.fca.org.uk/handbook/FCG/3/2.html",
        "opened": True,
        "in_force_banner": "FCG 3.2.5A on the page is marked 29/11/2024. The page was opened on 30 November 2026.",
        "used_for": (
            "FCG 3.2.5A says many large institutions have used transaction monitoring "
            "systems that flag fund movements that exceed rule-driven thresholds for "
            "human scrutiny. The liaison-with-law-enforcement passage says firms must "
            "have a nominated officer, and that the nominated officer has a legal "
            "obligation to report knowledge or suspicions of money laundering to the "
            "NCA through a suspicious activity report. Historical case studies on the "
            "same page were not used."
        ),
    },
    {
        "id": "copilot-harnesses",
        "title": "Harnesses in Copilot Studio",
        "url": "https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview",
        "opened": True,
        "in_force_banner": "Opened 30 November 2026. No last-updated date was in the text retrieved.",
        "used_for": (
            "The page names three harnesses: Microsoft Copilot harness, Customer "
            "Conversation harness, and standard harness. It did not use the words "
            "GitHub Copilot harness. It did not say that a harness is not the GitHub "
            "Copilot service. That sentence is unverified. The Microsoft Copilot "
            "harness section says agents and workflows on it use Copilot Credits. "
            "No price was stated. The linked billing and licensing articles were not opened."
        ),
    },
)

NOT_OPENED = (
    "Proceeds of Crime Act 2002, sections 333B, 333C, 333D, 335, 336, 337, 338, and 339",
    "Terrorism Act 2000, Part 3, and section 21D",
    "Money Laundering Regulations 2017, regulation 35 (PEP measures)",
    "Sanctions and Anti-Money Laundering Act 2018, section 3",
    "The HTML body of the OFSI financial sanctions general guidance",
    "JMLSG Part I and Part II PDFs",
    "The UK Sanctions List itself",
    "UKFIU guidance on submitting a SAR",
    "A Microsoft Sentinel product page",
    "A Microsoft Foundry product page",
    "The Copilot Studio billing and standard-harness licensing articles linked from the harness overview",
)


def source_rows(as_of: date, stale_after_days: int) -> list[dict]:
    opened = date.fromisoformat(OPENED_ON)
    age = (as_of - opened).days
    stale = age > stale_after_days
    rows = []
    for source in SOURCES:
        rows.append(
            {
                "id": source["id"],
                "title": source["title"],
                "url": source["url"],
                "opened": True,
                "opened_on": OPENED_ON,
                "age_days": age,
                "stale": stale,
                "applied_as_a_decision": False,
            }
        )
    return rows
