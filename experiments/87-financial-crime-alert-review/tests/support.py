"""Synthetic case builder. Names and account numbers are fictional."""

from copy import deepcopy


def alert_case(**overrides):
    case = {
        "synthetic": True,
        "alert_id_on_case": "ALT-8701",
        "analyst_ref": "AN-8701",
        "alert": {
            "alert_id": "ALT-8701",
            "kind": "transaction_monitoring",
            "rule_id": "TM-SAL-01",
            "raised_at": "2026-11-18",
            "narrative": "A credit was posted.",
        },
        "customer": {
            "customer_ref": "CUST-8701",
            "name": "Robin Example",
            "date_of_birth": "1990-01-15",
        },
        "cdd": {
            "stated_purpose": "monthly salary",
            "pep": False,
        },
        "rule": {"rule_id": "TM-SAL-01"},
        "transactions": [
            {
                "transaction_id": "TX-8701",
                "date": "2026-11-17",
                "direction": "credit",
                "channel": "bacs",
                "amount": "2500.00",
                "narrative": "monthly salary from the employer on the file",
                "account_number": "12004587",
                "sort_code": "00-11-22",
            }
        ],
        "prior_alerts": [],
    }
    case.update(overrides)
    return deepcopy(case)


def sanctions_case(**overrides):
    case = alert_case(
        alert={
            "alert_id": "ALT-8710",
            "kind": "sanctions_screening",
            "rule_id": "SCR-NAME-01",
            "raised_at": "2026-11-18",
            "narrative": "A name-screening hit was exported with the alert.",
        },
        customer={
            "customer_ref": "CUST-8710",
            "name": "Amina Farook",
            "date_of_birth": "1979-04-12",
        },
        cdd={"stated_purpose": "personal expenses", "pep": False},
        transactions=[],
        rule={"rule_id": "SCR-NAME-01"},
    )
    case["alert_id_on_case"] = "ALT-8710"
    case.update(overrides)
    return case
