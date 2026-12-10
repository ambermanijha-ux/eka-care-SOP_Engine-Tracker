"""SOP verdict from accepted edits + rules/severity.yaml (code, not an LLM)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from engine.categories import RULE_CATEGORY

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def _sev():
    return yaml.safe_load(open(ROOT / "rules/severity.yaml"))


def verdict_from_rules(rule_ids: list[str]) -> str:
    rule_ids = [r for r in rule_ids if r and not r.startswith("AUDIO") and r != "DRUG_SPELLING"]
    if not rule_ids:
        return "correct"
    cats = _sev()["categories"]
    for r in rule_ids:
        c = RULE_CATEGORY.get(r, r)
        if cats.get(c, {}).get("severity") == "major":
            return "major"
    return "minor"


def verdict(edits: list[dict]) -> str:
    return verdict_from_rules([e.get("rule_id", "") for e in edits])
