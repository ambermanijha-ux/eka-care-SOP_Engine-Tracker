"""Tier A — deterministic SOP/RT rules.

Each rule finds (start, end, replacement) spans on the current text. Every single edit must keep the spoken
projection unchanged (spoken.py) or it is blocked and reported instead of applied. Edits are applied one at a
time (right to left within a rule) and each one is recorded with the full text before/after, so the WER effect
of every edit can be attributed exactly.

Never done here (audio-dependent, Tier C flags only): filler commas / filler sentence breaks, ', okay' breaks,
Telugu ah, inserting -ఉ, misheard words, <is>.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from spoken import spoken_projection  # noqa: E402

GU = "\u0A80-\u0AFF"
TE = "\u0C00-\u0C7F"
IND = GU + TE
FILLERS = ["uh", "umm", "hmm", "umhm", "uhuh", "huh", "tch"]
FILL_RX = "|".join(FILLERS)
DISCOURSE = {"okay", "ok", "so", "yes", "no", "sir", "madam", "mam", "right", "yeah", "oh", "and", "but", "or",
             "the", "a", "is", "to", "of", "ah", "eh", "please", "fine", "good", "sorry", "thank", "thanks",
             "like", "actually", "also", "then"} | set(FILLERS)
END = r"(?=[\s.,?!]|$)"
PROT = re.compile(r"\[[^\[\]]*\]\{[^{}]*\}|\{[^{}]*\}|\[[^\[\]]*\]|<[^<>\s]+>")
PAIR = re.compile(r"\[([^\[\]{}]*)\]\{([^{}\[\]]*)\}")
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
NUMWORD = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
           9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
           16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 30: "thirty",
           40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}
EN_NUM = set(NUMWORD.values()) | {"hundred", "thousand", "nought", "not", "oh", "point", "half", "ninty", "fourty"}
GU_NUM = {"એક", "બે", "ત્રણ", "ચાર", "પાંચ", "છ", "સાત", "આઠ", "નવ", "દસ", "અગિયાર", "બાર", "પંદર", "વીસ",
          "પચીસ", "ત્રીસ", "ચાલીસ", "પચાસ", "સો", "બે-ત્રણ", "દોઢ", "અઢી"}
DOSE_WORDS = {"tablet", "tab", "tablets", "capsule", "mg", "ml", "dose", "units", "unit", "injection", "drops"}
GU_SUFFIX_LATIN = ["માંથી", "થી", "માં", "ને", "નો", "ની", "નું", "ના", "નાં", "વાળો", "વાળી", "વાળું", "વાળા"]
GU_SUFFIX_NATIVE = ["માંથી", "થી", "માં", "નો", "ની", "નું", "નાં"]  # ને/ના after a GU word: tag/negation risk
GU_NATIVE_SKIP_PREV = {"હા", "ના", "તો", "કે", "ને", "એમ", "પણ", "જ"}
# ના + verb = negation ("Control ના કરી" = "don't control"); qc_rules.GU_NEG_VERBS + Batch-1 forms
GU_NEG_VERBS = {"રહે", "રહેવું", "કરો", "કરવું", "કરશો", "કરતા", "કરતાં", "થાય", "થવું", "થશે", "આવે", "આવો",
                "આવવું", "આવતું", "જાય", "જવું", "જાવ", "લો", "લેવું", "લેશો", "લેતા", "ખાવ", "ખાવું", "ખાતા",
                "પીવો", "પીવું", "સૂવું", "હોય", "ગમે", "પડે", "દેખાય", "મળે", "ચાલે", "પાડો", "પાડતા", "આપો",
                "આપવું", "બોલો", "કરી", "કરે", "કરવો", "કહેવાય", "થઈ", "થયું", "થતું", "થતા", "લાગે", "ગયું",
                "ચાલશે", "પડશે", "શકે", "રાખો", "રાખતા", "હોવું", "મળતું", "આવ્યું", "દેતા", "આપતા"}
GU_AND_NEXT = {"બધું", "બધા", "બધી", "એવું", "એ"}  # "serial ને બધું" = "serial and all"
TE_SUFFIX = ["లోనే", "లోకి", "లో", "లొ", "కి", "కు", "ని", "ను", "తో", "గా"]
GU_HONORIFIC = ["ભાઈ", "બેન", "બહેન", "ભાભી", "સાહેબ", "કાકા", "માસી"]


def protected(text):
    return [m.span() for m in PROT.finditer(text)]


def _inside(spans, a):
    return any(s <= a < e for s, e in spans)


def _prev_word(text, pos):
    m = re.search(r"(\S+)\s*$", text[:pos])
    return m.group(1) if m else ""


def _next_word(text, pos):
    m = re.match(r"\s*(\S+)", text[pos:])
    return m.group(1) if m else ""


def _case_like(src, new):
    return new[:1].upper() + new[1:] if src[:1].isupper() else new


# ---------------------------------------------------------------------------------------------- rules
# Each rule: fn(text, lang) -> list[(start, end, new)]

def r_ws_collapse(t, lang):
    out = []
    for m in re.finditer(r"\s+", t):
        if m.start() == 0 or m.end() == len(t):
            out.append((m.start(), m.end(), ""))
        elif m.group(0) != " ":
            out.append((m.start(), m.end(), " "))
    return out


def r_space_before_punct(t, lang):
    return [(m.start(), m.end(), "") for m in re.finditer(r"(?<=[^\s\[{]) +(?=[.,?!](?:\s|$))", t)]


def r_space_after_punct(t, lang):
    prot = protected(t)
    out = []
    for m in re.finditer(r"(?<=[^\d\s\[{.])[.,?!](?=[^\s\d.,?!\]})'\"])", t):
        if _inside(prot, m.start()):  # punctuation inside a pair/brace/tag
            continue
        out.append((m.end(), m.end(), " "))
    return out


def r_bracket_inner_space(t, lang):
    return [(m.start(), m.end(), "") for m in re.finditer(r"(?<=[\[{]) +| +(?=[\]}])", t)]


def r_pair_junction(t, lang):
    return [(m.start(), m.end(), "]{") for m in re.finditer(r"\] +\{", t)]


def r_pair_separation(t, lang):
    out = [(m.end(), m.end(), " ") for m in re.finditer(r"\}(?=\[)", t)]
    out += [(m.end(), m.end(), " ") for m in re.finditer(rf"[A-Za-z0-9{IND}.,?!](?=\[)", t)]
    return out


def r_broken_bracket(t, lang):
    out = [(m.start(), m.end(), "[" + m.group(1) + "]") for m in re.finditer(r"\{([^{}\[\]\n]+)\](?=\{)", t)]
    out += [(m.start(), m.end(), m.group(1) + "]") for m in re.finditer(r"(\[[^\[\]{}\n]+)\}(?=\{)", t)]
    out += [(m.end(1), m.end(), "}") for m in re.finditer(r"(\[[^\[\]{}\n]+\]\{[^{}\[\]\n]+)\](?=[\s.,?!]|$)", t)]
    return out


def r_identical_sides(t, lang):
    out = []
    for m in PAIR.finditer(t):
        sp, wr = m.group(1), m.group(2)
        if sp.strip() and sp.casefold() == wr.casefold():
            out.append((m.start(), m.end(), wr))
    return out


def r_segment_words(t, lang):
    out = []
    for s in re.finditer(r"\bsegments?\b", t):
        zone = re.match(r"(?:\s+(?:and\s+)?(?:\[[a-z]+\]\{\d+\}|[a-z]+)){1,4}", t[s.end():])
        if not zone:
            continue
        base = s.end()
        for m in re.finditer(r"\[([a-z]+)\]\{\d+\}", zone.group(0)):
            if m.group(1) in NUMWORD.values():
                out.append((base + m.start(), base + m.end(), m.group(1)))
    return out


def r_native_latin_split(t, lang):
    prot = protected(t)
    return [(m.end(), m.end(), " ") for m in re.finditer(rf"[{IND}](?=[A-Za-z])", t) if not _inside(prot, m.start())]


def r_name_honorific(t, lang):
    if lang != "Gujarati":
        return []
    rx = rf"(?<=[A-Za-z])(?:{'|'.join(GU_HONORIFIC)}){END}"
    return [(m.start(), m.start(), " ") for m in re.finditer(rx, t)]


def r_filler_lower(t, lang):
    prot = protected(t)
    return [(m.start(), m.end(), m.group(0).lower()) for m in
            re.finditer(rf"\b(?!(?:{FILL_RX})\b)(?i:{FILL_RX})\b", t) if not _inside(prot, m.start())]


def r_eh_to_uh(t, lang):
    prot = protected(t)
    return [(m.start(), m.end(), "uh") for m in re.finditer(r"\b[Ee]h\b", t) if not _inside(prot, m.start())]


def r_gu_ah_mid(t, lang):
    if lang != "Gujarati":
        return []
    prot = protected(t)
    out = []
    for m in re.finditer(r"\b[Aa]h\b", t):
        pre = t[:m.start()].rstrip()
        if _inside(prot, m.start()) or not pre or pre[-1] in ".?!":  # reply position -> Tier C flag
            continue
        out.append((m.start(), m.end(), "uh"))
    return out


def _join(t, rx, lang, tag_guard):
    prot = protected(t)
    out = []
    for m in re.finditer(rx, t):
        a = m.start()
        if _inside(prot, a):
            continue
        prev = _prev_word(t, a)
        suf = m.group(1)
        if re.sub(r"[^A-Za-z]", "", prev).lower() in DISCOURSE:
            continue
        after = t[m.end():m.end() + 1]
        if tag_guard and suf in ("ને", "ના") and after in (",", "?", ".", "!", ""):
            continue  # question tag / 'no' — not a case marker
        nxt = re.sub(r"[.,?!]+$", "", _next_word(t, m.end()))
        if suf == "ના" and nxt in GU_NEG_VERBS:
            continue  # negation
        if suf == "ને" and nxt in GU_AND_NEXT:
            continue  # 'and'
        out.append((a, a + 1, ""))
    return out


def r_join_latin_suffix(t, lang):
    if lang == "Gujarati":
        return _join(t, rf"(?<=[A-Za-z]) ({'|'.join(GU_SUFFIX_LATIN)}){END}", lang, True)
    return _join(t, rf"(?<=[A-Za-z]) ({'|'.join(TE_SUFFIX)}){END}", lang, False)


def r_join_pair_suffix(t, lang):
    sufs = GU_SUFFIX_LATIN if lang == "Gujarati" else TE_SUFFIX
    return _join(t, rf"(?<=\}}) ({'|'.join(sufs)}){END}", lang, lang == "Gujarati")


def r_join_gu_native(t, lang):
    if lang != "Gujarati":
        return []
    out = []
    for a, b, new in _join(t, rf"(?<=[{GU}]) ({'|'.join(GU_SUFFIX_NATIVE)}){END}", lang, False):
        prev = _prev_word(t, a)
        suf_end = re.match(r" (\S+?)(?=[\s.,?!]|$)", t[a:]).end() + a
        nxt = re.sub(r"[.,?!]$", "", _next_word(t, suf_end))
        if prev in GU_NATIVE_SKIP_PREV or len(prev) < 2:
            continue
        if prev in GU_NUM and nxt in GU_NUM:  # number range: બે થી ત્રણ
            continue
        out.append((a, b, new))
    return out


def r_doctor_capital(t, lang):
    """'doctor'/'doctors' -> 'Doctor'/'Doctors' everywhere (QC decision 1 Dec)."""
    prot = protected(t)
    return [(m.start(), m.start() + 1, "D") for m in re.finditer(r"(?<![A-Za-z])doctors?(?![A-Za-z])", t)
            if not _inside(prot, m.start())]


def r_date_spoken_case(t, lang):
    out = []
    mrx = re.compile(r"\b(" + "|".join(MONTHS) + r")\b", re.I)
    for m in PAIR.finditer(t):
        sp, wr = m.group(1), m.group(2)
        if not mrx.search(sp) or not re.search(r"\d", wr):
            continue
        base = m.start(1)
        for w in re.finditer(r"[A-Za-z]+", sp):
            word, low = w.group(0), w.group(0).lower()
            if low in MONTHS:
                want = low.capitalize()
            elif low in EN_NUM or re.fullmatch(r"[a-z]+(st|nd|rd|th)", low):
                want = low
            else:
                continue
            if want != word:
                out.append((base + w.start(), base + w.end(), want))
    return out


def r_nought(t, lang):
    out = []
    for m in PAIR.finditer(t):
        sp = m.group(1)
        for w in re.finditer(r"\bnot\b", sp):
            before = sp[:w.start()].split()
            after = sp[w.end():].split()
            if before and after and before[-1].lower() in EN_NUM and after[0].lower() in EN_NUM:
                out.append((m.start(1) + w.start(), m.start(1) + w.end(), "nought"))
    return out


def r_spelling(t, lang):
    fix = {"nineth": "ninth", "ninty": "ninety", "fourty": "forty"}
    return [(m.start(), m.end(), _case_like(m.group(0), fix[m.group(0).lower()]))
            for m in re.finditer(r"(?i)\b(nineth|ninty|fourty)\b", t)]


def r_small_count_words(t, lang):
    prot = protected(t)
    out = []
    for m in re.finditer(r"(?<![\d.,/])\b(\d{1,2}) (months?|days?|years?|weeks?|hours?|minutes?)\b", t):
        n = int(m.group(1))
        if _inside(prot, m.start()) or n not in NUMWORD:
            continue
        if _prev_word(t, m.start()).lower().strip(".,") in DOSE_WORDS:
            continue
        out.append((m.start(1), m.end(1), NUMWORD[n]))
    return out


def r_dimension_spacing(t, lang):
    out = []
    for b in re.finditer(r"\{([^{}]*\d\s*[xX]\s*\d[^{}]*)\}", t):
        inner, base = b.group(1), b.start(1)
        for m in re.finditer(r"(?<=\d)\s*[xX]\s*(?=\d)", inner):
            if m.group(0) != " X ":
                out.append((base + m.start(), base + m.end(), " X "))
        for m in re.finditer(r"(?<=\d)(mm|cm)\b", inner):
            out.append((base + m.start(), base + m.start(), " "))
    return out


def r_decimal_zero(t, lang):
    out = []
    for b in re.finditer(r"\{[^{}]*\}", t):
        for m in re.finditer(r"(?<![\d.])\.(?=\d)", b.group(0)):
            out.append((b.start() + m.start(), b.start() + m.start(), "0"))
    return out


def r_date_written(t, lang):
    out = []
    for m in re.finditer(r"\{(\d{1,2})[-.](\d{1,2})[-.](\d{4})\}", t):
        new = "{%02d/%02d/%s}" % (int(m.group(1)), int(m.group(2)), m.group(3))
        out.append((m.start(), m.end(), new))
    mon = "|".join(x.capitalize() for x in MONTHS)
    for m in re.finditer(rf"\{{(\d) ({mon})\}}", t):
        out.append((m.start(1), m.start(1), "0"))
    return out


def r_final_stop(t, lang):
    s = t.rstrip()
    if not s or s[-1] in ".?!":
        return []
    last = s.split()[-1].lower()
    if lang == "Telugu" and last.strip(",") in FILLERS + ["ah"]:
        return []  # Tier C: FILLER_EDGE
    if s.endswith(","):
        return [(len(s) - 1, len(s), ".")]
    return [(len(s), len(s), ".")]


# (rule_id, function, SOP/RT reference)
RULES = [
    ("A01_WS_COLLAPSE", r_ws_collapse, "RT p6 Double space / Line break"),
    ("A02_SPACE_BEFORE_PUNCT", r_space_before_punct, "RT p6 Space before punctuation"),
    ("A03_SPACE_AFTER_PUNCT", r_space_after_punct, "RT p6 No space after punctuation"),
    ("A04_BRACKET_INNER_SPACE", r_bracket_inner_space, "RT p2 Space inside braces"),
    ("A05_PAIR_JUNCTION", r_pair_junction, "SOP double representation [spoken]{written}"),
    ("A06_PAIR_SEPARATION", r_pair_separation, "RT p3 Space between bracket pairs"),
    ("A07_BROKEN_BRACKET", r_broken_bracket, "RT p2 Broken bracket"),
    ("A08_IDENTICAL_SIDES", r_identical_sides, "RT p3 Both sides identical / said as a normal word"),
    ("A09_SEGMENT_WORDS", r_segment_words, "RT p3 Anatomical segment → words"),
    ("A10_NATIVE_LATIN_SPLIT", r_native_latin_split, "RT p6 Two separate words (બેtime)"),
    ("A11_NAME_HONORIFIC", r_name_honorific, "RT p6 Name + honorific"),
    ("A12_FILLER_LOWER", r_filler_lower, "RT p1 Fillers are always lowercase"),
    ("A13_EH_TO_UH", r_eh_to_uh, "RT p1 eh is not an SOP sound"),
    ("A14_GU_AH_MID", r_gu_ah_mid, "RT p1 ah is not an SOP sound (Gujarati, mid-sentence)"),
    ("A15_JOIN_LATIN_SUFFIX", r_join_latin_suffix, "RT p6 English + suffix; QC 29 Nov"),
    ("A16_JOIN_PAIR_SUFFIX", r_join_pair_suffix, "RT p6 Bracket pair + suffix"),
    ("A17_JOIN_GU_NATIVE", r_join_gu_native, "RT p6 Gujarati word + postposition"),
    ("A18_DOCTOR_CAPITAL", r_doctor_capital, "QC decision 1 Dec: Doctor/Doctors always with a capital D"),
    # A19 removed (QC policy 30 Nov): medical-term capitalisation is decided by the LLM (Tier B), and
    # sentence position never decides case.
    ("A20_DATE_SPOKEN_CASE", r_date_spoken_case, "RT p4 Date – only the month is capital inside [ ]"),
    ("A21_NOUGHT", r_nought, "RT p4 Zero said as nought"),
    ("A22_SPELLING", r_spelling, "RT p4 nineth/ninty spelling"),
    ("A23_SMALL_COUNT_WORDS", r_small_count_words, "RT p3 Ordinary small number → words"),
    ("A24_DIMENSION_SPACING", r_dimension_spacing, "RT p3 Several dimensions"),
    ("A25_DECIMAL_ZERO", r_decimal_zero, "SOP numbers: leading zero on decimals"),
    ("A26_DATE_WRITTEN", r_date_written, "RT p4 Full date DD/MM/YYYY"),
    ("A27_FINAL_STOP", r_final_stop, "RT p7 Sentence cut off at clip end keeps the full stop"),
]


def _ctx(text, a, b, w=18):
    return text[max(0, a - w):a] + "⟦" + text[a:b] + "⟧" + text[b:b + w]


def run_tier_a(text: str, lang: str, disabled: frozenset = frozenset()):
    """Returns (new_text, applied_edits, blocked_edits)."""
    applied, blocked = [], []
    for rid, fn, ref in RULES:
        if rid in disabled:
            continue
        spans = sorted(set(fn(text, lang)), key=lambda e: (-e[0], -e[1]))
        last_start = None
        for a, b, new in spans:  # right to left; skip overlaps
            if last_start is not None and b > last_start:
                continue
            if text[a:b] == new:
                continue
            cand = text[:a] + new + text[b:]
            rec = {"tier": "A", "rule": rid, "ref": ref, "start": a, "before": text[a:b], "after": new,
                   "context_before": _ctx(text, a, b), "context_after": _ctx(cand, a, a + len(new)),
                   "text_before": text, "text_after": cand}
            if spoken_projection(cand) != spoken_projection(text):
                rec["blocked_reason"] = "spoken content would change"
                blocked.append(rec)
                continue
            applied.append(rec)
            text = cand
            last_start = a
    return text, applied, blocked
