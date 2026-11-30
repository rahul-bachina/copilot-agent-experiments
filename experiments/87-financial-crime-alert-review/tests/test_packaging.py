"""Packaging checks: the manifest, the skill frontmatter, and the tool schemas."""

import json
from pathlib import Path

import yaml
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


def test_permissions_file_matches_the_manifest_and_the_schema():
    manifest = (ROOT / "agent-manifest.yaml").read_bytes()
    permissions = (ROOT / "permissions.yaml").read_bytes()
    assert manifest == permissions
    schema = json.loads((REPO / "schemas" / "agent-manifest.schema.json").read_text())
    document = yaml.safe_load(manifest)
    errors = list(Draft7Validator(schema).iter_errors(document))
    assert errors == []
    assert document["autonomy"]["level"] == "A1"
    for name in ("approve_reject", "regulated_decision", "production_record_change", "external_send", "spend_transact"):
        assert document["high_risk_actions"][name]["enabled"] is False
    assert document["tools"]["writes"]["enabled"] is False
    assert document["tools"]["sends"]["enabled"] is False
    tool_names = [item["tool"] for item in document["tools"]["allowed"]]
    assert "export_pack" not in tool_names
    assert "submit_sar" not in tool_names


def test_skill_descriptions_are_single_lines_and_say_when_to_use():
    for path in (ROOT / "skills").glob("*/SKILL.md"):
        text = path.read_text(encoding="utf-8")
        frontmatter = text.split("---", 2)[1]
        description = [line for line in frontmatter.splitlines() if line.startswith("description:")]
        assert len(description) == 1
        assert "\n" not in description[0]
        assert "when" in description[0].casefold()
        assert "trigger phrase" not in text.casefold()
        assert "routing weight" not in text.casefold()


def test_tool_schemas_reject_unknown_fields_and_have_no_export():
    for path in (ROOT / "schema").glob("*.json"):
        document = json.loads(path.read_text(encoding="utf-8"))
        assert document["additionalProperties"] is False
        assert "export" not in path.name
        blob = json.dumps(document).casefold()
        assert "customer_message" not in blob
