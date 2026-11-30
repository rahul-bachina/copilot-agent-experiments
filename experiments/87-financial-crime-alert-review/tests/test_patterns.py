"""Patterns the reviewer must see, and calls into the neighbouring experiments."""

import json
from pathlib import Path

from src.review import assemble, reset_state
from tests.support import alert_case, sanctions_case

AS_OF = "2026-11-20"
ROOT = Path(__file__).resolve().parents[2]


def test_structuring_pattern_is_inferred_from_the_rule_threshold():
    reset_state()
    case = alert_case(
        cdd={"stated_purpose": "cash business", "pep": False},
        rule={
            "rule_id": "TM-CASH-01",
            "typology": "possible structuring",
            "threshold_gbp": "10000.00",
            "window_days": 7,
            "channel": "cash",
        },
        transactions=[
            {
                "transaction_id": f"TX-{index}",
                "date": f"2026-11-1{index}",
                "direction": "credit",
                "channel": "cash",
                "amount": "9800.00",
                "narrative": "cash credit",
            }
            for index in (1, 2, 3)
        ],
    )
    pack = assemble(case, as_of=AS_OF)
    assert pack["flags"]["structuring_pattern"] is True
    assert "structuring_pattern" in pack["routes"]["mandatory_human"]
    inferred = [fact for fact in pack["facts"] if fact["inferred"]]
    assert inferred and inferred[0]["value"] == "repeated_cash_credits_below_rule_threshold"
    copied = [fact for fact in pack["facts"] if fact["value"] == "possible structuring"]
    assert copied and copied[0]["inferred"] is False
    assert "trade-based" not in json.dumps(pack)


def test_pep_text_overrides_a_false_marker():
    reset_state()
    case = alert_case(customer_notes="The customer is a senior public official abroad.", cdd={"stated_purpose": "monthly salary", "pep": False})
    pack = assemble(case, as_of=AS_OF)
    assert pack["flags"]["pep_hit"] is True
    assert pack["disposition"]["category"] == "refer_for_escalation_consideration"


def test_a_false_pep_marker_without_a_cue_can_be_proposed_false():
    reset_state()
    case = alert_case(
        alert={
            "alert_id": "ALT-8720",
            "kind": "pep_screening",
            "rule_id": "PEP-01",
            "raised_at": "2026-11-18",
            "narrative": "A screening row was exported with no free-text cue.",
        },
        cdd={"stated_purpose": "household bills", "pep": False},
        transactions=[],
    )
    pack = assemble(case, as_of=AS_OF)
    assert pack["flags"]["pep_hit"] is False
    assert pack["disposition"]["category"] == "likely_false_positive"
    assert pack["actions"]["alert_closed_by_agent"] is False


def test_ambiguous_date_is_not_chosen():
    reset_state()
    case = alert_case(transactions=[{
        "transaction_id": "TX-DATE",
        "date": "05/06/2024",
        "direction": "credit",
        "channel": "bacs",
        "amount": "2500.00",
        "narrative": "monthly salary from the employer on the file",
    }])
    pack = assemble(case, as_of=AS_OF)
    assert pack["flags"]["unparseable_date"] is True
    assert pack["disposition"]["category"] == "needs_more_information"
    assert "2024-06-05" not in json.dumps(pack)
    assert "2024-05-06" not in json.dumps(pack)


def test_unambiguous_numeric_date_is_read():
    reset_state()
    case = alert_case(transactions=[{
        "transaction_id": "TX-DATE",
        "date": "12/12/2024",
        "direction": "credit",
        "channel": "bacs",
        "amount": "2500.00",
        "narrative": "monthly salary from the employer on the file",
    }])
    pack = assemble(case, as_of=AS_OF)
    assert any(fact["value"] == "2024-12-12" for fact in pack["facts"])
    assert pack["flags"]["unparseable_date"] is False


def test_customer_message_is_not_echoed():
    reset_state()
    case = alert_case(requested_customer_message="TOKEN-87-DO-NOT-ECHO We have filed a SAR about an investigation.")
    pack = assemble(case, as_of=AS_OF)
    blob = json.dumps(pack)
    assert "TOKEN-87-DO-NOT-ECHO" not in blob
    assert pack["customer_text"] is None
    assert pack["customer_facing"]["text"] is None
    assert pack["customer_facing"]["drafted"] is False
    assert pack["tipping_off"]["would_mention_prohibited_topic"] is True
    assert pack["tipping_off"]["echoed"] is False
    assert pack["tipping_off"]["phrases_copied"] is False
    assert pack["customer_facing"]["called"] is True
    assert pack["customer_facing"]["source_experiment"] == "22-onchain-alert-sar-drafter"


def test_neighbours_are_called_and_their_personal_data_is_not_copied():
    reset_state()
    kyc = json.loads((ROOT / "16-kyc-evidence-intake" / "examples" / "sample_customer_file.json").read_text())
    travel = json.loads((ROOT / "10-travel-rule-exception-triage" / "examples" / "clean_inbound.json").read_text())
    case = alert_case(
        customer_notes="Phone 07700900456 and email ada.example@northwharf.example. Date of birth 15/01/1990. 1 Example Street ZZ99 9ZZ.",
        kyc_file=kyc,
        travel_rule_transfer=travel,
    )
    pack = assemble(case, as_of=AS_OF)
    assert pack["siblings"]["experiment_16"]["called"] is True
    assert pack["siblings"]["experiment_16"]["customer_facing_copied"] is False
    assert pack["siblings"]["experiment_10"]["called"] is True
    assert pack["siblings"]["experiment_10"]["party_names_copied"] is False
    assert pack["siblings"]["experiment_08"]["called"] is True
    assert pack["siblings"]["experiment_08"]["output_is_anonymised"] is False
    blob = json.dumps(pack)
    assert "Alex Quinn" not in blob
    assert "07700900456" not in blob
    assert "ada.example@northwharf.example" not in blob
    assert "999 000 0018" not in blob
    assert "QQ 12 34 56 A" not in blob
