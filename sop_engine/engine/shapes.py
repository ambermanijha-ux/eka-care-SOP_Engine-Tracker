"""Rule-shape guards: every LLM edit must have the *shape* its rule allows.

The SOP is the authority. An LLM may only make a change whose surface form matches its rule:
a caps rule may only change letter case, a join rule may only delete a space, a punctuation rule
may only touch punctuation, a script rule may only rewrite an Indic-typed English word in Latin
letters that *sound the same*, a number rule may never change a value, and so on. Rules that are
constraints (keep dialect, keep repeats, never translate, ...) can never produce an edit.

shape_ok(rule_id, before, after, lang) -> (ok, reason)
"""
from __future__ import annotations

import re

from rapidfuzz import fuzz

from engine.tokens import FILLERS, spoken

# ---------------------------------------------------------------- rule families
CASE_ONLY = {"CAPS_MEDICAL", "CAPS_MONTH", "LOWER_NON_MEDICAL", "DATE_SPOKEN_CASE"}
JOIN = {"SUFFIX_JOIN_ENGLISH", "SUFFIX_JOIN_BRACKET", "SUFFIX_JOIN_NATIVE", "TELUGU_U_SUFFIX"}
SPLIT = {"SPLIT_EXCEPTIONS", "BRACKET_PAIR_SPACING"}  # space insertion only
PUNCT_ONLY = {"FILLER_PUNCT", "QUESTION_MARK", "COMMA_LIST", "SENTENCE_BOUNDARY"}
SCRIPT = {"ENGLISH_WORD_LATIN_SCRIPT", "ENGLISH_MEDICAL_TERMS", "PROPER_NOUN_ENGLISH"}
# bracket / number formats: the spoken words must survive unchanged (case may change)
FORMAT_SPOKEN_KEPT = {"BRACKET_NOTATION", "NUM_3PLUS_ANNOTATE", "NUM_UNDER3_CLINICAL", "ACRONYM_SPACED", "UNITS",
                      "HEIGHT_TEMP_RANGES", "TEMPERATURE_FORMAT", "DATE_FORMAT", "TIME_FORMAT", "RANGE_NOTATION",
                      "DIMENSIONS", "DOSAGE_SCHEDULE", "SYMBOL_PLUS", "MINUS_U2212", "GRADE_STAGE_CLASS",
                      "OBGY_FORMATS", "ONCOLOGY_FORMATS", "OPHTHAL_FORMATS", "SPINE_TOOTH_MISC",
                      "DOUBLE_REP_DRUG_LETTERS", "DOUBLE_REP_STRENGTH_SEPARATE", "DOUBLE_REP_SAME_CODE",
                      "DOUBLE_REP_TEST_FULL", "DOUBLE_REP_NO_GLUE", "DOUBLE_REP_SAID_AS_WORD",
                      "DOUBLE_REP_IDENTICAL_SIDES"}
SPELLING = {"SPOKEN_SIDE_VERBATIM", "BRAND_FORMAT"}
# constraint rules: they forbid changes, they never justify one. DRUG_SPELLING is flag-only
# (no audio, brand cannot be verified). CONTENT_SENSITIVITY tag format is unspecified.
NEVER_EDIT = {"VERBATIM_NO_TRANSLATE", "HALF_WORD_REPEAT_KEEP", "DIALECT_KEEP", "SEMANTIC_FILLERS_KEEP",
              "SHORT_FORMS", "QUERY_WORD", "DICTATION_MODE", "CONTENT_SENSITIVITY", "DRUG_SPELLING",
              "EXAM_SOUNDS", "TINNITUS_QUI"}

FILLER_MAP = {"um": "umm", "uhm": "umm", "umm": "umm", "ummm": "umm", "hm": "hmm", "hmm": "hmm", "hmmm": "hmm",
              "mm": "hmm", "mhm": "umhm", "umhmm": "umhm", "uhh": "uh", "ahh": "uh", "ah": "uh", "eh": "uh"}
def _lexicon_map() -> dict:
    """variant -> canonical from rules/filler_lexicon.json (only unconditional SOP/QC_SHEET mappings)."""
    from engine.fillers import _tables
    _, apply_map, _, _, _ = _tables(("SOP", "QC_SHEET"), ("PROPOSED",))
    return {k: v[0] for k, v in apply_map.items()}


AFFIRM = {"te": "ఆ", "gu": "હા", "hi": "हां"}
GU_POSTPOSITIONS = {"થી", "માં", "ને", "નો", "ની", "નું", "ના", "નાં"}
GU_UNDECIDED_JOIN = {"માટે", "જ"}  # QC: not approved -> allowed only as a suggestion (pipeline forces advisory)
RT_RESPELL = {"not": "nought", "naught": "nought"}  # RT: [one not six] -> [one nought six]
PUNCT_RX = re.compile(r"[.,?!;:]")
LATIN_WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
INDIC_RX = re.compile(r"[ऀ-ൿ]")


def core(s: str) -> str:
    """Spoken content with spaces/punctuation removed, case-folded."""
    return re.sub(r"[\s.,?!;:।]", "", spoken(s or "")).casefold()


def _words(s):
    return s.split()


# ---------------------------------------------------------------- transliteration skeleton
# Gujarati (0A80) and Telugu (0C00) blocks share the Devanagari layout: map by offset.
_CONS = {0x15: "k", 0x16: "k", 0x17: "g", 0x18: "g", 0x19: "n", 0x1A: "C", 0x1B: "C", 0x1C: "j", 0x1D: "j",
         0x1E: "n", 0x1F: "t", 0x20: "t", 0x21: "d", 0x22: "d", 0x23: "n", 0x24: "t", 0x25: "t", 0x26: "d",
         0x27: "d", 0x28: "n", 0x2A: "p", 0x2B: "f", 0x2C: "b", 0x2D: "b", 0x2E: "n", 0x2F: "y", 0x30: "r",
         0x31: "r", 0x32: "l", 0x33: "l", 0x35: "v", 0x36: "s", 0x37: "s", 0x38: "s", 0x39: "h", 0x02: "n"}


def indic_skel(w: str) -> str:
    out = []
    for ch in w:
        o = ord(ch)
        for base in (0x0900, 0x0A80, 0x0C00):
            if base <= o < base + 0x80:
                c = _CONS.get(o - base)
                if c:
                    out.append(c)
                break
        else:
            if ch.isascii() and ch.isalpha():
                out.extend(latin_skel(ch))
    return re.sub(r"(.)\1+", r"\1", "".join(out))


def latin_skel(w: str) -> str:
    s = w.casefold()
    for a, b in (("tch", "C"), ("ch", "C"), ("sh", "s"), ("th", "t"), ("ph", "f"), ("kh", "k"), ("gh", "g"),
                 ("dh", "d"), ("bh", "b"), ("ck", "k"), ("qu", "kv"), ("x", "ks"), ("q", "k"), ("w", "v"),
                 ("z", "j")):
        s = s.replace(a, b)
    s = re.sub(r"c(?=[eiy])", "s", s)
    s = s.replace("c", "k").replace("m", "n")
    s = re.sub(r"(?<=.)h", "", s)
    s = re.sub(r"[aeiouy'’-]", "", s)
    return re.sub(r"(.)\1+", r"\1", s)


def sounds_same(indic: str, latin: str) -> bool:
    a, b = indic_skel(indic), latin_skel(latin)
    if not a or not b:
        return False
    if len(a) <= 2 or len(b) <= 2:
        return a == b
    return fuzz.ratio(a, b) >= 60


# ---------------------------------------------------------------- english number words
_U = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                  "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_U.update({"oh": 0, "nought": 0, "naught": 0})
_T = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}


def _under100(ws):
    if not ws:
        return None
    if len(ws) == 1:
        return _U.get(ws[0], _T.get(ws[0]))
    if len(ws) == 2 and ws[0] in _T and ws[1] in _U and 0 < _U[ws[1]] < 10:
        return _T[ws[0]] + _U[ws[1]]
    return None


def en_number_value(s: str) -> int | None:
    """'ten' -> 10, 'twenty five' -> 25 (only under 100: used for NUM_UNDER3_WORDS)."""
    ws = re.sub(r"[-]", " ", s.casefold()).split()
    return _under100(ws)


# Gujarati / Telugu number words (0-20, tens, hundred) for value checks of new [spoken]{digits} pairs
_INDIC_NUM = {
    "gu": {"શૂન્ય": 0, "એક": 1, "બે": 2, "ત્રણ": 3, "ચાર": 4, "પાંચ": 5, "છ": 6, "સાત": 7, "આઠ": 8, "નવ": 9, "દસ": 10,
           "અગિયાર": 11, "બાર": 12, "તેર": 13, "ચૌદ": 14, "પંદર": 15, "સોળ": 16, "સત્તર": 17, "અઢાર": 18,
           "ઓગણીસ": 19, "વીસ": 20, "ત્રીસ": 30, "ચાલીસ": 40, "પચાસ": 50, "સાઠ": 60, "સિત્તેર": 70, "એંસી": 80,
           "નેવું": 90, "સો": 100},
    "te": {"సున్నా": 0, "ఒకటి": 1, "ఒక": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5, "ఆరు": 6, "ఏడు": 7,
           "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10, "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50, "అరవై": 60,
           "డెబ్బై": 70, "ఎనభై": 80, "తొంబై": 90, "వంద": 100},
}


def spoken_value(sp: str, lang: str) -> int | None:
    """Value of a spoken side made only of single number words (en / gu / te), else None (unknown)."""
    ws = sp.split()
    if len(ws) != 1:
        return en_number_value(sp) if all(w.casefold() in _U or w.casefold() in _T for w in ws) else None
    w = ws[0]
    if w.casefold() in _U or w.casefold() in _T:
        return en_number_value(w)
    return _INDIC_NUM.get(lang, {}).get(w)


def new_pairs_values_ok(before: str, after: str, lang: str) -> bool:
    """Every [spoken]{n} pair created by the edit must have n == value(spoken) when that value is knowable."""
    old = set(re.findall(r"\[[^\[\]{}]*\]\{[^{}]*\}", before))
    for m in re.finditer(r"\[([^\[\]{}]*)\]\{(\d+)\}", after):
        if m.group(0) in old:
            continue
        v = spoken_value(m.group(1).strip(), lang)
        if v is not None and v != int(m.group(2)):
            return False
    return True


# ---------------------------------------------------------------- the guard
def shape_ok(rule_id: str, before: str, after: str, lang: str = "") -> tuple[bool, str]:
    r = rule_id
    if r in NEVER_EDIT:
        return False, "constraint_rule_cannot_edit"
    if "<is>" in before or "<is>" in after:
        if before.count("<is>") != after.count("<is>"):
            return False, "is_tag_changed"
    if r in CASE_ONLY:
        if before.casefold() != after.casefold():
            return False, "case_rule_changed_letters"
        if INDIC_RX.sub("", before) == INDIC_RX.sub("", after) and before != after and INDIC_RX.search(before):
            pass
        return True, ""
    if r in JOIN:
        if after.replace(" ", "") != before.replace(" ", "") or after.count(" ") >= before.count(" "):
            return False, "join_rule_not_space_removal"
        if re.search(r"[A-Za-z](?:ભાઈ|બેન|ભાભી|ગારુ|గారు|అన్న|అక్క)", after) and not re.search(
                r"[A-Za-z](?:ભાઈ|બેન|ભાભી|ગારુ|గారు|అన్న|అక్క)", before):
            return False, "name_honorific_stays_separate"
        if re.search(r"[ऀ-ൿ][A-Za-z]|[0-9][A-Za-z]", after) and not re.search(r"[ऀ-ൿ][A-Za-z]|[0-9][A-Za-z]", before):
            return False, "join_glues_english_after_indic_or_numeral"
        if r == "SUFFIX_JOIN_NATIVE":
            if lang != "gu":
                return False, "native_join_is_gujarati_only"
            # rulebook: only the listed postpositions (થી, માં, ને, નો/ની/નું, ના) are glued to a noun
            joined = [w for w in before.split() if w not in after.split()]
            if not joined or any(re.sub(r"[.,?!]+$", "", w) not in GU_POSTPOSITIONS | GU_UNDECIDED_JOIN for w in joined[1:]):
                return False, "native_join_not_a_listed_postposition"
        return True, ""
    if r in SPLIT:
        if after.replace(" ", "") != before.replace(" ", "") or after.count(" ") <= before.count(" "):
            return False, "split_rule_not_space_insertion"
        return True, ""
    if r in PUNCT_ONLY:
        if core(before) != core(after):
            return False, "punct_rule_changed_words"
        # letters may only change case at a new sentence start
        b_letters = re.sub(r"[\s.,?!;:]", "", before)
        a_letters = re.sub(r"[\s.,?!;:]", "", after)
        if b_letters != a_letters:
            if r != "SENTENCE_BOUNDARY" or b_letters.casefold() != a_letters.casefold():
                return False, "punct_rule_changed_case"
        pb, pa = PUNCT_RX.findall(before), PUNCT_RX.findall(after)
        if r == "COMMA_LIST":
            if [x for x in pa if x != ","] != [x for x in pb if x != ","] or pa.count(",") <= pb.count(","):
                return False, "comma_rule_may_only_insert_commas"
        elif r == "QUESTION_MARK":
            if pa.count("?") <= pb.count("?") or [x for x in pa if x != "?"] != [x for x in pb if x not in "?"][:len(
                    [x for x in pa if x != "?"])] or len(pa) > len(pb) + 1:
                return False, "question_rule_may_only_add_question_mark"
        elif r == "SENTENCE_BOUNDARY":
            if [x for x in pa if x != "."] != [x for x in pb if x != "."] or pa.count(".") <= pb.count("."):
                return False, "boundary_rule_may_only_insert_full_stop"
        elif r == "FILLER_PUNCT":
            if not any(PUNCT_RX.sub("", w).casefold() in FILLERS for w in before.split()):
                return False, "filler_punct_without_filler"
        return True, ""
    if r == "FILLER_AH_EH" and lang == "gu":
        return False, "gu_ah_eh_not_an_error"  # QC 29 Nov 2026: Gujarati ah/eh may stay as written
    if r == "FILLER_AH_EH":
        bw, aw = _words(before), _words(after)
        if len(bw) != len(aw):
            return False, "filler_rule_word_count"
        for x, y in zip(bw, aw):
            if x == y:
                continue
            xs, ys = PUNCT_RX.sub("", x), PUNCT_RX.sub("", y)
            if xs.casefold() not in ("ah", "eh") or ys != "uh" or PUNCT_RX.findall(x) != PUNCT_RX.findall(y):
                return False, "filler_ah_eh_shape"
        return True, ""
    if r == "FILLER_ALLOWED_SET":
        bw, aw = _words(before), _words(after)
        if len(bw) != len(aw):
            return False, "filler_rule_word_count"
        for x, y in zip(bw, aw):
            if x == y:
                continue
            xs, ys = PUNCT_RX.sub("", x).casefold(), PUNCT_RX.sub("", y)
            if _lexicon_map().get(xs) != ys or PUNCT_RX.findall(x) != PUNCT_RX.findall(y):
                return False, "filler_map_violated"
        return True, ""
    if r == "AFFIRMATION_NOT_FILLER":
        bw, aw = _words(before), _words(after)
        if len(bw) != len(aw):
            return False, "affirmation_word_count"
        target = AFFIRM.get(lang)
        changed = 0
        for x, y in zip(bw, aw):
            if x == y:
                continue
            xs, ys = PUNCT_RX.sub("", x).casefold(), PUNCT_RX.sub("", y)
            if xs not in ("ah", "huh") or ys not in (target, AFFIRM["hi"]):
                return False, "affirmation_shape"
            if PUNCT_RX.findall(x) != PUNCT_RX.findall(y):
                return False, "affirmation_changed_punct"
            changed += 1
        return (True, "") if changed else (False, "noop")
    if r in SCRIPT:
        bw, aw = _words(PUNCT_RX.sub(" ", before)), _words(PUNCT_RX.sub(" ", after))
        if len(bw) != len(aw):
            return False, "script_rule_word_count"
        changed = 0
        for x, y in zip(bw, aw):
            if x == y:
                continue
            if x.casefold() == y.casefold():
                continue
            # x has Indic letters typed for an English word; y = Latin (+ same Indic suffix kept)
            lat = "".join(LATIN_WORD.findall(y))
            ind_y = "".join(INDIC_RX.findall(y))
            ind_x = "".join(INDIC_RX.findall(x))
            if not lat or not ind_x:
                return False, "script_rule_not_indic_to_latin"
            if ind_y and not ind_x.endswith(ind_y):
                return False, "script_rule_changed_suffix"
            stem = ind_x[:len(ind_x) - len(ind_y)] if ind_y else ind_x
            if not sounds_same(stem + "".join(LATIN_WORD.findall(x)), lat):
                return False, "script_rule_not_same_sound(translation?)"
            changed += 1
        return (True, "") if changed else (False, "noop")
    if r == "DR_TO_DOCTOR":
        if not re.search(r"\bDr\b", before) or re.sub(r"\bDr\.?(?=\s|$)", "Doctor", before) != after:
            return False, "dr_to_doctor_shape"
        return True, ""
    if r == "NUM_UNDER3_WORDS" and re.search(r"\[[^\]]*\]\{\d{1,2}\}", before):
        # RT: anatomical segment [three]{3} -> three (drop the pair, keep the spoken word)
        m = re.search(r"\[([^\]]*)\]\{(\d{1,2})\}", before)
        if en_number_value(m.group(1)) != int(m.group(2)):
            return False, "num_pair_value_mismatch"
        if before[:m.start()] + m.group(1) + before[m.end():] != after:
            return False, "num_pair_drop_shape"
        return True, ""
    if r == "NUM_UNDER3_WORDS":
        # digits -> English words of the same value, only next to English (Latin) context
        m = list(re.finditer(r"(?<![\w.])(\d{1,2})(?![\w.])", before))
        if len(m) != 1:
            return False, "num_words_needs_one_number"
        pre, post = before[:m[0].start()], before[m[0].end():]
        if not (after.startswith(pre) and after.endswith(post)):
            return False, "num_words_changed_context"
        word = after[len(pre):len(after) - len(post)] if post else after[len(pre):]
        if en_number_value(word) != int(m[0].group(1)):
            return False, "num_words_value_mismatch"
        nb = re.search(r"([A-Za-z]+)\W*$", pre)
        na = re.search(r"^\W*([A-Za-z]+)", post)
        if not (nb or na):
            return False, "num_words_language_unknown(audio)"
        return True, ""
    if r in FORMAT_SPOKEN_KEPT:
        if not re.search(r"[\[\]{}]", before + after):
            return False, "format_rule_without_brackets"
        if re.sub(r"[\[\]{}]", "", before) == re.sub(r"[\[\]{}]", "", after) and core(before) == core(after) \
                and "".join(re.findall(r"\{[^{}]*\}", before)) == "".join(re.findall(r"\{[^{}]*\}", after)) \
                and before.count("[") == after.count("["):
            return False, "format_rule_no_bracket_change"
        if core(before) != core(after):
            if r in ("DOUBLE_REP_SAID_AS_WORD", "DOUBLE_REP_IDENTICAL_SIDES"):
                desired = "".join(re.findall(r"\{([^{}]*)\}", before))
                if core(after) not in (core(before), re.sub(r"[\s.,?!;:]", "", desired).casefold()
                                       + core(re.sub(r"\[[^\]]*\]\{[^}]*\}", "", before))):
                    return False, "pair_drop_changed_words"
            else:
                return False, "format_rule_changed_spoken_words"
        if not new_pairs_values_ok(before, after, lang):
            return False, "new_pair_value_differs_from_spoken_number"
        if INDIC_RX.sub("", "".join(re.findall(r"\{([^{}]*)\}", after))) != "".join(re.findall(r"\{([^{}]*)\}", after)):
            return False, "desired_side_contains_indic"
        return True, ""
    if r in SPELLING:
        inside = r"\[([^\]]*)\]" if r == "SPOKEN_SIDE_VERBATIM" else r"\{([^}]*)\}"
        if re.sub(inside, "", before) != re.sub(inside, "", after):
            return False, "spelling_change_outside_its_bracket_side"
        if INDIC_RX.findall(before) != INDIC_RX.findall(after):
            return False, "spelling_rule_changed_indic"
        bw, aw = LATIN_WORD.findall(spoken(before)), LATIN_WORD.findall(spoken(after))
        if len(bw) != len(aw):
            return False, "spelling_rule_word_count"
        for x, y in zip(bw, aw):
            if x.casefold() == y.casefold():
                continue
            if RT_RESPELL.get(x.casefold()) == y.casefold():
                continue
            if x[0].casefold() != y[0].casefold() or fuzz.ratio(x.casefold(), y.casefold()) < 70:
                return False, "spelling_rule_not_a_respelling"
        return True, ""
    return False, "no_shape_defined"
