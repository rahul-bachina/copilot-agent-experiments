"""Malformed money and counts are flagged. They are not stored as zero."""

from src.values import local_pence, parse_count, parse_percent


def test_malformed_currency_is_not_zero():
    parsed = local_pence("£1,25.00")
    assert parsed["status"] == "malformed"
    assert parsed["value"] is None
    assert parsed["coerced"] is False


def test_grouped_currency_parses_to_pence():
    assert local_pence("1,250.00")["value"] == 125000
    assert local_pence("2,000.00")["value"] == 200000
    assert local_pence("£3000.00")["value"] == 300000


def test_blank_count_is_missing_and_recorded_zero_is_zero():
    missing = parse_count("")
    assert missing["status"] == "missing"
    assert missing["value"] is None
    recorded = parse_count("0")
    assert recorded["status"] == "ok"
    assert recorded["value"] == 0


def test_bad_count_and_percent_are_not_coerced():
    assert parse_count("1,25")["status"] == "malformed"
    assert parse_count("-3")["status"] == "out_of_range"
    assert parse_count("-3")["value"] is None
    assert parse_percent("140")["status"] == "out_of_range"
    assert parse_percent("140")["value"] is None
    assert parse_percent("87.5")["status"] == "ok"
