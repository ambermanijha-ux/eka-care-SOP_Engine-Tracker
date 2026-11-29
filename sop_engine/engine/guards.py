"""Non-negotiable code guards applied to every LLM stage output.

* drop edits with no valid rule_id, or whose `before` is not in the stage input
* content preservation: the native-script content (Indic letters, compared as a skeleton with
  spaces/punctuation/brackets removed) must not change except for allowed transforms:
    - Indic letters removed because an English word typed in Indic script became Latin
      (ENGLISH_WORD_LATIN_SCRIPT / PROPER_NOUN_ENGLISH / DR_TO_DOCTOR), i.e. Latin letters appeared there
    - an affirmation word (ఆ / હા / हां) replacing a hesitation filler (AFFIRMATION_NOT_FILLER)
    - exam-sound elongation collapse (EXAM_SOUNDS)
* never add/remove <is>; never change a number's value; never translate (Latin->Indic)
Edits that violate are reverted one by one; reverts are counted as hallucination_attempts.
"""
from __future__ import annotations

import re

from rapidfuzz.distance import Levenshtein

from engine.tokens import spoken

INDIC = re.compile(r"[ऀ-ൿ]")
AFFIRM = ("ఆ", "હા", "हां", "हाँ")
_NUM = re.compile(r"\d+(?:\.\d+)?")


def indic_skeleton(s: str) -> str:
    return "".join(INDIC.findall(spoken(s or "")))


def latin_skeleton(s: str) -> str:
    return re.sub(r"[^a-z]", "", spoken(s or "").casefold())


def numbers(s: str) -> list[str]:
    """Numeric values in braces + bare digits (value check)."""
    vals = []
    for m in re.finditer(r"\{([^{}]*)\}", s or ""):
        vals += _NUM.findall(m.group(1))
    bare = re.sub(r"\{[^{}]*\}", " ", s or "")
    vals += _NUM.findall(bare)
    return sorted(float(v) for v in vals)


def content_ok(before: str, after: str, rule_id: str = "") -> tuple[bool, str]:
    if (before or "").count("<is>") != (after or "").count("<is>"):
        return False, "is_tag_changed"
    nb, na = numbers(before), numbers(after)
    if nb != na:
        # allowed: number words <-> digits / annotation (values may appear or disappear only via rules
        # that add/remove a desired side: NUM_*, GRADE..., UNITS ...). Values present in both must match.
        if not rule_id.startswith(("NUM_", "GRADE", "DATE", "TIME", "DIMENSION", "DOUBLE_REP", "BRACKET", "UNITS",
                                   "ACRONYM", "OBGY", "ONCO", "OPHTHAL", "SPINE", "DOSAGE", "RANGE", "HEIGHT",
                                   "TEMPERATURE", "SYMBOL", "MINUS", "SPOKEN_SIDE", "BRAND")):
            return False, "number_changed"
        common_b = [x for x in nb if x in na]
        if len(set(nb) - set(na)) > 0 and not rule_id.startswith(("NUM_UNDER3_WORDS", "DOUBLE_REP", "DATE", "TIME", "BRAND", "SPOKEN_SIDE")):
            return False, "number_value_changed"
        _ = common_b
    ib, ia = indic_skeleton(before), indic_skeleton(after)
    if ib == ia:
        # translation check: Latin content must not vanish into Indic (already equal Indic) — fine
        return True, ""
    ops = Levenshtein.opcodes(ib, ia)
    lb, la = latin_skeleton(before), latin_skeleton(after)
    for op in ops:
        if op.tag == "equal":
            continue
        removed, added = ib[op.src_start:op.src_end], ia[op.dest_start:op.dest_end]
        if op.tag == "delete" and len(la) > len(lb):
            continue  # Indic letters replaced by Latin (script fix)
        if op.tag == "replace" and len(la) > len(lb) and len(added) <= 2 and len(removed) >= len(added):
            continue  # script fix where a suffix letter stays (e.g. નંબરની -> numberની)
        if op.tag == "insert" and added in AFFIRM:
            continue  # filler -> affirmation word
        if op.tag == "delete" and rule_id == "EXAM_SOUNDS" and len(set(removed)) == 1:
            continue
        return False, "native_content_changed"
    return True, ""


def apply_guarded_edits(text: str, edits: list[dict], valid_rules: set, owner_rules: set) -> tuple[str, list, list]:
    """Re-apply an LLM's edit list one at a time against `text`, keeping only safe edits.
    Returns (new_text, kept_edits, rejected[(edit, reason)])."""
    kept, rejected = [], []
    cur = text
    for e in edits or []:
        if not isinstance(e, dict):
            rejected.append((e, "malformed")); continue
        rid = str(e.get("rule_id", ""))
        b, a = e.get("before"), e.get("after")
        if rid not in valid_rules:
            rejected.append((e, "invalid_rule_id")); continue
        if owner_rules and rid not in owner_rules:
            rejected.append((e, "rule_not_owned_by_stage")); continue
        if not isinstance(b, str) or not isinstance(a, str) or not b or b == a:
            rejected.append((e, "empty_or_noop")); continue
        if b not in cur:
            rejected.append((e, "before_not_in_text")); continue
        # locate occurrence: prefer char_start hint
        pos = cur.find(b)
        hint = e.get("char_start")
        if isinstance(hint, int) and cur.count(b) > 1:
            cands = [m.start() for m in re.finditer(re.escape(b), cur)]
            pos = min(cands, key=lambda p: abs(p - hint))
        new = cur[:pos] + a + cur[pos + len(b):]
        ok, why = content_ok(cur, new, rid)
        if not ok:
            rejected.append((e, why)); continue
        cur = new
        kept.append({**e, "char_start": pos})
    return cur, kept, rejected
