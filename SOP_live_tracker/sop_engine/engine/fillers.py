"""Filler handling driven by rules/filler_lexicon.json (the lexicon annotators also see on the platform).

Policy (config.yaml -> fillers):
  * variant -> canonical mappings WITHOUT a condition whose source is in `apply_sources`
    (default SOP, QC_SHEET) are applied as code edits (rule FILLER_ALLOWED_SET)
  * mappings from `suggest_sources` (default PROPOSED), and every conditional mapping
    (eh, हम, అ, ...), are returned as advisory suggestions only
  * `ah` is NOT handled here: it stays with FILLER_AH_EH (Gujarati -> uh in code, Telugu advisory)
    until QC answers decision-sheet Q1.1
  * SOP exam-sound elongations collapse in code (aaaa -> aa, ohhh -> oh, ఆఆఆ -> ఆ); rule EXAM_SOUNDS
Safety: whole tokens only; never inside [..]{..}, {..}, <..>; `mm`/`hm` after a number or number word is a
unit (millimetre) and is never mapped; `uhuh` is never collapsed; canonical fillers are never rewritten."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_PROT = re.compile(r"\[[^\[\]]*\]\{[^{}]*\}|\{[^{}]*\}|\[[^\[\]]*\]|<[^<>]+>")
_NUMWORDS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred "
                "point half".split())
_UNIT_LIKE = {"mm", "hm"}
_HANDLED_ELSEWHERE = {"ah"}  # FILLER_AH_EH (see module docstring)


@lru_cache(maxsize=1)
def lexicon() -> dict:
    return json.load(open(ROOT / "rules/filler_lexicon.json"))


@lru_cache(maxsize=4)
def _tables(apply_sources: tuple, suggest_sources: tuple):
    lx = lexicon()
    canon = {c["form"] for c in lx["canonical_fillers"]}
    assert "uhuh" in canon, "lexicon must keep uhuh as its own filler"
    apply_map, suggest_map, regex_rules = {}, {}, []
    for v in lx["variant_to_canonical"]:
        var, can, src, cond = v["variant"], v["canonical"], v["source"], v.get("condition")
        assert can in canon, f"canonical {can} not in lexicon"
        if var in _HANDLED_ELSEWHERE:
            continue
        if var.endswith("+"):  # elongation patterns, given as regex in the condition
            m = re.search(r"regex (\^[^ ]+\$)", cond or "")
            if m:
                regex_rules.append((re.compile(m.group(1), re.I), can, src))
            continue
        if src in apply_sources and not cond:
            apply_map[var] = (can, src)
        elif src in apply_sources or src in suggest_sources:
            suggest_map[var] = (can, src, cond or "")
    indic = {}
    for lang, items in lx.get("indic_script_to_canonical", {}).items():
        if lang.startswith("_"):
            continue
        for it in items:
            indic.setdefault(lang, {})[it["variant"]] = (it["canonical"], "PROPOSED", it.get("condition", ""))
    return canon, apply_map, suggest_map, regex_rules, indic


def _prev_word(text: str, a: int) -> str:
    m = re.search(r"([\w.]+)\W*$", text[:a])
    return (m.group(1) if m else "").casefold()


def _is_unit(text: str, a: int, word: str) -> bool:
    if word.casefold() not in _UNIT_LIKE:
        return False
    pw = _prev_word(text, a)
    return bool(re.fullmatch(r"[\d.]+", pw)) or pw in _NUMWORDS or bool(re.match(r"\s*hg\b", text[a + len(word):], re.I))


def filler_edits(text: str, lang: str, apply_sources=("SOP", "QC_SHEET"), suggest_sources=("PROPOSED",)):
    """Returns (applied_edits, suggestions); edits use char positions in `text`."""
    canon, apply_map, suggest_map, regex_rules, indic = _tables(tuple(apply_sources), tuple(suggest_sources))
    prot = [m.span() for m in _PROT.finditer(text)]
    applied, suggested = [], []
    for m in re.finditer(r"(?<![\w\[\]{}<>\-'])([A-Za-z]+|[ऀ-ൿ]+)(?![\w\]}>\-'])", text):
        a, b = m.span()
        w = m.group(1)
        if any(s < b and a < e for s, e in prot):
            continue
        lw = w.casefold()
        rec = None
        if lw in canon:
            continue  # canonical (case is FILLER_LOWERCASE's job in the normalizer)
        if lw in apply_map and not _is_unit(text, a, w):
            can, src = apply_map[lw]
            rec = ("apply", can, src, "")
        elif lw in suggest_map and not _is_unit(text, a, w):
            can, src, cond = suggest_map[lw]
            rec = ("suggest", can, src, cond)
        elif re.fullmatch(r"[A-Za-z]+", w):
            for rx, can, src in regex_rules:
                if rx.fullmatch(w) and lw != can:
                    rec = ("apply" if src in apply_sources else "suggest", can, src, "elongation")
                    break
            if rec is None:  # SOP exam-sound elongations (English)
                if re.fullmatch(r"a{3,}h*", lw):
                    rec = ("apply", "aa", "SOP", "exam sound elongation")
                elif re.fullmatch(r"e{3,}", lw):
                    rec = ("apply", "ee", "SOP", "exam sound elongation")
                elif re.fullmatch(r"oh{2,}|o{2,}h+", lw):
                    rec = ("apply", "oh", "SOP", "elongation")
        else:
            if w in indic.get(lang, {}):
                can, src, cond = indic[lang][w]
                rec = ("suggest", can, src, cond or "filler sound written in local script")
            else:  # exam sounds in the primary language: collapse repeated vowel letters (ఆఆఆ -> ఆ)
                ex = lexicon()["not_fillers_language_specific_sounds"]["exam_sounds"].get(lang, [])
                for v in ex:
                    if len(w) > len(v) and w == v * (len(w) // len(v)):
                        rec = ("apply", v, "SOP", "exam sound elongation")
                        break
        if not rec:
            continue
        kind, can, src, cond = rec
        rule = "EXAM_SOUNDS" if "exam sound" in cond or can in ("aa", "ee", "oh") and "elongation" in cond else "FILLER_ALLOWED_SET"
        e = {"rule_id": rule, "before": w, "after": can, "char_start": a, "stage": "code",
             "confidence": 1.0, "reason": f"filler lexicon [{src}]" + (f" ({cond})" if cond else "")}
        (applied if kind == "apply" else suggested).append(e)
    return applied, suggested


def apply_filler_lexicon(text: str, lang: str, **kw):
    applied, suggested = filler_edits(text, lang, **kw)
    for e in sorted(applied, key=lambda e: -e["char_start"]):
        a = e["char_start"]
        text = text[:a] + e["after"] + text[a + len(e["before"]):]
    # re-locate applied edit positions in the new text (left to right)
    shift = 0
    for e in sorted(applied, key=lambda e: e["char_start"]):
        e["char_start"] += shift
        shift += len(e["after"]) - len(e["before"])
    return text, applied, suggested
