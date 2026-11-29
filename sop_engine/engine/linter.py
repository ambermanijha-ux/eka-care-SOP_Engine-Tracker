"""Linter: code rules (anything the normalizer would still change) + regex checks for
GPT/Gemini-owned formats. Returns a list of {rule_id, span, snippet}. Used as a metric
(remaining violations) and as a hint list for the judge."""
from __future__ import annotations

import re

from rapidfuzz import fuzz

from engine.fillers import _is_unit
from engine.normalizer import normalize

NUM_WORDS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand "
                "lakh lakhs crore point nought oh first second third fourth fifth sixth seventh eighth ninth tenth "
                "eleventh twelfth twentieth thirtieth".split())

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
GU_SUFFIX = r"(?:માં|થી|ને|ની|નો|નું|ના|નાં|વાળો|વાળી|વાળા)"
TE_SUFFIX = r"(?:లో|కి|ని|తో|గా|ఉ)"
_BR = re.compile(r"\[[^\[\]\n]*[\])]\s?\{[^{}\n]*[}\])]|\{[^{}\n]*\}")


def _outside(text):
    """Yield (start, end) of regions outside bracket pairs."""
    last = 0
    for m in _BR.finditer(text):
        yield last, m.start()
        last = m.end()
    yield last, len(text)


def lint(text: str, lang: str = "") -> list[dict]:
    out = []
    _, edits = normalize(text, lang)
    for e in edits:
        out.append({"rule_id": e["rule_id"], "pos": e["char_start"], "snippet": e["before"]})

    def add(rule, m, base=0):
        out.append({"rule_id": rule, "pos": base + m.start(), "snippet": m.group(0)})

    for a, b in _outside(text):
        seg = text[a:b]
        for m in re.finditer(r"(?<![\w.:/])\d{1,2}(?![\w.:/])", seg):
            add("NUM_UNDER3_WORDS", m, a)  # bare small digits outside braces (needs judgment: clinical or not)
        for m in re.finditer(r"(?<![\w.:/])\d{3,}(?![\w])", seg):
            add("NUM_3PLUS_ANNOTATE", m, a)
        for m in re.finditer(r"\b(?:ah|eh|um|uhm|hm|mm|mhm)\b", seg, flags=re.I):
            if not _is_unit(text, a + m.start(), m.group(0)):
                add("FILLER_ALLOWED_SET", m, a)
        for m in re.finditer(r"\bDr\.", seg):
            add("DR_TO_DOCTOR", m, a)
        for m in re.finditer(r"\b(?:[Gg]rade|[Ss]tage|[Cc]lass) (?:one|two|three|four|five|I{1,3}V?)\b", seg):
            add("GRADE_STAGE_CLASS", m, a)
        for m in re.finditer(r"\bP\dL\dA\d\b", seg):
            add("OBGY_FORMATS", m, a)
        for m in re.finditer(r"\b(?:[A-Z] ){1,4}[A-Z]\b", seg):
            add("ACRONYM_SPACED", m, a)  # spaced capital letters not annotated
        for m in re.finditer(r"[A-Za-z][A-Za-z)]* " + (GU_SUFFIX if lang == "gu" else TE_SUFFIX) + r"(?=[\s.,?!]|$)", seg):
            add("SUFFIX_JOIN_ENGLISH", m, a)
        for m in re.finditer(r"\b(?:" + MONTHS.lower() + r")\b", seg):
            if m.group(0) != "may":
                add("CAPS_MONTH", m, a)
    for m in re.finditer(r"\}\s" + (GU_SUFFIX if lang == "gu" else TE_SUFFIX) + r"(?=[\s.,?!]|$)", text):
        add("SUFFIX_JOIN_BRACKET", m)
    for m in re.finditer(r"\[([^\[\]{}]*)\]\{([^{}]*)\}", text):
        sp, de = m.group(1).strip(), m.group(2).strip()
        if sp == de:
            add("DOUBLE_REP_IDENTICAL_SIDES", m)
        if re.search(r"\b(?:" + MONTHS.lower() + r")\b", sp):
            add("DATE_SPOKEN_CASE", m)
        if re.search(r"\{-\d", "{" + de) and re.search(r"\bD\b", de):
            add("MINUS_U2212", m)
        if re.search(r"(?i)\b(?:" + MONTHS + r")\b", sp) and re.search(r"\b(?:" + MONTHS + r")\b", sp) is None:
            pass
    # spoken side of a number pair: misspelt English number words / 'not' for nought (RT)
    for m in re.finditer(r"\[([^\[\]{}]*)\]\{[^{}]*\d[^{}]*\}", text):
        for w in re.findall(r"[A-Za-z]+", m.group(1)):
            lw = w.casefold()
            if lw in NUM_WORDS:
                continue
            if lw in ("not", "naught") or (len(lw) >= 4 and max(fuzz.ratio(lw, n) for n in NUM_WORDS) >= 80):
                out.append({"rule_id": "SPOKEN_SIDE_VERBATIM", "pos": m.start(), "snippet": m.group(0)})
                break
    for m in re.finditer(r"\][A-Za-z]|\}[A-Za-z]", text):
        add("DOUBLE_REP_NO_GLUE", m)
    return out
