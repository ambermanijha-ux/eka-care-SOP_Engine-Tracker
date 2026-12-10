"""Tier C — human-review flags. Never applied: each needs someone to listen to the audio.

Code flags are computed on the final engine output; LLM flags (Tier B models) are merged in by the pipeline.
"""
from __future__ import annotations

import re

from tier_a import FILL_RX, protected, _inside

FLAG_HELP = {
    "AH_AMBIGUOUS": "ah: Telugu 'yes' (ఆ) or a hesitation (uh)? Decide by listening (RT p1).",
    "HUH_YES": "huh without '?': may be Gujarati 'yes' (હા) (RT p1).",
    "FILLER_COMMA": "Filler inside a sentence with no comma after it; add one only if there is no pause/break (RT p1, QC D1).",
    "FILLER_STANDALONE": "Filler between sentences joined with a comma; may need its own full stop (RT p1, QC D2).",
    "FILLER_EDGE": "Clip starts/ends with a filler; check it is heard and punctuated (RT p1, QC D3).",
    "REPEATED_FILLER": "Same filler twice in a row; type it twice only if heard twice (RT p1).",
    "OKAY_BOUNDARY": "', okay' may start a new sentence ('. Okay') depending on the pause (QC).",
    "GUARD_BLOCKED": "A rule wanted to change this but the change would alter spoken words; check by ear.",
}


def code_flags(text: str, lang: str) -> list[dict]:
    prot = protected(text)
    out = []

    def add(m, typ, span=None):
        a, b = span or m.span()
        if _inside(prot, a):
            return
        out.append({"type": typ, "text": text[max(0, a - 15):b + 15], "why": FLAG_HELP[typ], "source": "code"})

    for m in re.finditer(r"\b[Aa]h\b", text):
        if lang == "Telugu":
            add(m, "AH_AMBIGUOUS")
        else:
            pre = text[:m.start()].rstrip()
            if not pre or pre[-1] in ".?!":
                add(m, "AH_AMBIGUOUS")
    if lang == "Gujarati":
        for m in re.finditer(r"\bhuh\b(?!\?)", text):
            add(m, "HUH_YES")
    for m in re.finditer(rf"(?<=[^\s.?!]) ({FILL_RX}) (?=[^\s.,?!<])", text):
        add(m, "FILLER_COMMA", m.span(1))
    for m in re.finditer(rf", ({FILL_RX})[.,]? (?=[^\s])", text):
        add(m, "FILLER_STANDALONE", m.span(1))
    s = text.strip()
    if re.match(rf"(?:{FILL_RX}|ah)\b", s, re.I):
        out.append({"type": "FILLER_EDGE", "text": s[:25], "why": FLAG_HELP["FILLER_EDGE"], "source": "code"})
    if re.search(rf"\b(?:{FILL_RX}|ah)[.,?!]?$", s, re.I):
        out.append({"type": "FILLER_EDGE", "text": s[-25:], "why": FLAG_HELP["FILLER_EDGE"], "source": "code"})
    for m in re.finditer(rf"\b({FILL_RX})[,.]? \1\b", text):
        add(m, "REPEATED_FILLER")
    for m in re.finditer(r"(?<=\S), okay\b", text):
        add(m, "OKAY_BOUNDARY")
    return out
