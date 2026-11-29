"""Deterministic SOP normalizer (owner: code). Runs first. Every change emits an
edit record {rule_id, before, after, char_start, stage:'code'}.
Only purely mechanical rules live here; anything needing judgment is left to LLM stages."""
from __future__ import annotations

import re

FILLER_SET = ("uh", "umm", "hmm", "umhm", "uhuh", "huh", "tch")
_BR_SPAN = re.compile(r"\[[^\[\]\n]*[\])]\s?\{[^{}\n]*[}\])]|\[[^\[\]\n]*\]|\{[^{}\n]*\}|<[^<>\s]{1,6}>")

# rules safe enough to also clean the *targets* with (whitespace / bracket mechanics only)
TARGET_CLEAN_RULES = {"WS_LINEBREAK", "WS_TRIM", "WS_DOUBLE_SPACE", "WS_SPACE_BEFORE_PUNCT", "WS_SPACE_AFTER_PUNCT",
                      "BRACKET_BROKEN", "BRACKET_JUNCTION", "BRACE_INNER_SPACE", "BRACKET_PAIR_SPACING",
                      "DANDA_TO_STOP", "IS_TAG_FORMAT"}

DEFAULT_OPTS = {
    "ah_policy": "none",  # QC 29 Nov 2026: Gujarati ah/eh may stay (untouched); Telugu ah -> engine/qc_rules.py
    "eh_to_uh": False,  # rules/filler_lexicon.json marks eh->uh PROPOSED: suggested by engine/fillers.py instead  # te: ah is split uh vs ఆ (train: ~24 vs ~22) -> gemini decides
    "sent_start_cap": True,
    "sent_start_cap_text_start": False,
}


def _protected(text: str) -> list[tuple[int, int]]:
    return [m.span() for m in _BR_SPAN.finditer(text)]


def _inside(spans, a, b) -> bool:
    return any(s < b and a < e for s, e in spans)


class Norm:
    def __init__(self, text: str, lang: str = "", opts: dict | None = None):
        self.text = text
        self.lang = lang
        self.opts = {**DEFAULT_OPTS, **(opts or {})}
        self.edits: list[dict] = []

    def _rec(self, rule_id, before, after, start):
        self.edits.append({"rule_id": rule_id, "before": before, "after": after, "char_start": start,
                           "stage": "code", "confidence": 1.0, "reason": "deterministic"})

    def sub(self, rule_id, pattern, repl, outside_brackets=False, flags=0):
        allow = self.opts.get("only_rules")
        if allow is not None and rule_id not in allow:
            return
        rx = re.compile(pattern, flags)
        out, last, shift = [], 0, 0
        prot = _protected(self.text) if outside_brackets else []
        for m in rx.finditer(self.text):
            if outside_brackets and _inside(prot, m.start(), m.end()):
                continue
            new = repl(m) if callable(repl) else m.expand(repl)
            if new == m.group(0):
                continue
            out.append(self.text[last:m.start()]); out.append(new)
            self._rec(rule_id, m.group(0), new, m.start() + shift)
            shift += len(new) - len(m.group(0))
            last = m.end()
        if out:
            out.append(self.text[last:])
            self.text = "".join(out)

    def in_braces(self, rule_id, fn):
        """Apply fn(content)->content to each {...} desired side."""
        def repl(m):
            inner = m.group(1)
            new = fn(inner)
            return "{" + new + "}" if new != inner else m.group(0)
        self.sub(rule_id, r"\{([^{}\n]*)\}", repl)


def _pad_date(c: str) -> str:
    m = re.fullmatch(r"\s*(\d{1,2})\s*[-./]\s*(\d{1,2})\s*[-./]\s*(\d{4})\s*", c)
    if not m:
        return c
    d, mo, y = int(m.group(1)), int(m.group(2)), m.group(3)
    if not (1 <= d <= 31 and 1 <= mo <= 12):
        return c
    return f"{d:02d}/{mo:02d}/{y}"


def _pad_time(c: str) -> str:
    return re.sub(r"(?<![\d.:/])(\d):([0-5]\d)(?!\d)", r"0\1:\2", c)


def _dims(c: str) -> str:
    if not re.search(r"\d\s*(?:[a-zA-Z]{1,3})?\s*[xX*×]\s*\d", c):
        return c
    c2 = re.sub(r"(\d(?:\.\d+)?(?:\s?[a-zA-Z]{1,3})?)\s*[xX*×]\s*(?=\d)", r"\1 X ", c)
    return c2


def _num_unit(c: str) -> str:
    if " X " not in c:
        return c
    return re.sub(r"(\d)(mm|cm|ml|m|kg|g)\b", r"\1 \2", c)


def _lead_zero(c: str) -> str:
    return re.sub(r"(?<![\d\w])\.(\d)", r"0.\1", c)


def normalize(text: str, lang: str = "", opts: dict | None = None) -> tuple[str, list[dict]]:
    n = Norm(text or "", lang, opts)
    # --- whitespace / layout
    n.sub("WS_LINEBREAK", r"[ \t]*[\r\n]+[ \t]*", " ")
    n.sub("WS_TRIM", r"^\s+|\s+$", "")
    n.sub("DANDA_TO_STOP", r"\s*[।॥]+", ".")
    n.sub("IS_TAG_FORMAT", r"<\s*[iI][sS]\s*>", "<is>")
    # --- brackets
    n.sub("BRACKET_BROKEN", r"(\[[^\[\]{}\n]*)[)}](?=\s?\{)", r"\1]")
    n.sub("BRACKET_BROKEN", r"(\][ ]?\{[^{}\[\]\n]*)[\])](?![^\[]*\})", r"\1}")
    n.sub("BRACKET_JUNCTION", r"(\[[^\[\]{}\n]*\])[ ]+(\{)", r"\1\2")
    n.sub("BRACE_INNER_SPACE", r"\{[ ]+|[ ]+\}", lambda m: m.group(0).strip())
    n.sub("BRACE_INNER_SPACE", r"\[[ ]+|[ ]+\](?=\{)", lambda m: m.group(0).strip())
    n.sub("BRACKET_PAIR_SPACING", r"\}(?=\[)", "} ")
    # --- brace contents
    n.in_braces("DECIMAL_LEADING_ZERO", _lead_zero)
    n.in_braces("DIM_X_FORMAT", _dims)
    n.in_braces("BRACE_NUM_UNIT_SPACE", _num_unit)
    n.in_braces("DATE_BRACE_FORMAT", _pad_date)
    n.in_braces("TIME_BRACE_FORMAT", _pad_time)
    # --- fillers (outside brackets, Latin whole words)
    ah = n.opts["ah_policy"]
    words = (["[Aa]h"] if ah == "uh" or (ah == "uh_gu_only" and lang == "gu") else []) + \
        (["[Ee]h"] if n.opts["eh_to_uh"] else [])
    if words:
        n.sub("FILLER_AH_EH", r"(?<![\w\[\]{}])(" + "|".join(words) + r")(?![\w\]}])", lambda m: "uh",
              outside_brackets=True)
    n.sub("FILLER_LOWERCASE", r"(?<![\w\[\]{}])(" + "|".join(f.capitalize() for f in FILLER_SET) + r"|UH|UMM|HMM)(?![\w\]}])",
          lambda m: m.group(1).lower(), outside_brackets=True)
    # --- spacing around punctuation
    n.sub("WS_DOUBLE_SPACE", r"[ \t]{2,}", " ")
    n.sub("WS_SPACE_BEFORE_PUNCT", r"(?<=\S)[ ]+([.,?!])(?!\d)", r"\1", outside_brackets=True)
    n.sub("WS_SPACE_AFTER_PUNCT", r"(?<!(?<![A-Za-z])[A-Za-z])([.,?!])(?=[^\s\d.,?!)\]}\"'’”…\-])", r"\1 ", outside_brackets=True)
    n.sub("WS_SPACE_AFTER_PUNCT", r"(?<=[^\d\s])([.,?!])(?=\d)", r"\1 ", outside_brackets=True)
    # --- sentence-start capitalisation of Latin words
    if n.opts["sent_start_cap"]:
        def cap(m):
            w = m.group(2)
            if w.lower() in FILLER_SET or w.lower() in ("ah", "eh"):
                return m.group(0)
            return m.group(1) + w[0].upper() + w[1:]
        n.sub("SENT_START_CAP", r"(?<!(?<![A-Za-z])[A-Za-z])([.?!] )([a-z][A-Za-z']*)", cap, outside_brackets=True)
        if n.opts["sent_start_cap_text_start"]:
            n.sub("SENT_START_CAP", r"^()([a-z][A-Za-z']*)", cap, outside_brackets=True)
    return n.text, n.edits
