"""The ruleset document ("Pulse LLM Check", client ruleset of 8 Dec 2026) and the rule metadata parsed from it.

The document is the single source of truth: rule ids, titles, "flag when" text and severities come from its
tables; the LLM tier uses the whole document as its system prompt.
"""
from __future__ import annotations

import hashlib
import re
from functools import lru_cache
from pathlib import Path

DOC_PATH = Path(__file__).resolve().parent / "Pulse_LLM_Check.md"

# Display category per rule (the doc's example wording) and, for Check rules, the tracker issue kind.
CATEGORY = {
    **{f"C{i}": "Capitalisation" for i in range(1, 13)},
    **{f"P{i}": "Punctuation" for i in range(1, 9)}, "P1": "Filler punctuation", "P2": "Filler punctuation",
    **{f"S{i}": "Spelling" for i in range(1, 8)},
    **{f"D{i}": "Double representation" for i in range(1, 19)},
    "D12": "Number format", "D13": "Number format", "D14": "Number format", "D16": "Number format",
    "D17": "Symbols", "D18": "Specialty format",
    "F1": "Filler", "F2": "Filler", "F3": "Filler", "F4": "Filler", "F5": "Filler",
    "W1": "Spacing", "W2": "Spacing", "W3": "Joined words", "W4": "Joined words", "W5": "Joined words",
    "W6": "Double representation", "W7": "Script", "W8": "Script", "T1": "Tags", "T2": "Spelling",
    "X1": "File status",
}
CHECK_KIND = {"P4": "listen", "P5": "listen", "P8": "listen", "F4": "listen", "S5": "listen", "S6": "flag"}


@lru_cache(maxsize=1)
def doc_text() -> str:
    return DOC_PATH.read_text(encoding="utf-8")


def doc_hash() -> str:
    return hashlib.sha256(doc_text().encode()).hexdigest()[:10]


@lru_cache(maxsize=1)
def rules() -> dict[str, dict]:
    """rule id -> {title, flag_when, example, severity ('major'|'minor'|'check'), category}"""
    out: dict[str, dict] = {}
    for m in re.finditer(r"^\| ([A-Z]\d+) \| (.*)\|$", doc_text(), re.M):
        cells = [c.strip() for c in m.group(2).split(" | ")]
        if len(cells) < 4:
            continue
        title, flag_when, example, sev = cells[0], cells[1], cells[2], cells[-1]
        s = sev.lower()
        severity = "check" if s.startswith("check") else "major" if s.startswith("major") else "minor"
        out[m.group(1)] = {"title": re.sub(r"\*\*.*?\*\*", "", title).strip(), "flag_when": flag_when,
                           "example": example, "severity": severity, "category": CATEGORY.get(m.group(1), "Other")}
    out["X1"] = {"title": "File status", "flag_when": "Reject/Deferred file has text", "example": "",
                 "severity": "major", "category": "File status"}
    return out


def rule_text(rule: str) -> str | None:
    r = rules().get(rule)
    return f"{rule} {r['title']}: {r['flag_when']}" if r else None
