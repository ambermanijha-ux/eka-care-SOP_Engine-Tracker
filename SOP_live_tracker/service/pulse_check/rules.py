"""Deterministic checks of the Pulse LLM Check ruleset (Pulse_LLM_Check.md, sections 2-7).

Every check reads the ORIGINAL text and returns Findings anchored on it. A finding is either
  fix      (Major / Minor: the replacement goes into the corrected transcript), or
  confirm  (Check: shown to the annotator, never applied).
Only cases the text decides are fixed. Anything that needs the meaning or the audio is a confirm item, and
anything uncertain (e.g. a number word that cannot be converted safely) is a confirm item without a replacement.
The "Do NOT flag" list (section 7) is respected by construction; the matching guard is noted next to each check.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from rapidfuzz import fuzz

from service.pulse_check import lexicon as L
from service.pulse_check.numbers import (ALL_NUMBER_WORDS, EN_NUMBER_WORDS, MULT_WORDS, en_words, is_number_word,
                                         to_digits)

NAT = "઀-૿ఀ-౿‌‍"
NATC = f"[{NAT}]"
LATW = r"[A-Za-z][A-Za-z']*"
PAIR = re.compile(r"\[([^\[\]{}\n]*)\]\{([^{}\[\]\n]*)\}")
SENT_END = ".?!"


@dataclass
class Finding:
    rule: str
    kind: str                      # fix | confirm
    start: int | None
    end: int | None
    rep: str | None                # replacement of text[start:end]; None = nothing to apply
    qs: int | None                 # quoted span (what the annotator sees)
    qe: int | None
    msg: str
    severity: str | None = None    # override of the rule's severity
    prio: int = 0
    extra: dict = field(default_factory=dict)


# ------------------------------------------------------------------ text helpers
class Text:
    def __init__(self, t: str, lang: str):
        self.t, self.lang = t, lang
        prot = []
        for m in PAIR.finditer(t):
            prot.append((m.start(), m.end()))
        for rx in (r"\[[^\[\]\n]*\]", r"\{[^{}\n]*\}", r"<[^<>\n]*>", r"\(is\)",
                   r"\S+\.(?:com|in|care|org|net|co)\b\S*"):
            prot += [(m.start(), m.end()) for m in re.finditer(rx, t, re.I)]
        self.prot = sorted(prot)
        self.pairs = list(PAIR.finditer(t))

    def protected(self, a: int, b: int | None = None) -> bool:
        b = a + 1 if b is None else b
        return any(s < b and a < e for s, e in self.prot)

    def ctx(self, i: int) -> str:
        """'start' (clip start or after . ? !), 'is' (after an <is> tag), or 'mid'."""
        t = self.t
        j = i - 1
        while j >= 0 and t[j] in " \t\n[":
            j -= 1
        if j < 0:
            return "start"
        if t[j] in SENT_END:
            if t[j] == "." and re.search(r"(?:^|[\s(])(?:[A-Z]|Dr|Mr|Mrs|Ms|St|vs|etc|e\.g|i\.e)\.$", t[:j + 1]):
                return "mid"                                   # "H. pylori", "Dr. X" are not sentence ends
            if t[j] == "." and j > 0 and t[j - 1] == ".":
                return "mid"                                   # ellipsis
            return "start"
        if t[: j + 1].endswith("<is>"):
            return "is"
        return "mid"

    def latin_words(self):
        for m in re.finditer(rf"(?<![A-Za-z'{NAT}\-]){LATW}", self.t):
            if not self.protected(m.start(), m.end()):
                yield m

    def prev_token(self, i: int) -> str:
        m = re.search(r"(\S+)\s*$", self.t[:i])
        return m.group(1) if m else ""

    def next_token(self, i: int) -> str:
        m = re.match(r"\s*(\S+)", self.t[i:])
        return m.group(1) if m else ""


def _cap(w: str) -> str:
    return w[:1].upper() + w[1:]


def _keep_case(src: str, new: str) -> str:
    if src.isupper() and len(src) > 1:
        return new.upper()
    if src[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


def _is_latin(s: str) -> bool:
    return bool(re.search(r"[A-Za-z]", s))


def _is_native(s: str) -> bool:
    return bool(re.search(NATC, s))


def _tok_span(t: str, i: int, j: int) -> tuple[int, int]:
    """widen [i, j) to whole whitespace-separated tokens"""
    while i > 0 and not t[i - 1].isspace():
        i -= 1
    while j < len(t) and not t[j].isspace():
        j += 1
    return i, j


# ------------------------------------------------------------------ W: spacing, joins, script
def w1_spaces(T: Text) -> list[Finding]:
    t, out = T.t, []
    # space(s) before . , ? ! ; plus a missing space after it, as one fix ("hmm .Okay" -> "hmm. Okay")
    for m in re.finditer(r"(?<=\S)[ \t]+([.,?!])(?!\d)(?!\.)", t):
        if T.protected(m.start(1)):
            continue
        after = t[m.end():m.end() + 1]
        rep = m.group(1) + (" " if after and not after.isspace() and after not in SENT_END + ",\"'”’)" else "")
        qs, qe = _tok_span(t, m.start() - 1, m.end())
        out.append(Finding("W1", "fix", m.start(), m.end(), rep, qs, qe,
                           "no space before the punctuation mark" + (", one space after it" if rep.endswith(" ") else "") + ".", prio=1))
    # missing space after . , ? ! (not decimals, abbreviations, web addresses, ellipses)
    for m in re.finditer(rf"([.,?!])(?=[A-Za-z{NAT}\[<])", t):
        i = m.start()
        if T.protected(i) or (i > 0 and t[i - 1] in " \t") or re.search(r"(?:^|\s)[A-Za-z]\.$", t[:i + 1]) \
                or re.match(r"[a-z]\.", t[i + 1:i + 3]) or (i > 0 and t[i - 1] == "."):
            continue
        qs, qe = _tok_span(t, i, i + 1)
        out.append(Finding("W1", "fix", i + 1, i + 1, " ", qs, qe, "one space after the punctuation mark.", prio=1))
    # line breaks / tabs / double spaces -> one space; leading / trailing spaces removed
    for m in re.finditer(r"[ \t]*\n[ \t\n]*|\t+|[ ]{2,}", t):
        if m.start() == 0 or m.end() == len(t):
            continue
        qs, _ = _tok_span(t, max(0, m.start() - 1), m.start())
        _, qe = _tok_span(t, m.end(), m.end() + 1)
        out.append(Finding("W1", "fix", m.start(), m.end(), " ", qs, qe, "double space or line break → one space.", prio=2))
    for m in (re.match(r"^\s+", t), re.search(r"\s+$", t)):
        if m and m.group(0):
            out.append(Finding("W1", "fix", m.start(), m.end(), "", m.start(), m.end(), "no leading or trailing spaces.", prio=2))
    return out


def w2_glued(T: Text) -> list[Finding]:
    out = []
    for m in re.finditer(rf"(?<=[{NAT}])(?=[A-Za-z])", T.t):
        i = m.start()
        if T.protected(i - 1, i + 1) or T.t[i - 1] in "‌‍":
            continue
        qs, qe = _tok_span(T.t, i, i)
        out.append(Finding("W2", "fix", i, i, " ", qs, qe, "a native word and an English word are written apart."))
    return out


_SUFFIX_RX = {
    "gu": "|".join(sorted(L.GU_SUFFIXES, key=len, reverse=True)),
    "te": "|".join(sorted(L.TE_SUFFIXES, key=len, reverse=True)),
}


def w3_w5_suffix(T: Text) -> list[Finding]:
    """English word / name / '}' + space + suffix -> joined (W3). English word + ને -> confirm (W5)."""
    t, out = T.t, []
    sx = _SUFFIX_RX["gu"] + "|" + _SUFFIX_RX["te"]
    for m in re.finditer(rf"([A-Za-z]|\}})([ ]+)({sx}|ને)(?![{NAT}])", t):
        a, b = m.start(2), m.end(2)
        prev = T.prev_token(a)
        word = re.sub(r"^.*?([A-Za-z']+)$", r"\1", prev)
        if m.group(1) != "}" and (T.protected(m.start(1)) or word.lower() in L.ALL_FILLERS):
            continue
        if m.group(1) == "}" and not PAIR.search(prev):
            continue
        qs, qe = _tok_span(t, m.start(1), m.end(3))
        if m.group(3) == "ને":
            before = t[:a].split()
            low = word.lower()
            after_doctor = len(before) >= 2 and re.sub(r"\W", "", before[-2]) in ("Doctor", "Dr")
            known_term = low in L.CAPITALISE or low in L.AMBIGUOUS or low in L.OVERCAP or low in L.BODY_PARTS \
                or low in L.MONTHS or low in L.LATERALITY or any(low in m.split() for m in L.MULTIWORD) \
                or word in L.NOT_NAMES or word.isupper()
            named = word[:1].isupper() and m.group(1) != "}" and (after_doctor or (not known_term and T.ctx(
                m.start(1) - len(word) + 1) == "mid"))
            if named:
                out.append(Finding("W3", "fix", a, b, "", qs, qe, "ને after a name is written attached."))
            else:
                out.append(Finding("W5", "confirm", a, b, "", qs, qe,
                                   f"“ને” after an English word: attach it (“{word}ને”) only if it is the case marker, not “and”."))
            continue
        out.append(Finding("W3", "fix", a, b, "", qs, qe,
                           ("Gujarati" if re.match("[઀-૿]", m.group(3)) else "Telugu")
                           + " suffix attaches to the English word."))
    return out


def w4_honorific(T: Text) -> list[Finding]:
    out = []
    hon = "|".join(L.GU_HONORIFICS)
    suf = "|".join(sorted(L.GU_SUFFIXES | {"ને", "નો", "ના"}, key=len, reverse=True))
    for m in re.finditer(rf"(?<![A-Za-z])([A-Z][a-z]+)([ ]+)(?:{hon})(?:{suf})?(?![{NAT}])", T.t):
        if m.group(1) in L.NOT_NAMES or T.protected(m.start()):
            continue
        out.append(Finding("W4", "fix", m.start(2), m.end(2), "", m.start(), m.end(),
                           "name and honorific are written together" + ("; the suffix stays attached." if len(m.group(0)) > len(m.group(1)) + 1 + 3 and re.search(rf"(?:{suf})$", m.group(0)) else ".")))
    return out


def w6_plural(T: Text) -> list[Finding]:
    out = []
    for m in re.finditer(r"\[([^\[\]{}]*)\]\{([^{}]*)\}s(?![A-Za-z])", T.t):
        rep = f"[{m.group(1)} s]{{{m.group(2)}s}}"
        out.append(Finding("W6", "confirm", m.start(), m.end(), rep, m.start(), m.end(),
                           "a plural “s” after a pair: if the plural was spoken, put it inside the pair."))
    return out


def w7_w8_script(T: Text) -> list[Finding]:
    t, out = T.t, []
    table = {**L.NATIVE_ENGLISH, **L.NATIVE_PLACES}
    suf = "|".join(sorted(L.GU_SUFFIXES | L.TE_SUFFIXES | {"ને", "નો", "ના", "ની", "નું"}, key=len, reverse=True))
    stems = "|".join(sorted(map(re.escape, table), key=len, reverse=True))
    for m in re.finditer(rf"(?<![{NAT}])({stems})(‌?)((?:{suf})?)(?![{NAT}])", t):
        if T.protected(m.start()):
            continue
        stem, zw, sfx = m.group(1), m.group(2), m.group(3)
        eng = table[stem]
        if stem in L.NATIVE_PLACES:
            out.append(Finding("W8", "fix", m.start(), m.end(), eng + sfx, m.start(), m.end(),
                               "place names are typed in English letters" + ("; the suffix stays attached." if sfx else ".")))
        elif eng.startswith("["):
            out.append(Finding("W7", "fix", m.start(), m.end(), eng + sfx, m.start(), m.end(),
                               "an English acronym is typed in English letters with its pair.", severity="major"))
        else:
            out.append(Finding("W7", "fix", m.start(), m.end(), eng + sfx, m.start(), m.end(),
                               "English words are typed in English letters" + ("; the suffix stays attached." if sfx else ".")))
    return out


# ------------------------------------------------------------------ T: tags, Dr.
def t1_tags(T: Text) -> list[Finding]:
    t, out = T.t, []
    for m in re.finditer(r"<(?!is>)[^<>\n]*>(?:[^<>\n]*</[^<>\n]*>)?", t):
        a, b = m.start(), m.end()
        if re.fullmatch(r"<\s*is\s*>", m.group(0), re.I):
            out.append(Finding("T1", "fix", a, b, "<is>", a, b, "only <is> is allowed, in lowercase.", prio=-1))
            continue
        # remove the tag and one neighbouring space
        if b < len(t) and t[b] == " ":
            b += 1
        elif a > 0 and t[a - 1] == " ":
            a -= 1
        out.append(Finding("T1", "fix", a, b, "", m.start(), m.end(),
                           "not an SOP tag; only <is> is allowed (type <is> in its place if overlapping speech hides more "
                           "than 1–2 words, otherwise type the words heard).", prio=-1))
    for m in re.finditer(r"\(\s*is\s*\)", t, re.I):
        out.append(Finding("T1", "fix", m.start(), m.end(), "<is>", m.start(), m.end(), "the unclear-speech tag is <is>.", prio=-1))
    return out


def t2_dr(T: Text) -> list[Finding]:
    out = []
    for m in re.finditer(r"(?<![A-Za-z])[Dd]r\.?(?=\s*[A-Z])", T.t):
        if T.protected(m.start()):
            continue
        out.append(Finding("T2", "fix", m.start(), m.end(), "Doctor", m.start(), m.end(), "write “Doctor”, not “Dr.”."))
    return out


# ------------------------------------------------------------------ F: fillers
def f_fillers(T: Text) -> list[Finding]:
    t, out = T.t, []
    for m in re.finditer(r"(?<![A-Za-z\-'])([A-Za-z]+(?:-[A-Za-z]+)?)(?![A-Za-z\-'])", t):
        w = m.group(1)
        lw = w.lower()
        a, b = m.start(1), m.end(1)
        if T.protected(a, b):
            continue
        nxt = t[b:b + 1]
        if lw in L.NONSOP_FILLER_MAP or re.fullmatch(r"hm{3,}|um{3,}|uh{2,}|a+h+|e+h+", lw) and lw not in L.FILLERS:
            to = L.NONSOP_FILLER_MAP.get(lw) or ("hmm" if lw.startswith("h") else "umm" if lw.startswith("u") and "m" in lw else "uh")
            if lw in ("mm", "mmm"):
                prev = T.prev_token(a)
                if re.search(r"\d|\}$", prev) or prev.lower() in ALL_NUMBER_WORDS:
                    continue                                   # a unit (millimetre), not a filler
            if lw.startswith(("a", "e")) and T.ctx(a) == "start" and t[:a].rstrip().endswith("?"):
                out.append(Finding("F1", "confirm", a, b, "uh", a, b + (1 if nxt in ",." else 0),
                                   "“ah”/“eh” right after a question: type the yes-word (ఆ / હા) if it meant yes, otherwise “uh”."))
                continue
            out.append(Finding("F1", "fix", a, b, to, a, b + (1 if nxt in ",.?" else 0),
                               f"only uh, umm, hmm, umhm, uhuh, huh, tch are allowed"
                               + (" (if “ah” meant yes, type the yes-word ఆ / હા)." if lw.startswith("a") else ".")))
        elif lw in L.FILLERS and w != lw:
            out.append(Finding("F2", "fix", a, b, lw, a, b + (1 if nxt in ",.?" else 0),
                               "fillers are always lowercase, even at the start."))
    # native-script fillers
    nf = "|".join(sorted(L.NATIVE_FILLERS, key=len, reverse=True))
    for m in re.finditer(rf"(?<![{NAT}])({nf})(?![{NAT}])", t):
        if T.protected(m.start()):
            continue
        b = m.end()
        out.append(Finding("F1", "fix", m.start(), b, L.NATIVE_FILLERS[m.group(1)], m.start(), b + (1 if t[b:b + 1] in ",." else 0),
                           "fillers are always typed in English letters."))
    # huh right after a question, without its own "?"
    for m in re.finditer(r"\?\s+(huh)(?![A-Za-z])(?!\s*\?)", t):
        b = m.end(1)
        out.append(Finding("F4", "confirm", None, None, None, m.start(1), b + (1 if t[b:b + 1] in ",." else 0),
                           "right after a question – if the patient meant “yes”, type the yes-word (હા / ఆ); keep “huh” "
                           "only if it was a questioning sound."))
    # stretched exam sounds
    for m in re.finditer(r"(?<![A-Za-z])(a{3,}|e{3,}|oh{2,}|o{2,}h+)(?![A-Za-z])", t, re.I):
        if T.protected(m.start()):
            continue
        w = m.group(1)
        to = {"a": "aa", "e": "ee", "o": "oh"}[w[0].lower()]
        out.append(Finding("F5", "fix", m.start(), m.end(), _keep_case(w, to), m.start(), m.end(),
                           "a drawn-out exam sound is written “aa” / “ee” / “oh”."))
    for m in re.finditer(r"(આ){2,}|(ఆ){2,}", t):
        out.append(Finding("F5", "fix", m.start(), m.end(), m.group(0)[0], m.start(), m.end(),
                           "a drawn-out exam sound is written with one letter (આ / ఆ)."))
    return out


def p1_p2_filler_punct(T: Text) -> list[Finding]:
    """Fixed decision table (doc section 3): only a filler with NO punctuation after it is flagged."""
    t, out = T.t, []
    ftoks = L.FILLERS | set(L.NONSOP_FILLER_MAP)
    toks = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", t)]
    i = 0
    while i < len(toks):
        s, e, w = toks[i]
        if w.lower() not in ftoks or T.protected(s, e):
            i += 1
            continue
        run = [i]
        while run[-1] + 1 < len(toks) and toks[run[-1] + 1][2].lower() in ftoks:
            run.append(run[-1] + 1)
        j = run[-1] + 1
        nxt = toks[j][2] if j < len(toks) else ""
        last = toks[run[-1]]
        edits = []                                           # (insert position, mark)
        for k in run[:-1]:
            edits.append((toks[k][1], ","))
        if nxt and not nxt.lower().startswith("<is>") and not nxt[0] in ".,?!":
            lw = last[2].lower()
            prev = t[:toks[run[0]][0]].rstrip()
            stand_alone = lw in ("uhuh", "umhm") and prev.endswith("?") and not re.match(r"[a-z]", nxt)
            edits.append((last[1], "." if stand_alone else ","))
        if edits:
            a, b = toks[run[0]][0], last[1]
            seg = t[a:b]
            new = seg
            for pos, mark in sorted(edits, reverse=True):
                new = new[:pos - a] + mark + new[pos - a:]
            qe = toks[j][1] if j < len(toks) and any(p == last[1] for p, _ in edits) else b
            if len(run) > 1:
                msg = "a comma after each repeated filler."
                rule = "P2"
            elif edits[-1][1] == ".":
                msg, rule = "uhuh/umhm right after a “?” is a stand-alone reply: full stop.", "P1"
            else:
                msg, rule = "a filler with no punctuation gets a comma.", "P1"
            if len(edits) == 1:
                # a zero-width insert after the filler, so a filler-spelling fix (F1/F2) on the same word still applies
                pos, mark = edits[0]
                out.append(Finding(rule, "fix", pos, pos, mark, a, qe, msg, prio=3))
            else:
                # a run: one fix; filler spellings inside the run are normalised here (F1/F2 on them would overlap)
                norm = re.sub(r"\S+", lambda w: L.NONSOP_FILLER_MAP.get(w.group().lower(), w.group().lower()), seg)
                if norm != seg:
                    # rebuild: normalised fillers joined by ", " plus the final mark
                    ws = norm.split()
                    new = ", ".join(ws) + (edits[-1][1] if edits[-1][0] == last[1] and len(edits) == len(run) else "")
                    msg += " Fillers are only uh, umm, hmm, umhm, uhuh, huh, tch."
                    out.append(Finding(rule, "fix", a, b, new, a, qe, msg, prio=-3, severity="major"))
                else:
                    out.append(Finding(rule, "fix", a, b, new, a, qe, msg, prio=3))
        i = j
    return out


# ------------------------------------------------------------------ P: punctuation
def p3_duplicate(T: Text) -> list[Finding]:
    out = []
    for m in re.finditer(r"\?\.|\.,|,,|(?<!\.)\.\.(?!\.)", T.t):
        if T.protected(m.start()):
            continue
        qs, qe = _tok_span(T.t, m.start(), m.end())
        qe = min(len(T.t), qe)
        nxt = T.next_token(m.end())
        out.append(Finding("P3", "fix", m.start(), m.end(), m.group(0)[0], qs, qe + (1 + len(nxt) if nxt else 0),
                           "one punctuation mark only."))
    return out


def p4_clip_end(T: Text) -> list[Finding]:
    t = T.t.rstrip()
    if not t or t[-1] in SENT_END or t.endswith(">") or t.endswith("}") and False:
        return []
    m = re.search(r"(\S+)\s+(\S+)$", t) or re.search(r"(\S+)$", t)
    last = re.sub(r"[,;:]$", "", t.split()[-1])
    if last.lower() in L.ALL_FILLERS:
        return []
    sent = re.split(r"[.?!]\s", t)[-1]
    if re.search(r"(?:^|\s)(?:જે|જ્યારે)(?:\s|$)", sent) and last not in ("છે", "નથી"):
        return []
    if last not in L.COMPLETE_ENDERS:
        return []
    a = len(t) - 1 if t[-1] in ",;:" else len(t)
    return [Finding("P4", "confirm", a, len(t), ".", m.start(), len(t),
                    f"clip ends on a complete sentence – add “.” (or “?” if it was asked) after “{m.group(0)}”.")]


_EN_Q = re.compile(r"^(?:(?:so|and|okay|ok|but|then)\s*,?\s+)?(?:(?:is|are|do|does|did|can|could|have|has|will|would|"
                   r"should|was|were|shall)\s+(?:you|it|there|the|he|she|they|we|your|this|that|i|his|her|any|all|my)\b"
                   r"|(?:what|why|how|when|where|who|which|whom|whose)\s+(?:is|are|do|does|did|can|could|will|would|"
                   r"should|has|have)\s+(?:you|the|it|he|she|they|we|your|this|that|i|my|his|her|there)\b)", re.I)


def p5_question(T: Text) -> list[Finding]:
    t, out = T.t, []
    for m in re.finditer(r"[^.?!]+\.", t):
        s = m.group(0)
        lead = len(s) - len(s.lstrip())
        body = s.strip()[:-1]
        words = body.split()
        if not words:
            continue
        last = words[-1].strip(",")
        q = False
        if re.search(NATC, last):
            if last in L.TE_RHETORICAL:
                continue
            q = last in L.TE_QUESTION_WORDS or bool(re.search(L.TE_QUESTION_END, last))
        elif _EN_Q.match(body):
            q = True
        if q:
            a = m.start() + lead
            out.append(Finding("P5", "confirm", m.end() - 1, m.end(), "?", a, m.end(),
                               f"“{s.strip()}” – it reads as a question; use “?” if it was asked."))
    return out


def p6_dictated(T: Text) -> list[Finding]:
    out = []
    for m in re.finditer(r"(?<=[,.]) (\?)(?=\s|$)", T.t):
        qs, _ = _tok_span(T.t, m.start() - 1, m.start())
        out.append(Finding("P6", "fix", m.start(1), m.end(1), "query.", qs, m.end(),
                           "dictated punctuation is typed as a word (“query”), never as a symbol."))
    return out


def p7_lists(T: Text) -> list[Finding]:
    out = []
    terms = L.LIST_TERMS
    ws = list(T.latin_words())
    i = 0
    while i < len(ws):
        j = i
        while j + 1 < len(ws) and ws[j + 1].start() == ws[j].end() + 1 and ws[j + 1].group().lower() in terms \
                and ws[j].group().lower() in terms:
            j += 1
        if j > i:
            phrase = " ".join(w.group().lower() for w in ws[i:j + 1])
            if phrase not in L.MULTIWORD and not any(p in phrase for p in L.MULTIWORD):
                a, b = ws[i].start(), ws[j].end()
                rep = ", ".join(w.group() for w in ws[i:j + 1])
                out.append(Finding("P7", "confirm", a, b, rep, a, b,
                                   "a spoken list: commas between the items, if they were said as a list."))
        i = j + 1
    return out


# ------------------------------------------------------------------ C: capitalisation
def c_rules(T: Text) -> list[Finding]:
    t, out = T.t, []
    ws = list(T.latin_words())
    lows = [w.group().lower() for w in ws]
    covered: set[int] = set()
    # C6 multi-word terms first (any main word lowercase -> every main word capital)
    for k, w in enumerate(ws):
        for n in (4, 3, 2):
            if k + n > len(ws) or any(i in covered for i in range(k, k + n)):
                continue
            seg = ws[k:k + n]
            if any(seg[x + 1].start() != seg[x].end() + 1 for x in range(n - 1)):
                continue
            phrase = " ".join(lows[k:k + n])
            if phrase not in L.MULTIWORD:
                continue
            words = [s.group() for s in seg]
            want = [x if x.lower() in L.FUNCTION_WORDS else _cap(x) for x in words]
            if T.ctx(seg[0].start()) == "start":
                want[0] = _cap(want[0])
            if words[0].lower() in L.LATERALITY:
                want[0] = words[0] if T.ctx(seg[0].start()) == "start" else words[0].lower()
            covered.update(range(k, k + n))
            if want != words:
                a, b = seg[0].start(), seg[-1].end()
                kind_word = "vitals" if phrase in L.VITAL_TERMS else "multi-word medical terms"
                out.append(Finding("C6", "fix", a, b, " ".join(want), a, b, f"{kind_word}: every main word capitalised."))
            break
    for k, w in enumerate(ws):
        if k in covered:
            continue
        word, low, a, b = w.group(), lows[k], w.start(), w.end()
        ctx = T.ctx(a)
        q_end = b + len(re.match(rf"[{NAT}]*", t[b:]).group(0))      # quote includes an attached suffix
        prevw = ws[k - 1].group() if k and ws[k - 1].end() + 1 == a else ""
        nextw = ws[k + 1].group() if k + 1 < len(ws) and ws[k + 1].start() == b + 1 else ""
        # C1 sentence start
        if ctx == "start" and word[0].islower() and low not in L.ALL_FILLERS and low not in ("ah", "eh") \
                and not re.match(r"[a-z]\.", t[a:a + 2]):
            qs = t.rfind(t[:a].rstrip()[-1:], 0, a) if t[:a].strip() else a
            out.append(Finding("C1", "fix", a, a + 1, word[0].upper(), max(0, qs), q_end,
                               "first English word of a sentence takes a capital."))
            continue
        if ctx != "mid":
            continue
        if word[0].islower():
            # C2-C5 single-word medical terms
            cat = L.CAPITALISE.get(low)
            if cat and not (low == "s" ) and not (nextw and f"{low} {nextw.lower()}" in L.AMBIGUOUS_PHRASES):
                if cat == "vital":
                    if not re.match(r"\s*(?:છે\s+|is\s+|ఉంది\s+)?(?:\[|[^\s]+\s*\[|" + "|".join(map(re.escape, ALL_NUMBER_WORDS)) + r")",
                                    t[b:b + 40]):
                        continue
                    rule, why = "C12", "a vital reading takes a capital."
                else:
                    rule, why = {"diagnosis": ("C2", "diagnoses take a capital."),
                                 "drug": ("C3", "drug classes take a capital."),
                                 "therapy": ("C3", "therapies take a capital."),
                                 "test": ("C4", "tests and procedures take a capital."),
                                 "specialist": ("C5", "specialist titles take a capital.")}[cat]
                qs = ws[k - 1].start() if cat == "diagnosis" and prevw else a
                qe = q_end + (1 if t[q_end:q_end + 1] in ".," and cat == "diagnosis" else 0)
                out.append(Finding(rule, "fix", a, a + 1, word[0].upper(), qs, qe, why))
                continue
            # C7 ambiguous
            phrase2 = f"{low} {nextw.lower()}" if nextw else ""
            if low in L.AMBIGUOUS or phrase2 in L.AMBIGUOUS_PHRASES:
                qe = ws[k + 1].end() if nextw else b
                out.append(Finding("C7", "confirm", a, a + 1, word[0].upper(), a, qe,
                                   f"capitalise “{_cap(word)}” only if it names a diagnosis/test/drug; as an everyday word leave it."))
                continue
            # C11 months
            if low in L.MONTHS and low not in ("may", "march"):
                out.append(Finding("C11", "fix", a, a + 1, word[0].upper(), a, b, "month names take a capital."))
            continue
        # capitalised mid-sentence
        if low in L.LATERALITY and word[0].isupper():
            run_end = b
            for x in ws[k + 1:]:
                if x.start() == run_end + 1 and x.group()[0].isupper():
                    run_end = x.end()
                else:
                    break
            out.append(Finding("C9", "fix", a, a + 1, word[0].lower(), a, run_end,
                               "left/right stay lowercase" + ("; the procedure keeps its capitals." if run_end > b else ".")))
            continue
        if low in EN_NUMBER_WORDS and word[0].isupper():
            out.append(Finding("C10", "fix", a, a + 1, word[0].lower(), a, b, "number words mid-sentence are lowercase."))
            continue
        if (low in L.OVERCAP_ALWAYS or (low in L.OVERCAP and not (prevw[:1].isupper() or nextw[:1].isupper()))) \
                and not (low in ("okay", "so") and prevw.lower() in L.ALL_FILLERS):
            qs = ws[k - 1].start() if prevw or (k and t[ws[k - 1].end():a].strip() in ("", ",")) and k else a
            qs = ws[k - 1].start() if k and ws[k - 1].end() >= a - 2 else a
            if _is_native(T.prev_token(a)):
                m = re.search(r"\S+\s+$", t[:a])
                qs = m.start() if m else a
            out.append(Finding("C8", "fix", a, a + 1, word[0].lower(), qs, b + (1 if t[b:b + 1] == "." else 0),
                               "symptoms stay lowercase." if low in L.SYMPTOMS else
                               "only the first word of the sentence takes a capital." if low in ("okay", "so") else
                               "everyday words stay lowercase mid-sentence."))
            continue
        if low in L.BODY_PARTS and word[0].isupper():
            # anatomy describing a procedure: "Antral and Body Biopsies" -> "antral and body Biopsies"
            for x in ws[k + 1:k + 4]:
                xl = x.group().lower()
                if xl in L.PROCEDURE_HEADS and x.group()[0].isupper():
                    out.append(Finding("C8", "fix", a, a + 1, word[0].lower(), a, x.end(),
                                       "anatomy words describing a procedure stay lowercase."))
                    break
                if xl not in L.BODY_PARTS and xl != "and":
                    break
    # inside [ ]: number words mid-sentence lowercase, months capital (C10 / C11); {stage 2} -> {Stage 2}
    for m in T.pairs:
        sp_a = m.start(1)
        for w in re.finditer(LATW, m.group(1)):
            a = sp_a + w.start()
            low = w.group().lower()
            first_in_sentence = w.start() == 0 and T.ctx(m.start()) == "start"
            if low in EN_NUMBER_WORDS and w.group()[0].isupper() and not first_in_sentence:
                out.append(Finding("C10", "fix", a, a + 1, w.group()[0].lower(), m.start(), m.end(),
                                   "number words mid-sentence are lowercase, also inside [ ]."))
            elif low in L.MONTHS and w.group()[0].islower():
                out.append(Finding("C11", "fix", a, a + 1, w.group()[0].upper(), m.start(), m.end(),
                                   "only the month is capitalised in a spoken date."))
        for w in re.finditer(r"(?<![A-Za-z])(stage|grade|class|type)(?= ?\d)", m.group(2)):
            a = m.start(2) + w.start()
            out.append(Finding("C11", "fix", a, a + 1, w.group()[0].upper(), m.start(2) - 1, m.end(2) + 1,
                               f"{{{_cap(w.group())} …}} takes a capital."))
    return out


# ------------------------------------------------------------------ S: spelling
def s_rules(T: Text) -> list[Finding]:
    t, out = T.t, []
    for m in re.finditer(rf"(?<![A-Za-z]){LATW}", t):
        w = m.group()
        low = w.lower()
        a, b = m.start(), m.end()
        in_pair = any(p.start() <= a < p.end() for p in T.pairs) or T.protected(a, b)
        in_braces = bool(re.search(r"\{[^{}]*$", t[:a]))
        if low in L.NUMBER_MISSPELL:
            qs, qe = _tok_span(t, a, b) if in_pair else (a, b)
            out.append(Finding("S1", "fix", a, b, _keep_case(w, L.NUMBER_MISSPELL[low]), qs, qe,
                               "number words must be spelt correctly.", prio=-1))
        elif low in L.KNOWN_MISSPELL and not in_braces:
            out.append(Finding("S3", "fix", a, b, _keep_case(w, L.KNOWN_MISSPELL[low]), a, b, "known misspelling."))
        elif low in L.MEDICAL_MISSPELL:
            out.append(Finding("S7", "fix", a, b, _keep_case(w, L.MEDICAL_MISSPELL[low]), a, b,
                               "medical terms must be spelt correctly."))
        elif in_pair and len(low) >= 4 and low not in L.MONTHS and low not in EN_NUMBER_WORDS:
            best = max(L.MONTHS, key=lambda x: fuzz.ratio(low, x))
            if fuzz.ratio(low, best) >= 80 and low[0] == best[0] and len(best) > 3:
                out.append(Finding("S2", "fix", a, b, _keep_case(w, best), a, b, "month names must be spelt correctly."))
    # 'not' / 'naught' read as zero inside a spoken number: [one not six] -> [one nought six]
    for p in T.pairs:
        toks = p.group(1).split()
        if len(toks) >= 3:
            for k in range(1, len(toks) - 1):
                if toks[k].lower() in ("not", "naught") and is_number_word(toks[k - 1]) and is_number_word(toks[k + 1]):
                    off = p.start(1) + len(" ".join(toks[:k])) + 1
                    out.append(Finding("S1", "fix", off, off + len(toks[k]), "nought", p.start(), p.end(),
                                       "zero said as “nought” is spelt “nought”.", prio=-1))
    return out


# ------------------------------------------------------------------ D: double representation and numbers
def _num_runs(T: Text):
    """maximal runs of number words (English or native) outside pairs: (start, end, [words])"""
    t = T.t
    toks = [(m.start(), m.end(), m.group()) for m in re.finditer(rf"[A-Za-z]+|[{NAT}]+", t)]
    i = 0
    while i < len(toks):
        if not is_number_word(toks[i][2]) or T.protected(toks[i][0], toks[i][1]):
            i += 1
            continue
        j = i
        while j + 1 < len(toks) and re.fullmatch(r" ", t[toks[j][1]:toks[j + 1][0]]) and \
                (is_number_word(toks[j + 1][2]) or (toks[j + 1][2].lower() in ("and", "by") and j + 2 < len(toks)
                                                    and is_number_word(toks[j + 2][2]))) \
                and not T.protected(toks[j + 1][0], toks[j + 1][1]):
            j += 1
        # a run must not be glued to native text on either side (e.g. a number word that is part of a longer word)
        yield toks[i][0], toks[j][1], [x[2] for x in toks[i:j + 1]]
        i = j + 1


def _pair_or_ask(rule, a, b, words, T, why, qs=None, qe=None) -> Finding:
    d = to_digits(words)
    spoken = T.t[a:b]
    if d is None:
        return Finding(rule, "confirm", None, None, None, qs if qs is not None else a, qe if qe is not None else b,
                       why + f" Write it as a pair [{spoken}]{{…}} (the value could not be read safely from the words).",
                       severity="major")
    return Finding(rule, "fix", a, b, f"[{spoken}]{{{d}}}", qs if qs is not None else a, qe if qe is not None else b, why)


def d_rules(T: Text) -> list[Finding]:
    t, out = T.t, []
    pairs = T.pairs
    # D1 bracket structure -------------------------------------------------------
    for m in re.finditer(r"\[([^\[\]{}\n]+)\]\[([^\[\]{}\n]+)\]", t):
        out.append(Finding("D1", "fix", m.start(), m.end(), f"[{m.group(1)}]{{{m.group(2)}}}", m.start(), m.end(),
                           "the written form goes in { }.", prio=-2))
    for m in re.finditer(r"\[([^\[\]{}\n]*)\}\{([^\[\]{}\n]*)\]|\{([^\[\]{}\n]*)\]\[([^\[\]{}\n]*)\}", t):
        x, y = (m.group(1), m.group(2)) if m.group(1) is not None else (m.group(3), m.group(4))
        out.append(Finding("D1", "fix", m.start(), m.end(), f"[{x}]{{{y}}}", m.start(), m.end(), "mismatched brackets.", prio=-2))
    for m in re.finditer(r"(\[[^\[\]{}\n]*\])([ \t]+)(\{[^{}\[\]\n]*\})", t):
        out.append(Finding("D1", "fix", m.start(2), m.end(2), "", m.start(), m.end(), "nothing between ] and {.", prio=-2))
    for p in pairs:
        for g in (1, 2):
            s = p.group(g)
            if s != s.strip() and s.strip():
                lead = len(s) - len(s.lstrip())
                trail = len(s) - len(s.rstrip())
                if lead:
                    out.append(Finding("D1", "fix", p.start(g), p.start(g) + lead, "", p.start(), p.end(), "no spaces at the inner edges.", prio=-2))
                if trail:
                    out.append(Finding("D1", "fix", p.end(g) - trail, p.end(g), "", p.start(), p.end(), "no spaces at the inner edges.", prio=-2))
    for m in re.finditer(r"\}\[", t):
        out.append(Finding("D1", "fix", m.start() + 1, m.start() + 1, " ", m.start(), m.end(), "one space between pairs.", prio=-2))
    for p in pairs:
        g = re.match(r"([A-Za-z]{2,})(?![A-Za-z])", t[p.end():])
        if g and g.group(1) != "s":
            w = g.group(1)
            w2 = _cap(w) if re.fullmatch(r"[A-Z0-9/\-]*[A-Z][A-Z0-9/\-]*", p.group(2)) else w
            out.append(Finding("D1", "fix", p.start(), p.end() + len(w), f"[{p.group(1)} {w2}]{{{p.group(2)} {w2}}}",
                               p.start(), p.end() + len(w), "a word glued after } goes inside the pair.", prio=-2))
    # lone brackets
    depth_bad = []
    for m in re.finditer(r"[\[\]{}]", t):
        pass
    stripped = PAIR.sub("", t)
    stripped = re.sub(r"\[[^\[\]{}\n]*\]\[[^\[\]{}\n]*\]", "", stripped)
    if re.search(r"[\[\]{}]", stripped) and not any(f.rule == "D1" for f in out):
        m = re.search(r"[\[\]{}]", t)
        out.append(Finding("D1", "confirm", None, None, None, m.start(), m.end(),
                           "a bracket without its partner: check the pair (format [spoken]{written}).", severity="major"))
    for p in pairs:
        sp, wr = p.group(1).strip(), p.group(2).strip()
        a, b = p.start(), p.end()
        # D2 identical sides / a single word differing only in case
        if sp and (sp == wr or (" " not in sp and sp.lower() == wr.lower())) and not re.search(r"\d", sp):
            out.append(Finding("D2", "fix", a, b, wr, a, b, "both sides identical, no brackets needed." if sp == wr
                               else "said as a word, no double representation needed."))
            continue
        # D3 reversed sides
        if re.fullmatch(r"[A-Z0-9/]{2,}", sp) and wr.replace(" ", "") == sp and " " in wr:
            out.append(Finding("D3", "fix", a, b, f"[{wr}]{{{sp}}}", a, b, "spaced letters in [ ], compact form in { }."))
            continue
        # D6 dose inside the drug's pair
        md = re.fullmatch(r"([A-Za-z][A-Za-z\- ]*?) (\d{2,4})\s?(mg|ml|mcg)?", wr)
        if md and md.group(1).split()[0].lower() not in L.NOT_DRUG_HEADS and md.group(1).split()[0].lower() not in L.MONTHS:
            name = md.group(1).split()
            st = sp.split()
            if len(st) > len(name) and [x.lower() for x in st[:len(name)]] == [x.lower() for x in name]:
                rest = st[len(name):]
                unit_sp = []
                if md.group(3):
                    for n in (2, 1):
                        cand = " ".join(rest[-n:]).lower()
                        if cand.replace(" ", "") in (md.group(3), md.group(3) + "s") or cand in L.UNIT_SPOKEN.get(md.group(3), ()):
                            unit_sp, rest = rest[-n:], rest[:-n]
                            break
                if rest and all(is_number_word(x) for x in rest) and to_digits(rest) == md.group(2):
                    rep = " ".join(st[:len(name)]) + f" [{' '.join(rest)}]{{{md.group(2)}}}"
                    if md.group(3):
                        rep += f" [{' '.join(unit_sp) or md.group(3)}]{{{md.group(3)}}}" if unit_sp else f" {md.group(3)}"
                    out.append(Finding("D6", "fix", a, b, rep, a, b,
                                       "dose strength stays outside the drug name (like Dolo [six fifty]{650})."))
                    continue
        # D4 test name split
        if re.fullmatch(r"[A-Z][A-Z0-9/]+", wr) and re.fullmatch(r"(?:[A-Z0-9] ?)+", sp + " "):
            nxt = re.match(rf" ([A-Za-z]+)(?=[\s.,?!{NAT}]|$)", t[b:])
            prv = re.search(r"(?<![A-Za-z])([A-Za-z]+) $", t[:a])
            na, nb, pa, pb = a, b, sp, wr
            hit = False
            if nxt and nxt.group(1).lower() in L.TEST_TAILS:
                w = nxt.group(1)
                pa, pb, nb = f"{pa} {w}", f"{pb} {w}", b + 1 + len(w)
                hit = True
            if prv and prv.group(1).lower() in L.TEST_HEADS:
                w = prv.group(1)
                pa, pb, na = f"{w} {pa}", f"{w} {pb}", prv.start(1)
                hit = True
            if hit:
                out.append(Finding("D4", "fix", na, nb, f"[{pa}]{{{pb}}}", na, nb,
                                   "the test name goes into the pair whole (keep the word as typed)."))
                continue
        # D5 drug name split from its suffix
        if wr in L.DRUG_SUFFIXES:
            prv = re.search(r"(?<![A-Za-z])([A-Z][A-Za-z0-9\-]+) $", t[:a])
            if prv and prv.group(1).lower() not in L.NOT_DRUG_HEADS:
                w = prv.group(1)
                out.append(Finding("D5", "fix", prv.start(1), b, f"[{w} {sp}]{{{w}-{wr}}}", prv.start(1), b,
                                   "bracket the whole drug name; { } uses the official brand spelling (hyphen included – "
                                   "verify on 1mg/Apollo/Netmeds)."))
                continue
        # D11 small non-clinical number bracketed
        if re.fullmatch(r"\d{1,2}", wr):
            nx = re.match(rf"\s+([A-Za-z{NAT}]+)", t[b:])
            if nx and L.is_duration(nx.group(1)):
                out.append(Finding("D11", "confirm", a, b, sp, a, b + nx.end(),
                                   f"a duration under 3 digits is normally words only (“{sp} {nx.group(1)}”); keep the "
                                   "brackets only if it is a clinical value."))
        # D13 { } formats
        out += _d13_formats(T, p)
        # D14 digits on the spoken side
        if re.search(r"\d", sp):
            out.append(Finding("D14", "confirm", None, None, None, a, b,
                               "the [ ] side is written as spoken: number words, not digits.", severity="minor"))
        # D16 / D17 / D18 inside { }
        out += _braces_formats(T, p)
    # D7 value before a unit pair, D8 clinical value, D9 3+ digits, D10 unit word, D15 grade/stage ---------------
    for a, b, words in _num_runs(T):
        after = t[b:]
        before = t[:a]
        low = [w.lower() for w in words]
        unit_pair = re.match(r" \[([^\[\]{}]*)\]\{([^{}]*)\}", after)
        unit_word = re.match(r" (" + "|".join(sorted(L.UNIT_WORDS, key=len, reverse=True)) + r")(?![A-Za-z])", after, re.I)
        prev_tok = T.prev_token(a)
        if re.search(r"(?:Grade|Stage|Class)\s+$", before, re.I) and len(words) == 1:
            k = re.search(r"(Grade|Stage|Class)\s+$", before, re.I)
            d = to_digits(words)
            if d:
                out.append(Finding("D15", "fix", k.start(1), b, f"[{k.group(1)} {words[0]}]{{{_cap(k.group(1))} {d}}}",
                                   k.start(1), b, "Grade/Stage/Class: words in [ ], digits in { }."))
            continue
        if prev_tok.lower() in ("type", "phase", "part", "level", "nerve") or prev_tok.lower() == "<is>":
            continue
        if unit_pair and unit_pair.group(2).strip() in L.UNIT_ABBR:
            out.append(_pair_or_ask("D7", a, b, words, T, "value and unit are both double-represented.",
                                    qe=b + unit_pair.end()) if to_digits(words) else
                       _pair_or_ask("D7", a, b, words, T, "value and unit are both double-represented."))
            if out[-1].kind == "fix":
                out[-1].rep = out[-1].rep
                out[-1].qe = b + unit_pair.end()
                out[-1].extra["after_q"] = out[-1].rep + t[b:b + unit_pair.end()]
            continue
        if unit_word:
            uw = unit_word.group(1)
            d = to_digits(words)
            ab = L.UNIT_WORDS[uw.lower()]
            if d:
                out.append(Finding("D10", "fix", a, b + unit_word.end(), f"[{t[a:b]}]{{{d}}} [{uw}]{{{ab}}}", a,
                                   b + unit_word.end(), "a value with a unit: both are double-represented."))
            continue
        vit = re.search(r"(?:^|\s)(" + "|".join(sorted(map(re.escape, L.VITAL_WORDS), key=len, reverse=True)) +
                        r")(?:\s+(?:" + "|".join(L.VITAL_LINKS) + r"))?\s+$", before, re.I) or \
            re.search(r"\{(?:BP|SpO2|SPO2|TSH|Hb|HB|HbA1c)\}(?:\s+(?:" + "|".join(L.VITAL_LINKS) + r"))?\s+$", before)
        brand = re.search(r"(?:Tablet|Tab|Capsule|Cap|Syrup|Injection|Inj)\.?\s+([A-Z][A-Za-z\-]+)\s+$", before)
        nxt_word = re.match(rf"\s+([A-Za-z{NAT}]+)", after)
        is_duration = bool(nxt_word and L.is_duration(nxt_word.group(1)))
        if vit and not is_duration:
            out.append(_pair_or_ask("D8", a, b, words, T, "vitals are clinical values: always a pair."))
            continue
        if brand and not is_duration:
            d = to_digits(words)
            if d and int(d.split("/")[0]) >= 10:
                out.append(Finding("D8", "fix", a, b, f"[{t[a:b]}]{{{d}}}", brand.start(1), b,
                                   "a drug strength is a clinical value: always a pair."))
                out[-1].extra["after_q"] = t[brand.start(1):a] + f"[{t[a:b]}]{{{d}}}"
            continue
        if any(w in MULT_WORDS for w in low + words):
            if prev_tok == "<is>" or (len(words) == 1 and before.rstrip().endswith("<is>")):
                continue
            out.append(_pair_or_ask("D9", a, b, words, T, "3+ digit numbers are always double-represented."))
    # D10 unit word right after a value pair
    for p in pairs:
        m = re.match(r" (" + "|".join(sorted(L.UNIT_WORDS, key=len, reverse=True)) + r")(?![A-Za-z])", t[p.end():], re.I)
        if m and re.fullmatch(r"[\d./]+", p.group(2).strip()):
            uw = m.group(1)
            s, e = p.end() + 1, p.end() + m.end()
            out.append(Finding("D10", "fix", s, e, f"[{uw}]{{{L.UNIT_WORDS[uw.lower()]}}}", p.start(), e,
                               "the unit after a value is double-represented too."))
    # D12 digits in plain text
    for m in re.finditer(r"(?<![\w.{\[/:\-])(\d+)(?![\w.:/\-]*\d*[}\]])(?=[\s.,?!]|$|[A-Za-z]{0}[{NAT}])", t):
        a, b = m.start(1), m.end(1)
        if T.protected(a, b) or re.match(r"[A-Za-z]", t[b:b + 1]) or (a and re.match(r"[A-Za-z]", t[a - 1])):
            continue
        n = m.group(1)
        nxt = re.match(r" ([A-Za-z]+)", t[b:])
        prv = re.search(r"([A-Za-z]+) $", t[:a])
        if len(n) <= 2 and (nxt or prv) and not (nxt and nxt.group(1).lower() in L.UNIT_WORDS):
            w = en_words(int(n))
            if T.ctx(a) == "start":
                w = _cap(w)
            qe = b + (nxt.end() + len(re.match(rf"[{NAT}]*", t[b + nxt.end():]).group(0)) if nxt else 0)
            out.append(Finding("D12", "fix", a, b, w, a, qe,
                               "no digits in plain text; under 3 digits and not clinical → words only"
                               + (f" (capital {w[0]} because it starts the sentence)." if w[0].isupper() else ".")))
        else:
            out.append(Finding("D12", "confirm", None, None, None, a, b,
                               "no digits in plain text: write the number as spoken (words), or as a pair "
                               "[spoken]{digits} if it is clinical or has 3+ digits.", severity="major"))
    # D16 Roman numerals in plain text
    for m in re.finditer(r"(?<![A-Za-z])(Type|Grade|Stage|Class|Phase|Part|Level|Nerve)\s+(" + L.ROMAN_RX + r")(?![A-Za-z])", t):
        if T.protected(m.start()):
            continue
        kw, rn = m.group(1), m.group(2)
        v = L.roman(rn)
        if v is None:
            continue
        if kw in ("Grade", "Stage", "Class"):
            rep = f"[{kw} {en_words(v)}]{{{kw} {v}}}"
            why = "Grade/Stage/Class: words in [ ], digits in { }."
        else:
            rep = f"{kw} {en_words(v)}"
            why = "numbers are written as spoken, never as Roman numerals."
        out.append(Finding("D16", "fix", m.start(), m.end(), rep, m.start(), m.end(), why))
    for m in re.finditer(r"(?<![A-Za-z])(II|III|VI|VII|VIII|XII)(?![A-Za-z])", t):
        if T.protected(m.start()) or re.search(r"(?:Type|Grade|Stage|Class|Phase|Part|Level|Nerve)\s+$", t[:m.start()]):
            continue
        out.append(Finding("D16", "confirm", m.start(), m.end(), en_words(L.roman(m.group(1))), m.start(), m.end(),
                           "a Roman numeral: write the number as spoken.", severity="major"))
    return out


def _d13_formats(T: Text, p) -> list[Finding]:
    out, t = [], T.t
    wr, sp = p.group(2), p.group(1)
    ws = p.start(2)
    m = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})", wr.strip())
    if m:
        d, mo, y = m.groups()
        y4 = y if len(y) == 4 else ("20" + y if len(y) == 2 else None)
        if y4 and int(d) <= 31 and int(mo) <= 12:
            new = f"{int(d):02d}/{int(mo):02d}/{y4}"
            if new != wr.strip():
                out.append(Finding("D13", "fix", ws, ws + len(wr), new, ws - 1, ws + len(wr) + 1,
                                   "a full date is written DD/MM/YYYY.", severity="major"))
        return out
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})", wr.strip())
    if m and int(m.group(1)) <= 31 and 1 <= int(m.group(2)) <= 12 and not re.search(r"\b(?:by|on|upon|over|out)\b", sp, re.I) \
            and not (m.group(1) == "6" and m.group(2) in ("6", "9", "12", "18", "24", "36", "60")):
        out.append(Finding("D13", "confirm", ws, ws + len(wr), f"{int(m.group(1))} {L.MONTH_NAMES[int(m.group(2)) - 1]}",
                           ws - 1, ws + len(wr) + 1,
                           f"a date without a year is written “DD Month”: “{{{int(m.group(1))} {L.MONTH_NAMES[int(m.group(2)) - 1]}}}” "
                           "(ignore if it is a reading, not a date).", severity="check"))
        return out
    m = re.fullmatch(r"(\d):(\d{2})", wr.strip())
    if m:
        out.append(Finding("D13", "fix", ws, ws + len(wr), f"0{m.group(1)}:{m.group(2)}", ws - 1, ws + len(wr) + 1,
                           "time is HH:MM with a two-digit hour.", severity="minor", extra={"category": "Time format"}))
    for m in re.finditer(r"(?<![\d.])\.(\d)", wr):
        out.append(Finding("D13", "fix", ws + m.start(), ws + m.start(), "0", ws - 1, ws + len(wr) + 1,
                           "a decimal starts with 0.", severity="major"))
    for m in re.finditer(r"(\d)(mm|cm|mg|ml|kg|mcg)(?![A-Za-z])", wr):
        if re.search(r"[A-Za-z]{3,}", wr[:m.start()]):
            continue                                            # "Dolo 650mg" is D6, not a glued unit
        out.append(Finding("D13", "fix", ws + m.end(1), ws + m.end(1), " ", ws - 1, ws + len(wr) + 1,
                           "a space between the number and the unit.", severity="minor"))
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*[xX*×]\s*(\d+(?:\.\d+)?)(.*)", wr.strip())
    if m and f"{m.group(1)} X {m.group(2)}{m.group(3)}" != wr.strip():
        out.append(Finding("D13", "fix", ws, ws + len(wr), f"{m.group(1)} X {m.group(2)}{m.group(3)}", ws - 1, ws + len(wr) + 1,
                           "dimensions are written “6 X 5”.", severity="minor"))
    return out


def _braces_formats(T: Text, p) -> list[Finding]:
    out = []
    wr, ws, sp = p.group(2), p.start(2), p.group(1)
    q = (ws - 1, ws + len(wr) + 1)

    def fix(rule, rep, why, sev=None):
        out.append(Finding(rule, "fix", ws, ws + len(wr), rep, *q, why, severity=sev))
    # D16 roman numerals inside { }
    m = re.search(r"(?<![A-Za-z])(Type|Grade|Stage|Class|Phase|Part|Level|Nerve)\s+(" + L.ROMAN_RX + r")(?![A-Za-z])", wr)
    if m and L.roman(m.group(2)):
        fix("D16", wr[:m.start(2)] + str(L.roman(m.group(2))) + wr[m.end(2):], "{ } uses digits, not Roman numerals.")
        return out
    # D17 symbols
    new = re.sub(r"([A-Za-z])\+", r"\1 +", wr)
    new = re.sub(r"(\d) \+", r"\1+", new)
    new = new.replace("+/-", "±").replace("+-", "±")
    if new != wr:
        if "+/-" in wr or "+-" in wr:
            why = "“plus minus” is written “±”."
        elif re.search(r"[A-Za-z]\+", wr):
            why = "a space after a word before “+”."
        else:
            why = "no space after a digit before “+”."
        fix("D17", new, why)
        return out
    # D18 specialty formats
    tnm = re.fullmatch(r"([cpyCPY]?)\s*T\s*([0-4Xx]|is)([a-dA-D]?)\s*N\s*([0-3Xx])([a-cA-C]?)\s*M\s*([01Xx])([a-cA-C]?)", wr.strip(), re.I)
    if tnm:
        g = tnm.groups()
        new = f"{g[0].lower()}T{g[1].upper() if g[1] != 'is' else 'is'}{g[2].lower()}N{g[3].upper()}{g[4].lower()}M{g[5].upper()}{g[6].lower()}"
        if new != wr.strip():
            why = ("clinical TNM staging uses a lowercase “c”." if g[0] == "C" else
                   "TNM: lowercase prefix, capital T N M X, lowercase subcategory letters, no spaces.")
            fix("D18", new, why)
        return out
    if re.search(r"her2\s*-\s*neu", wr, re.I):
        fix("D18", re.sub(r"(?i)her2\s*-\s*neu", "HER2/neu", wr), "HER2/neu is written with a slash.")
        return out
    if re.search(r"(?i)\bvegf\b", wr) and "VEGF" not in wr:
        fix("D18", re.sub(r"(?i)\bvegf\b", "VEGF", wr), "VEGF is always in capitals.")
        return out
    m = re.fullmatch(r"([+\-−])\s*(\d+(?:\.\d+)?)\s*D", wr.strip())
    if m:
        new = f"{'−' if m.group(1) in '-−' else '+'}{float(m.group(2)):.2f} D"
        if new != wr.strip():
            fix("D18", new, ("Unicode minus, " if m.group(1) == "-" else "") + "two decimals and “D”.")
        return out
    if re.fullmatch(r"\d{1,3}", wr.strip()) and re.search(r"degree", sp, re.I):
        fix("D18", wr.strip() + "°", "axis takes the degree sign.")
        return out
    m = re.fullmatch(r"G(\d+)\s*P(\d+)\s*L(\d+)\s*A(\d+)", wr.strip(), re.I)
    if m:
        new = f"G{m.group(1)} P{m.group(2)} L{m.group(3)} A{m.group(4)}"
        if new != wr.strip():
            fix("D18", new, "GPAL is written with spaces.")
        return out
    m = re.fullmatch(r"(\d+)\s*weeks?\s*(\d+)\s*days?", wr.strip(), re.I)
    if m:
        fix("D18", f"{m.group(1)}+{m.group(2)} weeks", "gestation is written weeks+days (“37+6 weeks”).")
        return out
    m = re.match(r"\s*-(?=\d)", wr)
    if m:
        out.append(Finding("D13", "fix", ws + m.end() - 1, ws + m.end(), "−", *q, "a negative value uses the Unicode minus “−”.",
                           severity="minor"))
    return out


ALL_CHECKS = (t1_tags, t2_dr, w1_spaces, w2_glued, w3_w5_suffix, w4_honorific, w6_plural, w7_w8_script, f_fillers,
              p1_p2_filler_punct, p3_duplicate, p4_clip_end, p5_question, p6_dictated, p7_lists, c_rules, s_rules,
              d_rules)


def run_all(text: str, lang: str) -> list[Finding]:
    T = Text(text, lang)
    out: list[Finding] = []
    for fn in ALL_CHECKS:
        out += fn(T)
    return out
