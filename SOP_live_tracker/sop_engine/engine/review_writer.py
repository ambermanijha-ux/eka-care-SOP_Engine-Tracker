"""Accepted edits -> reviewer-style comment lines (code, not an LLM).
Format: "<Category> - <after snippet>", one line per (category, snippet); drug flags become
"flag - <drug> (verify on 1mg/Apollo/Netmeds)"."""
from __future__ import annotations

from engine.categories import RULE_CATEGORY


def _snippet(text: str, e: dict, width: int = 18) -> str:
    a = e.get("after", "")
    pos = e.get("char_start")
    if isinstance(pos, int) and 0 <= pos <= len(text) and a.strip() and len(a.strip()) >= 3:
        return a.strip()
    # short edits (punctuation/space): show a little context from the final text
    if isinstance(pos, int) and 0 <= pos <= len(text):
        lo = max(0, pos - width)
        hi = min(len(text), pos + len(a) + width)
        lo = text.rfind(" ", 0, lo) + 1 if text.rfind(" ", 0, lo) >= 0 else lo
        hi_sp = text.find(" ", hi)
        hi = hi_sp if hi_sp != -1 else len(text)
        return text[lo:hi].strip()
    return a.strip()


def write_review(final_text: str, edits: list[dict], flags: list[dict] | None = None) -> list[str]:
    lines, seen = [], set()
    for e in edits:
        cat = RULE_CATEGORY.get(e.get("rule_id", ""), e.get("rule_id", ""))
        sn = _snippet(final_text, e)
        key = (cat, sn)
        if key in seen or not sn:
            continue
        seen.add(key)
        lines.append(f"{cat} - {sn}")
    for f in flags or []:
        d = f.get("drug") or f.get("span") or ""
        if d:
            lines.append(f"flag - {d} (verify on 1mg/Apollo/Netmeds)")
    return lines
