"""rule_id -> reviewer-style category, plus comment-heading normaliser.
Category surface strings follow the QC reviewers' own vocabulary (learned from train
comments; see eval/label_diffs.py::learn_vocab)."""
from __future__ import annotations

import re

RULE_CATEGORY = {
    # spacing / joining
    "WS_DOUBLE_SPACE": "Extra space", "WS_SPACE_BEFORE_PUNCT": "Extra space", "WS_SPACE_AFTER_PUNCT": "Spacing",
    "WS_LINEBREAK": "Spacing", "WS_TRIM": "Extra space", "BRACKET_PAIR_SPACING": "Spacing",
    "BRACKET_JUNCTION": "Spacing", "BRACE_INNER_SPACE": "Spacing", "BRACE_NUM_UNIT_SPACE": "Spacing",
    "SUFFIX_JOIN_ENGLISH": "combined word", "SUFFIX_JOIN_BRACKET": "combined word", "SUFFIX_JOIN_NATIVE": "combined word",
    "TELUGU_U_SUFFIX": "combined word", "SPLIT_EXCEPTIONS": "Spacing",
    # caps
    "CAPS_MEDICAL": "Caps", "CAPS_MONTH": "Caps", "LOWER_NON_MEDICAL": "Caps", "SENT_START_CAP": "Caps",
    "DATE_SPOKEN_CASE": "Caps",
    # fillers
    "FILLER_AH_EH": "filler error", "FILLER_LOWERCASE": "filler error", "FILLER_ALLOWED_SET": "filler error",
    "AFFIRMATION_NOT_FILLER": "filler error",
    # punctuation
    "FILLER_PUNCT": "Punctuation", "QUESTION_MARK": "Question mark", "COMMA_LIST": "Comma missed",
    "SENTENCE_BOUNDARY": "Punctuation", "DANDA_TO_STOP": "Punctuation", "DICTATION_MODE": "Punctuation",
    # bracket / number formats
    "BRACKET_NOTATION": "Double Representation", "BRACKET_BROKEN": "Double Representation",
    "DOUBLE_REP_DRUG_LETTERS": "Double Representation", "DOUBLE_REP_STRENGTH_SEPARATE": "Double Representation",
    "DOUBLE_REP_SAME_CODE": "Double Representation", "DOUBLE_REP_TEST_FULL": "Double Representation",
    "DOUBLE_REP_NO_GLUE": "Double Representation", "DOUBLE_REP_SAID_AS_WORD": "Double Representation",
    "DOUBLE_REP_IDENTICAL_SIDES": "Double Representation", "ACRONYM_SPACED": "Double Representation",
    "UNITS": "Double Representation",
    "NUM_3PLUS_ANNOTATE": "Number format", "NUM_UNDER3_CLINICAL": "Number format", "NUM_UNDER3_WORDS": "SOP not followed",
    "DATE_FORMAT": "Number format", "DATE_BRACE_FORMAT": "Number format", "TIME_FORMAT": "Number format",
    "TIME_BRACE_FORMAT": "Number format", "DECIMAL_LEADING_ZERO": "Number format", "DIM_X_FORMAT": "Number format",
    "DIMENSIONS": "Number format", "GRADE_STAGE_CLASS": "Number format", "RANGE_NOTATION": "Number format",
    "MINUS_U2212": "Number format", "SYMBOL_PLUS": "Number format", "OBGY_FORMATS": "Number format",
    "ONCOLOGY_FORMATS": "Number format", "OPHTHAL_FORMATS": "Number format", "SPINE_TOOTH_MISC": "Number format",
    "DOSAGE_SCHEDULE": "Number format", "HEIGHT_TEMP_RANGES": "Number format", "TEMPERATURE_FORMAT": "Number format",
    "SPOKEN_SIDE_VERBATIM": "Spell error", "BRAND_FORMAT": "Spell error", "DRUG_SPELLING": "flag",
    # language / script
    "ENGLISH_WORD_LATIN_SCRIPT": "code switch", "ENGLISH_MEDICAL_TERMS": "code switch",
    "PROPER_NOUN_ENGLISH": "code switch", "DR_TO_DOCTOR": "code switch", "EXAM_SOUNDS": "filler error",
    "IS_TAG_FORMAT": "Spacing",
    # audio
    "AUDIO_IS_PLACEMENT": "<is> missed", "AUDIO_MISHEARD": "Incorrect word", "AUDIO_MISSED": "missed word",
    "AUDIO_FILLER_PRESENCE": "filler missed", "AUDIO_PROSODY": "Punctuation",
}

# canonical comment categories (lower-case keys) -> (category, class)
_HEAD_RULES = [
    (r"<is>|\bis\b tag|place <is>", "<is>", "AUDIO"),
    (r"filler[s]? missed|missed filler|fillers missed|hmm wont come|extra hmm|filler missed in", "filler presence", "AUDIO"),
    (r"incorrect (word|sentence|tablet)|incorrect\b(?! filler)|not hearing|english audio|extra word|extra letter", "incorrect word", "AUDIO"),
    (r"missed (word|letter)|\bmissed\b(?!.*(comma|punct|filler))", "missed word", "AUDIO"),
    (r"small letter|filler.*(lower|small)", "filler case", "SOP"),
    (r"filler|\bah\b|\beh\b|\buh\b|uhuh|umhm|\bumm\b", "filler error", "SOP"),
    (r"double represent", "Double Representation", "SOP"),
    (r"cap|capital", "Caps", "SOP"),
    (r"combined|code switch", "combined word", "SOP"),
    (r"spac", "Spacing", "SOP"),
    (r"question", "Question mark", "SOP"),
    (r"comma|punct|full ?stop|fullstop", "Punctuation", "SOP"),
    (r"spell|hifen|hyphen|sop not followed|naught|nought", "Spell error", "SOP"),
]


def classify_comment_head(line: str) -> tuple[str, str] | None:
    low = line.lower()
    head = re.split(r"\s*(?:-+>|—>|->|:-|:|–| - | > )\s*", low, maxsplit=1)[0]
    for pat, cat, cls in _HEAD_RULES:
        if re.search(pat, head):
            return cat, cls
    for pat, cat, cls in _HEAD_RULES:  # keyword anywhere in the line
        if cls == "SOP" and re.search(r"(combined word|capital|caps\b|filler|comma|full ?stop|spacing|double represent)", low) \
                and re.search(pat, low):
            return cat, cls
    if "<is>" in low:
        return "<is>", "AUDIO"
    # bare "X > Y" / "X ---> Y": classify by what differs
    m = re.split(r"\s*(?:-+>| > )\s*", line, maxsplit=1)
    if len(m) == 2:
        a, b = m
        fa = re.sub(r"[\s.,?!]", "", a).casefold()
        fb = re.sub(r"[\s.,?!]", "", b).casefold()
        if fa == fb:
            return ("Punctuation" if re.sub(r"\s", "", a).casefold() != re.sub(r"\s", "", b).casefold() else "Caps"), "SOP"
        return "incorrect word", "AUDIO"
    return None


def split_comment(comment: str) -> list[dict]:
    """Split a free-text reviewer comment into entries with a heuristic (category, class)."""
    out = []
    for line in re.split(r"\n+", comment or ""):
        line = line.strip()
        if not line:
            continue
        m = re.split(r"\s*(?:-+>|—>|->|:-|:|–| - )\s*", line, maxsplit=1)
        snippet = m[1].strip() if len(m) > 1 else line
        r = classify_comment_head(line)
        if r is None and line.startswith("-") and out:  # continuation line inherits the previous category
            r = (out[-1]["category"], out[-1]["class"])
        out.append({"raw": line, "category": r[0] if r else "?", "class": r[1] if r else "?", "snippet": snippet})
    return out
