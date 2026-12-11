"""validate_sigma.py - minimal Sigma sanity check. Usage: python validate_sigma.py rule.yml"""
import sys

import yaml  # pip install pyyaml

REQUIRED = ("title", "logsource", "detection")
LEVELS = {"informational", "low", "medium", "high", "critical"}


def validate(rule: dict) -> list[str]:
    """Return a list of problems; an empty list means the rule passes."""
    errors = [f"missing field: {key}" for key in REQUIRED if key not in rule]
    detection = rule.get("detection") or {}
    if "condition" not in detection:
        errors.append("detection.condition is missing")
    if rule.get("level") not in LEVELS:
        errors.append("level must be one of: " + ", ".join(sorted(LEVELS)))
    return errors


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as handle:
        problems = validate(yaml.safe_load(handle) or {})
    print("\n".join(problems) or "OK: rule passes basic checks")
    sys.exit(1 if problems else 0)
