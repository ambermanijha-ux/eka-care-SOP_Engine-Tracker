"""Deterministic punctuation rules (code, no LLM). Each rule has a mode in config.yaml -> punctuation:
apply (applied through the guards) | suggest (advisory only) | off.

FILLER_COMMA (rule FILLER_PUNCT, RT p1 "Filler inside a sentence"): a canonical filler that runs straight
into a word, with no punctuation of its own, gets a comma: "umm కానీ" -> "umm, కానీ".
  * whole tokens only; never inside [..]{..}, {..}, <..>
  * the next token must be a word (Latin/Indic letters or a [..]{..} pair), not a filler, tag or punctuation
    -> in "hmm hmm X" only the last filler gets the comma
  * fillers are the SOP canonical set (engine.tokens.FILLERS); `ah` (pending QC Q1.1) and discourse
    fillers (so, like, అంటే ...) are never touched
  * a filler between two sentences ("ఉంటుంది, hmm ఇలా" -> "ఉంటుంది. hmm. ఇలా") needs a sentence-boundary
    judgement: that stays with the GPT stage (FILLER_PUNCT, advisory), never code.
Pending QC decision-sheet Q2.1 (is the comma always required?). Default mode: suggest."""
from __future__ import annotations

import re

from engine.tokens import FILLERS

_PROT = re.compile(r"\[[^\[\]]*\]\{[^{}]*\}|\{[^{}]*\}|\[[^\[\]]*\]|<[^<>]+>")
# filler token, its whitespace, then the next token
_FILLER_NEXT = re.compile(r"(?<!\S)([A-Za-z]+)([ ]+)(\S+)")
_WORDLIKE = re.compile(r"^(?:\[[^\[\]]+\]\{[^{}]*\}|[A-Za-zऀ-ൿ])")
MODES = ("apply", "suggest", "off")


def filler_comma_edits(text: str) -> list[dict]:
    prot = [m.span() for m in _PROT.finditer(text)]
    out, pos = [], 0
    while True:
        m = _FILLER_NEXT.search(text, pos)
        if not m:
            break
        pos = m.start(2)  # the next token may itself be a filler: rescan from it
        fil, sp, nxt = m.group(1), m.group(2), m.group(3)
        a = m.start(1)
        if fil.casefold() not in FILLERS:
            continue
        if any(s < m.end(1) and a < e for s, e in prot):
            continue
        rest = text[m.end(2):]
        if not _WORDLIKE.match(rest):  # tag, punctuation, digit, quote ...
            continue
        if re.sub(r"[.,?!;:]+$", "", nxt).casefold() in FILLERS:
            continue  # "hmm hmm X": only the last filler gets the comma
        nxt_word = re.match(r"\[[^\[\]]+\]\{[^{}]*\}\S*|[^\s.,?!;:]+", rest).group(0)
        before = f"{fil}{sp}{nxt_word}"
        out.append({"rule_id": "FILLER_PUNCT", "before": before, "after": f"{fil}, {nxt_word}", "char_start": a,
                    "stage": "code", "confidence": 1.0,
                    "reason": "filler inside a sentence is followed by a comma (RT p1)"})
    return out


def _is_filler_comma_only(e: dict) -> bool:
    """True if an LLM FILLER_PUNCT edit only inserts commas right after fillers (what FILLER_COMMA covers)."""
    b, a = e.get("before", ""), e.get("after", "")
    if a.replace(",", "") != b.replace(",", "") or a.count(",") <= b.count(","):
        return False
    bw, aw = b.split(), a.split()
    if len(bw) != len(aw):
        return False
    return all(x == y or (y == x + "," and x.casefold() in FILLERS) for x, y in zip(bw, aw))


def apply_punctuation(text: str, lang: str, modes: dict, guard) -> tuple[str, list, list, list]:
    """Returns (text, applied, suggested, rejected). `guard` is apply_guarded_edits with rule/owner args bound."""
    mode = modes.get("filler_comma", "suggest")
    assert mode in MODES, f"punctuation.filler_comma must be one of {MODES}"
    if mode == "off":
        return text, [], [], []
    eds = filler_comma_edits(text)
    if mode == "suggest":
        return text, [], [{**e, "advisory": True} for e in eds], []
    new, kept, rej = guard(text, eds)
    return new, kept, [], rej
