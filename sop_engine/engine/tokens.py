"""Exact, round-trippable tokenizer for Pulse transcripts.

Every token stores the whitespace that precedes it, so detok(tok(s)) == s.
Comparison uses `key`, which makes formatting errors visible as token diffs:
  * each [..]{..} pair is one token (with any glued suffix/prefix, e.g. [T B]{TB}ના)
  * punctuation is its own token; ' .' (space before) gets key '␣.'
  * a word glued to the previous punctuation gets '⁀' (e.g. '.umhm' -> '.', '⁀umhm')
  * abnormal whitespace (double space / newline / leading / trailing) gets a marker
  * <is> is its own token; Indic+Latin glued words stay together (partમાં)
"""
from __future__ import annotations

import re
from dataclasses import dataclass

PUNCT = set(".,?!।;:")
_PAIR = re.compile(r"\[[^\[\]{}\n]*[\])]\s?\{[^{}\[\]\n]*[}\])]")
_LBRK = re.compile(r"\[[^\[\]\n]*\]")
_LBRC = re.compile(r"\{[^{}\n]*\}")
_TAG = re.compile(r"<[A-Za-z/]{1,6}>")
_WS = re.compile(r"\s+")


@dataclass
class Tok:
    text: str
    ws: str
    kind: str  # word | pair | punct | tag | end
    start: int = 0  # char offset of text (after ws)

    @property
    def key(self) -> str:
        return tok_key(self)


def ws_marker(ws: str) -> str:
    if "\n" in ws or "\r" in ws:
        return "⏎"
    return "␣" * min(len(ws), 2) if ws else ""


def tok_key(t: Tok, first: bool = False) -> str:
    if t.kind == "end":
        return "␣$"
    if t.ws and t.start == len(t.ws):  # leading whitespace at text start
        return "^" + ws_marker(t.ws) + t.text
    if t.kind == "punct":
        if t.ws == "":
            return t.text
        return ("␣" if t.ws == " " else ws_marker(t.ws)) + t.text
    # word / pair / tag
    if t.ws == " ":
        return t.text
    if t.ws == "":
        return t.text if t.start == 0 else "⁀" + t.text
    return ws_marker(t.ws) + t.text


def tokenize(s: str) -> list[Tok]:
    s = "" if s is None else str(s)
    pieces: list[tuple[str, str, int]] = []  # (kind, text, start)
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            m = _WS.match(s, i)
            pieces.append(("ws", m.group(0), i)); i = m.end(); continue
        if c == "[":
            m = _PAIR.match(s, i) or _LBRK.match(s, i)
            if m:
                pieces.append(("pair", m.group(0), i)); i = m.end(); continue
        if c == "{":
            m = _LBRC.match(s, i)
            if m:
                pieces.append(("pair", m.group(0), i)); i = m.end(); continue
        if c == "<":
            m = _TAG.match(s, i)
            if m:
                pieces.append(("tag", m.group(0), i)); i = m.end(); continue
        if c in PUNCT and not (0 < i < n - 1 and s[i - 1].isdigit() and s[i + 1].isdigit()):
            pieces.append(("punct", c, i)); i += 1; continue
        j = i + 1
        while j < n:
            d = s[j]
            if d.isspace() or d in "[{<":
                break
            if d in PUNCT and not (s[j - 1].isdigit() and j + 1 < n and s[j + 1].isdigit()):
                break
            j += 1
        pieces.append(("word", s[i:j], i)); i = j

    toks: list[Tok] = []
    ws = ""
    for kind, text, start in pieces:
        if kind == "ws":
            ws = text; continue
        glue = (ws == "" and toks and toks[-1].kind in ("word", "pair") and kind in ("word", "pair"))
        if glue:
            prev = toks[-1]
            prev.text += text
            if kind == "pair":
                prev.kind = "pair"
        else:
            toks.append(Tok(text=text, ws=ws, kind=kind, start=start))
        ws = ""
    if ws:
        toks.append(Tok(text="", ws=ws, kind="end", start=n))
    return toks


def detok(toks: list[Tok]) -> str:
    return "".join(t.ws + t.text for t in toks)


def keys(s_or_toks) -> list[str]:
    toks = tokenize(s_or_toks) if isinstance(s_or_toks, str) else s_or_toks
    return [t.key for t in toks]


# ---- spoken-side / plain-text helpers ---------------------------------------
_PAIR_ANY = re.compile(r"\[([^\[\]{}]*)[\])]\s?\{[^{}]*[}\])]")


def spoken(s: str) -> str:
    """Bracket pairs -> spoken side; lone braces -> their content."""
    s = _PAIR_ANY.sub(lambda m: m.group(1), s)
    s = re.sub(r"\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"[\[\]]", "", s)
    return s


FILLERS = {"uh", "umm", "hmm", "umhm", "uhuh", "huh", "tch"}
NONSOP_FILLERS = {"ah", "eh", "um", "uhm", "hm", "mm", "mhm", "uhh", "ahh", "umhmm", "hmmm"}


def plain_words(s: str) -> list[str]:
    """For plain-text WER: spoken side, no punctuation, case-folded."""
    s = spoken(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"(?<!\d)[.,?!।;:](?!\d)", " ", s)
    return [w.casefold() for w in s.split()]


SCRIPT_RANGES = {"gu": ("઀", "૿"), "te": ("ఀ", "౿"), "hi": ("ऀ", "ॿ")}


def script_counts(s: str) -> dict:
    s = s or ""
    out = {k: sum(1 for ch in s if a <= ch <= b) for k, (a, b) in SCRIPT_RANGES.items()}
    out["latin"] = sum(1 for ch in s if ch.isascii() and ch.isalpha())
    return out


def has_indic(s: str) -> bool:
    return any("ऀ" <= ch <= "ൿ" for ch in s or "")
