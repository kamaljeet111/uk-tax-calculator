"""Loads the tax rules from the rules folder."""
import json
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"
DEFAULT_RULES_FILE = "rules_2025_26.json"


def load_rules(filename=DEFAULT_RULES_FILE):
    with open(RULES_DIR / filename, encoding="utf-8") as f:
        return json.load(f)
