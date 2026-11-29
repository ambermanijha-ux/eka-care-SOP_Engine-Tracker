"""Token alignment + hunk extraction between two transcripts."""
from __future__ import annotations

from dataclasses import dataclass, field

from rapidfuzz.distance import Levenshtein

from engine.tokens import Tok, detok, tokenize


@dataclass
class Hunk:
    i1: int
    i2: int
    j1: int
    j2: int
    src: list[str]          # keys
    tgt: list[str]          # keys
    src_text: str
    tgt_text: str
    ctx_before: str = ""
    ctx_after: str = ""
    label: str = ""         # SOP | AUDIO | MIXED
    rule_id: str = ""
    category: str = ""
    sop_text: str | None = None  # for MIXED: the SOP-only version of the hunk (tgt-side surface text)
    how: str = ""
    extra: dict = field(default_factory=dict)

    def to_dict(self):
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


def edit_distance(a: list[str], b: list[str]) -> int:
    return Levenshtein.distance(a, b)


def _surface(toks: list[Tok], a: int, b: int) -> str:
    return detok(toks[a:b]).strip() if b > a else ""


def align(src: str, tgt: str) -> tuple[list[Tok], list[Tok], list[Hunk]]:
    st, tt = tokenize(src), tokenize(tgt)
    sk, tk = [t.key for t in st], [t.key for t in tt]
    ops = Levenshtein.opcodes(sk, tk)
    hunks: list[Hunk] = []
    cur = None
    for op in ops:
        if op.tag == "equal":
            if cur:
                hunks.append(cur); cur = None
            continue
        if cur is None:
            cur = [op.src_start, op.src_end, op.dest_start, op.dest_end]
        else:
            cur[1], cur[3] = op.src_end, op.dest_end
    if cur:
        hunks.append(cur)
    out = []
    for i1, i2, j1, j2 in hunks:
        out.append(Hunk(i1, i2, j1, j2, sk[i1:i2], tk[j1:j2], _surface(st, i1, i2), _surface(tt, j1, j2),
                        ctx_before=_surface(st, max(0, i1 - 6), i1), ctx_after=_surface(st, i2, min(len(st), i2 + 6))))
    return st, tt, out


def apply_hunks(st: list[Tok], tt: list[Tok], hunks: list[Hunk]) -> str:
    """Rebuild target text, taking tgt tokens for SOP hunks, src tokens for AUDIO
    hunks, and the provided sop_text for MIXED hunks. Equal regions come from tgt."""
    res: list[Tok] = []
    j = 0
    for h in hunks:
        res.extend(tt[j:h.j1])
        if h.label == "AUDIO":
            res.extend(Tok(t.text, t.ws, t.kind, t.start) for t in st[h.i1:h.i2])
        elif h.label == "MIXED" and h.sop_text is not None:
            ws = tt[h.j1].ws if h.j2 > h.j1 else (st[h.i1].ws if h.i2 > h.i1 else " ")
            if h.sop_text.strip():
                seg = tokenize(h.sop_text.strip())
                if seg:
                    seg[0].ws = ws if seg[0].kind != "punct" else ""
                res.extend(seg)
        else:
            res.extend(tt[h.j1:h.j2])
        j = h.j2
    res.extend(tt[j:])
    if (res and hunks and hunks[0].j1 == 0 and res[0].ws and not (tt and res[0] is tt[0])
            and not (st and res[0].ws == st[0].ws and res[0].text == st[0].text)):
        res[0] = Tok(res[0].text, "", res[0].kind, res[0].start)
    s = detok(res)
    return s
