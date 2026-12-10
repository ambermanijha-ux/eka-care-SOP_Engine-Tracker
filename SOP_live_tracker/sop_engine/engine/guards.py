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
import unicodedata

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


MAX_BEFORE_CHARS = 120


def _wordish(ch: str) -> bool:
    return unicodedata.category(ch)[0] in "LMN"


def _on_word_boundary(text: str, a: int, b: int) -> bool:
    """`before` must not start or end in the middle of a word (e.g. 'uh' inside 'much')."""
    if a > 0 and _wordish(text[a]) and _wordish(text[a - 1]):
        return False
    if b < len(text) and _wordish(text[b - 1]) and _wordish(text[b]):
        return False
    return True


def _lowercases_sentence_start(cur: str, new: str, pos: int) -> bool:
    """True if the edit turns an upper-case letter that starts a sentence into lower case."""
    for i in range(pos, min(len(cur), len(new))):
        if cur[i] != new[i]:
            if cur[i].isupper() and new[i].islower():
                j = i
                while j > 0 and cur[j - 1].isalpha():
                    j -= 1
                k = j - 1
                while k >= 0 and cur[k] == " ":
                    k -= 1
                if k < 0 or cur[k] in ".?!":
                    return True
            break
    return False


def apply_guarded_edits(text: str, edits: list[dict], valid_rules: set, owner_rules: set, lang: str = "",
                        min_conf: float = 0.0, stage: str = "") -> tuple[str, list, list]:
    """Re-apply an LLM's edit list one at a time against `text`, keeping only safe edits.
    Each edit must pass, in order: schema -> rule id valid & owned by the stage -> confidence ->
    `before` found (unambiguously) -> size limit -> rule shape (engine/shapes.py) -> content
    preservation on the whole text (Indic skeleton, numbers, <is>).
    Returns (new_text, kept_edits, rejected[(edit, reason)])."""
    from engine.shapes import shape_ok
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
        try:
            conf = float(e.get("confidence", 1.0))
        except (TypeError, ValueError):
            conf = 0.0
        if conf < min_conf:
            rejected.append((e, "low_confidence")); continue
        if len(b) > MAX_BEFORE_CHARS:
            rejected.append((e, "edit_too_large")); continue
        cands = [m.start() for m in re.finditer(re.escape(b), cur) if _on_word_boundary(cur, m.start(), m.end())]
        if not cands:
            rejected.append((e, "before_not_in_text")); continue
        if len(cands) > 1:
            occ = e.get("occurrence")
            hint = e.get("char_start")
            if isinstance(occ, int) and 1 <= occ <= len(cands):
                pos = cands[occ - 1]
            elif isinstance(hint, int):
                pos = min(cands, key=lambda p: abs(p - hint))
            else:
                rejected.append((e, "ambiguous_before")); continue
        else:
            pos = cands[0]
        ok, why = shape_ok(rid, b, a, lang)
        if not ok:
            rejected.append((e, "shape:" + why)); continue
        if rid == "FILLER_ALLOWED_SET":
            from engine.fillers import _is_unit
            if any(_is_unit(cur, pos + m.start(), m.group(0)) for m in re.finditer(r"[A-Za-z]+", b)):
                rejected.append((e, "unit_not_filler(mm after a number)")); continue
        new = cur[:pos] + a + cur[pos + len(b):]
        if rid in ("LOWER_NON_MEDICAL", "CAPS_MEDICAL", "CAPS_MONTH") and _lowercases_sentence_start(cur, new, pos):
            rejected.append((e, "lowercases_sentence_start")); continue
        ok, why = content_ok(cur, new, rid)
        if not ok:
            rejected.append((e, why)); continue
        cur = new
        kept.append({**e, "char_start": pos, "stage": stage or e.get("stage", "")})
    return cur, kept, rejected
