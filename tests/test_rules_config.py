from pathlib import Path

import yaml

RULES_PATH = Path(__file__).resolve().parents[1] / "config" / "rules.yaml"
REQUIRED_KEYS = {"id", "table", "dimension", "severity", "sql"}


def load_rules():
    with open(RULES_PATH, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data["rules"] if isinstance(data, dict) else data


def test_every_rule_has_required_keys():
    for rule in load_rules():
        missing = REQUIRED_KEYS - rule.keys()
        assert not missing, f"{rule.get('id')} is missing {missing}"


def test_rule_ids_are_unique():
    ids = [r["id"] for r in load_rules()]
    assert len(ids) == len(set(ids))


def test_severity_is_fail_or_warn():
    for rule in load_rules():
        assert rule["severity"] in {"fail", "warn"}, rule["id"]
