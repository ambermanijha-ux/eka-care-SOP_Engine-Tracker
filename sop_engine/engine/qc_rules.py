"""QC-approved SOP rules (decision sheet answered 29 Nov 2026: Gujarati QC lead + Telugu QC lead).
The QC answers are the source of truth where older SOP notes / rules disagree.

Buckets
  CODE RULE   deterministic, applied every time, behind the guards (punctuation / spacing / case / filler only)
  AUDIO FLAG  never applied; written to `audio_flags` with a severity, scored in its own bucket
  NOT AN ERROR / UNDECIDED  never edited, never counted

Code rules here (all rule ids are rulebook ids):
  SUFFIX_JOIN_ENGLISH   English word + approved suffix -> glued        (QC A5)
  SUFFIX_JOIN_BRACKET   [..]{..} + approved suffix -> glued            (QC A6)
  TELUGU_U_SUFFIX       a typed Telugu ఉ after an English word -> glued; never inserted (QC C)
  SUFFIX_JOIN_NATIVE    Gujarati word + થી માં નો ની નું નાં -> glued   (QC B; ને/ના after a Gujarati word are
                        mostly the tag "right?/and" and "no/not" -> left to the LLM path with a justification)
  SPLIT_EXCEPTIONS      English name glued to an honorific -> split (Doctorસાહેબ -> Doctor સાહેબ) (QC A7)
  FILLER_AH_EH (te)     Telugu ah/eh never stays: mid-sentence ah -> uh in code; reply-position ah goes to the
                        judge ("yes/okay" -> ఆ, else uh); eh -> uh           (QC C)
  COMMA_LIST            commas between 2+ adjacent dictionary medical terms (noun-list safety guard) (QC A4)
  FILLER_PUNCT (gu)     a Gujarati transcript ending in a filler gets a full stop (QC D3)
Audio flags (severity minor): comma after a mid-sentence filler (D1), filler between two sentences (D2),
  filler at transcript start/end where punctuation depends on audio (D3; all of Telugu D3).

TODO(QC, open): Gujarati - when may ah/eh stay? (left untouched, not an error)
TODO(QC, open): Gujarati - confirm commas between clauses are flag-only.
TODO(QC, open): Telugu Q2.3 filler at start/end (flag only), Q3.2 list scope (noun lists only),
                Q4.5 which honorifics stay separate (గారు provisional).
TODO(QC, open): Telugu mid-sentence `ah` before a noun can be the word ఆ ("that"); QC rule makes it uh."""
from __future__ import annotations

import re

from engine.tokens import FILLERS

_PROT = re.compile(r"\[[^\[\]]*\]\{[^{}]*\}|\{[^{}]*\}|\[[^\[\]]*\]|<[^<>]+>")
P_END = re.compile(r"[.,?!;:]+$")

GU_JOIN_ALWAYS = ("થી", "માં", "નો", "ની", "નું", "નાં")
GU_JOIN_AFTER_ENGLISH = ("ને", "ના")          # user-approved: only after an English word or a bracket pair
GU_SUFFIXES = GU_JOIN_ALWAYS + GU_JOIN_AFTER_ENGLISH
TE_SUFFIXES = ("లో", "కి", "కు", "ని", "ను", "తో", "గా", "ఉ")  # user-approved list; ది dropped ("the")
UNDECIDED_JOIN = {"માટે", "જ"}
GU_SUFFIX_SUGGEST = ("વાળો", "વાળી", "વાળા", "વાળું")  # not on the QC list: suggested after English / brackets, never applied               # QC: not on the approved list -> suggestions only
HONORIFICS = ("ભાઈ", "બેન", "બહેન", "ભાભી", "સાહેબ", "સાબ", "साहब", "साब", "గారు", "అన్న", "అక్క")
# ના after an English word followed by a verb is the negation "not" (Stamina ના રહે): never glued in code
GU_NEG_VERBS = ("રહે", "રહેવું", "કરો", "કરવું", "કરશો", "કરતા", "કરતાં", "થાય", "થવું", "થશે", "આવે", "આવો", "આવવું",
                "આવતું", "જાય", "જવું", "જાવ", "લો", "લેવું", "લેશો", "લેતા", "ખાવ", "ખાવું", "ખાતા", "પીવો", "પીવું",
                "સૂવું", "હોય", "ગમે", "પડે", "દેખાય", "મળે", "ચાલે", "પાડો", "પાડતા", "આપો", "આપવું", "બોલો")
DISCOURSE_EN = {"okay", "ok", "right", "yes", "no", "so", "and", "but", "sir", "madam", "mam", "ma'am", "please",
                "fine", "good", "sorry", "thank", "thanks", "like", "actually", "also", "then"}
ALL_FILLERS = set(FILLERS) | {"ah", "eh", "um", "uhm", "hm", "mm", "mhm", "uhh", "ahh", "umhmm", "hmmm"}
LIST_CATS = {"diagnosis", "finding", "drug", "drug_class_therapy", "test", "procedure"}


def _prot(text):
    return [m.span() for m in _PROT.finditer(text)]


def _inside(prot, a, b):
    return any(s < b and a < e for s, e in prot)


def _edit(rule, before, after, a, reason, **kw):
    return {"rule_id": rule, "before": before, "after": after, "char_start": a, "stage": "code",
            "confidence": 1.0, "reason": reason, **kw}


# ───────────────────────────── joins (QC A5, A6, A7, B, C) ─────────────────────────────
def join_edits(text: str, lang: str) -> list[dict]:
    if lang not in ("gu", "te"):
        return []
    sfx = GU_SUFFIXES if lang == "gu" else TE_SUFFIXES
    prot = _prot(text)
    out = []
    # previous token: a [..]{..} pair (+glued suffix) or a plain token; then ONE space; then the suffix token
    rx = re.compile(r"(\[[^\[\]]*\]\{[^{}]*\}\S*|(?<!\S)[^\s\[\]{}<>]+) (" + "|".join(sfx) + r")(?=[\s.,?!;:]|$)")
    pos = 0
    while True:
        m = rx.search(text, pos)
        if not m:
            break
        pos = m.start(2)
        prev, suf = m.group(1), m.group(2)
        a = m.start(1)
        if P_END.search(prev):                      # punctuation between: a new clause, not a suffix
            continue
        if prev.endswith("}"):
            kind = "SUFFIX_JOIN_BRACKET"
        else:
            if _inside(prot, a, m.end(2)):
                continue
            last = prev[-1]
            if re.match(r"[A-Za-z]", last):
                w = re.sub(r"[^A-Za-z']", "", prev).casefold()
                if w in ALL_FILLERS or w in DISCOURSE_EN:   # "umm માં", "okay ને" are not word + suffix
                    continue
                kind = "TELUGU_U_SUFFIX" if suf == "ఉ" else "SUFFIX_JOIN_ENGLISH"
            elif lang == "gu" and re.match(r"[઀-૿]", last) and suf in GU_JOIN_ALWAYS:
                kind = "SUFFIX_JOIN_NATIVE"
            else:
                continue                            # ને/ના after a Gujarati word, Telugu after Telugu: LLM path
        rest = text[m.end(2):]
        if lang == "gu" and suf in GU_JOIN_AFTER_ENGLISH:
            if re.match(r"[,?!;:]", rest):          # "BP ના?", "okay ને," = tag / "no" ("PCOD ના." = postposition)
                continue
            nxt = re.match(r"\s+(\S+)", rest)
            if suf == "ના" and nxt and P_END.sub("", nxt.group(1)) in GU_NEG_VERBS:
                continue                            # "Stamina ના રહે" = "won't stay": negation
        out.append(_edit(kind, f"{prev} {suf}", f"{prev}{suf}", a, "suffix/postposition is written glued (QC A5/A6/B)"))
    return out


NUM_WORDS = {"gu": ("એક", "બે", "ત્રણ", "ચાર", "પાંચ", "છ", "સાત", "આઠ", "નવ", "દસ", "અગિયાર", "બાર", "પંદર", "વીસ"),
             "te": ("ఒక", "ఒకటి", "రెండు", "మూడు", "నాలుగు", "ఐదు", "ఆరు", "ఏడు", "ఎనిమిది", "తొమ్మిది", "పది")}


def join_suggestions(text: str, lang: str) -> list[dict]:
    if lang != "gu":
        return []
    prot, out = _prot(text), []
    rx = re.compile(r"(\[[^\[\]]*\]\{[^{}]*\}\S*|(?<!\S)[A-Za-z][^\s\[\]{}<>]*) (" + "|".join(GU_SUFFIX_SUGGEST)
                    + r")(?=[\s.,?!;:]|$)")
    for m in rx.finditer(text):
        prev = m.group(1)
        if P_END.search(prev) or (not prev.endswith("}") and _inside(prot, m.start(), m.end())):
            continue
        if not prev.endswith("}") and not re.search(r"[A-Za-z]$", prev):
            continue
        kind = "SUFFIX_JOIN_BRACKET" if prev.endswith("}") else "SUFFIX_JOIN_ENGLISH"
        out.append(_edit(kind, f"{prev} {m.group(2)}", f"{prev}{m.group(2)}", m.start(1),
                         "suffix not on the QC-approved list: glue if it is a suffix (suggestion only)",
                         advisory=True, severity="minor"))
    return out


def split_honorific_edits(text: str, lang: str = "") -> list[dict]:
    """QC A7: name + honorific and number word + English noun always stay separate."""
    out, prot = [], _prot(text)
    nums = NUM_WORDS.get(lang, ())
    if nums:
        for m in re.finditer(r"(?<!\S)(" + "|".join(nums) + r")([A-Za-z][A-Za-z']*)(?=[\s.,?!;:]|$)", text):
            if not _inside(prot, m.start(), m.end()):
                out.append(_edit("SPLIT_EXCEPTIONS", m.group(0), f"{m.group(1)} {m.group(2)}", m.start(),
                                 "number word + English noun stays separate (QC A7)"))
    for m in re.finditer(r"(?<![^\s])([A-Za-z][A-Za-z'.]*)(" + "|".join(HONORIFICS) + r")(?=[\s.,?!;:]|$)", text):
        if _inside(prot, m.start(), m.end()):
            continue
        out.append(_edit("SPLIT_EXCEPTIONS", m.group(0), f"{m.group(1)} {m.group(2)}", m.start(),
                         "name + honorific stays separate (QC A7)"))
    return out


# ───────────────────────────── Telugu ah / eh (QC C) ─────────────────────────────
def te_ah_split(text: str):
    """Returns (code_edits, judge_candidates). Mid-sentence ah with no punctuation on either side -> uh in code;
    eh -> uh always; ah at a sentence start / after ? or , / with its own punctuation -> judge candidate."""
    prot = _prot(text)
    code, cand = [], []
    for m in re.finditer(r"(?<![\w\[\]{}<>'-])([Aa]h|[Ee]h)(?![\w\]}>'-])", text):
        a, b = m.span(1)
        if _inside(prot, a, b):
            continue
        w = m.group(1)
        pre = text[:a].rstrip()
        own = text[b:b + 1]
        if w.casefold() == "eh":
            code.append(_edit("FILLER_AH_EH", w, "uh", a, "Telugu eh may never stay: hesitation -> uh (QC C)"))
            continue
        nxt = re.match(r"\s*\S", text[b:])
        mid = pre and pre[-1] not in ".?!,;:" and own not in ".,?!;:" and nxt
        if mid:
            code.append(_edit("FILLER_AH_EH", w, "uh", a, "Telugu hesitation ah -> uh (QC C)"))
        else:
            cand.append({"rule_id": "AFFIRMATION_NOT_FILLER", "before": w, "char_start": a})
    return code, cand


def te_ah_resolve(text: str, cand: list[dict], decide) -> list[dict]:
    """decide(edit) -> (is_yes: bool, reason). Every candidate becomes ఆ (yes/okay) or uh: ah never stays."""
    out = []
    for c in cand:
        yes, why = decide({**c, "after": "ఆ"})
        if yes:
            out.append(_edit("AFFIRMATION_NOT_FILLER", c["before"], "ఆ", c["char_start"],
                             f"ah is a 'yes/okay' reply -> ఆ (judge: {why})"))
        else:
            out.append(_edit("FILLER_AH_EH", c["before"], "uh", c["char_start"],
                             "Telugu ah is not a 'yes' reply -> uh (QC C)" + (f" (judge: {why})" if why else "")))
    return out


def gu_yes_candidates(text: str) -> list[dict]:
    """Gujarati ah/huh in a reply position (text start, after ? or .) followed by a comma or word: may be "yes" (હા).
    Only the judge may change it, with a justification (QC B); otherwise it is left as typed."""
    prot, out = _prot(text), []
    for m in re.finditer(r"(?<![\w\[\]{}<>'-])([Aa]h|[Hh]uh)(?![\w\]}>'-])", text):
        a, b = m.span(1)
        if _inside(prot, a, b):
            continue
        pre = text[:a].rstrip()
        if (not pre or pre[-1] in ".?!") and text[b:b + 1] in (",", " ", "."):
            out.append({"rule_id": "AFFIRMATION_NOT_FILLER", "before": m.group(1), "after": "હા", "char_start": a})
    return out


# ───────────────────────────── list commas (QC A4) ─────────────────────────────
def list_comma_edits(text: str) -> list[dict]:
    """Insert a comma between two adjacent dictionary medical terms separated only by one space (both outside
    brackets). Only nouns from the capitalise dictionary count as list items; clause commas are never inserted."""
    from engine.medterms import _dict
    cap, _, _, rx, _ = _dict()
    prot = _prot(text)
    spans = []
    for m in rx.finditer(text):
        if _inside(prot, *m.span()):
            continue
        cat = cap[m.group(0).casefold()][1]
        if cat in LIST_CATS:
            spans.append((m.start(), m.end(), m.group(0), cat))
    out = []
    for (a1, b1, t1, c1), (a2, b2, t2, c2) in zip(spans, spans[1:]):
        if text[b1:a2] != " ":
            continue
        if {c1, c2} <= {"drug", "drug_class_therapy"}:  # "Tenofovir Alafenamide", "Augmentin Antibiotic": one name
            continue
        out.append(_edit("COMMA_LIST", f"{t1} {t2}", f"{t1}, {t2}", a1,
                         "list items (medical terms) are separated by commas (QC A4)"))
    return out


# ───────────────────────────── fillers at the edges (QC D3) ─────────────────────────────
def gu_final_filler_stop(text: str) -> list[dict]:
    m = re.search(r"(?<!\S)([A-Za-z]+)\s*$", text)
    if m and m.group(1).casefold() in FILLERS:
        return [_edit("FILLER_PUNCT", m.group(1), m.group(1) + ".", m.start(1),
                      "a Gujarati transcript ending in a filler gets a full stop (QC D3)")]
    return []


# ───────────────────────────── audio flags (QC D) ─────────────────────────────
def filler_audio_flags(text: str, lang: str) -> list[dict]:
    """Punctuation around fillers that depends on hearing a pause: flagged, never applied (severity minor)."""
    from engine.punctuation import filler_comma_edits
    prot = _prot(text)
    flags = []
    for e in filler_comma_edits(text):                                   # D1 (and D3 comma after a start filler)
        a = e["char_start"]
        pre = text[:a].rstrip()
        if pre.endswith(","):                                            # D2: ", hmm X" may be its own sentence
            why = "filler between two clauses: if heard as separate, write `. hmm. ` (QC D2)"
        elif not pre:
            why = "filler at the start of the transcript: comma depends on the audio (QC D3)"
        else:
            why = "comma after a mid-sentence filler only if a pause is heard (QC D1)"
        flags.append({**e, "kind": "audio_flag", "severity": "minor", "reason": why})
    for m in re.finditer(r"(?<=\S), ([A-Za-z]+)([,.])(?= \S|$)", text):  # D2: "…, hmm, X" may be its own sentence
        if m.group(1).casefold() in FILLERS and not _inside(prot, *m.span(1)):
            flags.append(_edit("FILLER_PUNCT", ", " + m.group(1) + m.group(2), ". " + m.group(1) + ".", m.start(),
                               "filler between two clauses: if heard as separate, write `. hmm. ` (QC D2)",
                               kind="audio_flag", severity="minor"))
    for m in re.finditer(r"([.?!]) ([A-Za-z]+),(?= \S)", text):          # D2: "…? uh, X" may be its own sentence
        if m.group(2).casefold() in FILLERS and not _inside(prot, *m.span(2)):
            flags.append(_edit("FILLER_PUNCT", m.group(2) + ",", m.group(2) + ".", m.start(2),
                               "filler after a sentence end: if heard as separate, write `uh.` (QC D2)",
                               kind="audio_flag", severity="minor"))
    if lang == "te":                                                     # D3 Telugu: start/end filler -> flag only
        m = re.search(r"(?<!\S)([A-Za-z]+)\s*$", text)
        if m and m.group(1).casefold() in FILLERS and not _inside(prot, *m.span(1)):
            flags.append(_edit("FILLER_PUNCT", m.group(1), m.group(1) + ".", m.start(1),
                               "transcript ends with a filler: full stop depends on the audio (QC D3, Telugu open)",
                               kind="audio_flag", severity="minor"))
    return flags
