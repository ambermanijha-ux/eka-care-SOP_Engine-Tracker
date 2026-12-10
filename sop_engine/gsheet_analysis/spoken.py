"""Spoken-content projection used by every guard (GT fixes and engine edits).

Two texts have the same projection when they differ only in form: case, punctuation, spacing/joins, bracket
notation (the {written} side is dropped, the [spoken] side kept), small English number words vs digits, and
the hesitation spellings ah / eh / uh. Any other difference means a spoken word was added, removed or changed.
"""
from __future__ import annotations

import re
import unicodedata

PAIR = re.compile(r"\[([^\[\]{}]*)\]\{[^{}]*\}")
BRACE = re.compile(r"\{[^{}]*\}")
NUMS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split())}
NUMS.update({"thirty": "30", "forty": "40", "fourty": "40", "fifty": "50", "sixty": "60", "seventy": "70",
             "eighty": "80", "ninety": "90", "ninty": "90", "nought": "not"})  # [one not six] = nought misspelt
HESITATION = {"ah", "eh", "uh"}
SPELLING = {"nineth": "ninth", "ninty": "ninety"}


def spoken_tokens(text: str) -> list[str]:
    t = unicodedata.normalize("NFC", text)
    t = PAIR.sub(lambda m: " " + m.group(1) + " ", t)
    t = BRACE.sub(" ", t)
    t = t.replace("<is>", " ⟨is⟩ ")
    t = re.sub(r"[\[\]{}<>]", " ", t)
    t = t.lower()
    t = re.sub(r"[.,?!;:\"'‘’“”।॥\-]", " ", t)
    out = []
    for w in t.split():
        w = SPELLING.get(w, w)
        w = NUMS.get(w, w)
        out.append("uh" if w in HESITATION else w)
    return out


def spoken_projection(text: str) -> str:
    """Spoken content with all spacing removed (joins/splits are form, not content)."""
    return "".join(spoken_tokens(text))
