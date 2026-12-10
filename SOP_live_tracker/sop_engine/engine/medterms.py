"""Medical-term casing from rules/medical_terms.yaml (deterministic, longest match first).

find_casing_issues(text) -> list of {rule_id, before, after, char_start, term, category}
  * CAPS_MEDICAL: a dictionary term written in another casing -> dictionary casing
  * LOWER_NON_MEDICAL: a keep-lowercase word capitalised mid-sentence and not inside a dictionary term
Never touches bracket pairs / braces, <is>, sentence starts (lower-casing), or all-caps acronyms."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
_PROT = re.compile(r"\[[^\[\]]*\]\{[^{}]*\}|\{[^{}]*\}|\[[^\[\]]*\]|<[^<>]+>")


@lru_cache(maxsize=1)
def _dict():
    d = yaml.safe_load(open(ROOT / "rules/medical_terms.yaml"))
    cap = {}
    for cat, items in d["capitalise"].items():
        for it in items:
            cap[it["t"].casefold()] = (it["t"], cat)
    low = {}
    for cat, items in d["keep_lowercase"].items():
        for it in items:
            low[it["t"].casefold()] = cat
    qc = {x["term"].casefold() for x in d.get("needs_qc", [])}
    terms = sorted(cap, key=len, reverse=True)
    rx = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(t) for t in terms) + r")(?![A-Za-z0-9])", re.I)
    lrx = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(t) for t in sorted(low, key=len, reverse=True))
                     + r")(?![A-Za-z0-9])", re.I)
    return cap, low, qc, rx, lrx


def _sentence_start(text: str, pos: int) -> bool:
    pre = text[:pos].rstrip()
    return not pre or pre[-1] in ".?!"


def find_casing_issues(text: str, include_qc: bool = True, lowercase: bool = True) -> list[dict]:
    cap, low, qc, rx, lrx = _dict()
    prot = [m.span() for m in _PROT.finditer(text)]
    inside = lambda a, b: any(s < b and a < e for s, e in prot)  # noqa: E731
    out, covered = [], []
    for m in rx.finditer(text):
        a, b = m.span()
        if inside(a, b):
            continue
        covered.append((a, b))
        got = m.group(0)
        want, cat = cap[got.casefold()]
        if got == want or (not include_qc and got.casefold() in qc):
            continue
        if got.isupper() and len(got) > 1:  # typed in capitals: leave
            continue
        # only raise case (never lower an existing capital inside a term, e.g. 'HbA1c' vs 'Hba1c' is left)
        if any(g.isupper() and not w.isupper() for g, w in zip(got, want)):
            continue
        out.append({"rule_id": "CAPS_MEDICAL", "before": got, "after": want, "char_start": a, "term": want,
                    "category": cat})
    if lowercase:
        for m in lrx.finditer(text):
            a, b = m.span()
            got = m.group(0)
            if inside(a, b) or any(s <= a and b <= e for s, e in covered) or got == got.lower():
                continue
            if _sentence_start(text, a) or got.isupper():
                continue
            out.append({"rule_id": "LOWER_NON_MEDICAL", "before": got, "after": got.lower(), "char_start": a,
                        "term": got.lower(), "category": low[got.casefold()]})
    return sorted(out, key=lambda e: e["char_start"])


def apply_casing(text: str, **kw) -> tuple[str, list[dict]]:
    edits = find_casing_issues(text, **kw)
    for e in sorted(edits, key=lambda e: -e["char_start"]):
        a = e["char_start"]
        text = text[:a] + e["after"] + text[a + len(e["before"]):]
    return text, edits
