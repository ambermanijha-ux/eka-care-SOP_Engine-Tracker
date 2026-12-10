"""Word-align every (2une transcript, ground truth) pair, classify each diff hunk, and
measure how much WER each class is responsible for (oracle: fix only that class).

Inputs : gsheet_analysis/pairs.jsonl (from extract_pairs.py)
Outputs: gsheet_analysis/hunks.jsonl        one line per hunk
         gsheet_analysis/rows_view/*.txt    human/agent-readable per-row diffs, batched
         gsheet_analysis/summary.json       per-class counts + oracle WER
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent

PUNCT = ".,?!;:।॥\"'“”‘’…-–—()"
FILLERS = {"uh", "umm", "hmm", "umhm", "uhuh", "huh", "tch", "ah", "eh", "um", "hm", "mm", "uhm", "mhm"}
AFFIRM = {"ఆ", "హా", "હા", "હાં", "हां", "हाँ", "హ", "yeah", "yes", "okay", "ok", "sir", "అవును", "హు"}
PAIR = re.compile(r"\[([^\[\]]*)\]\s*\{([^{}]*)\}")


def strip_punct(s: str) -> str:
    return "".join(ch for ch in s if ch not in PUNCT)


def spoken(s: str) -> str:
    """Spoken projection: [spoken]{written} -> spoken."""
    return PAIR.sub(lambda m: m.group(1), s)


def written(s: str) -> str:
    return PAIR.sub(lambda m: m.group(2), s)


def script_of(tok: str) -> str:
    kinds = set()
    for ch in tok:
        if ch.isalpha() or unicodedata.category(ch).startswith("M"):
            name = unicodedata.name(ch, "")
            kinds.add(name.split()[0] if name else "?")
    if not kinds:
        return "none"
    if kinds == {"LATIN"}:
        return "latin"
    if kinds <= {"GUJARATI"}:
        return "gujarati"
    if kinds <= {"TELUGU"}:
        return "telugu"
    if kinds <= {"DEVANAGARI"}:
        return "devanagari"
    return "mixed"


def norm_words(s: str) -> list[str]:
    """Lenient WER view: drop punctuation, lowercase."""
    return [w for w in (strip_punct(t).lower() for t in s.split()) if w]


def classify(src: list[str], gt: list[str]) -> tuple[str, str]:
    a, b = " ".join(src), " ".join(gt)
    ja, jb = "".join(src), "".join(gt)
    if ja == jb:
        return "SPACING", "join/split only"
    pa, pb = strip_punct(ja), strip_punct(jb)
    if pa == pb:
        if src and gt and len(src) == len(gt) and [strip_punct(x) for x in src] == [strip_punct(x) for x in gt]:
            return "PUNCT", "punctuation only"
        return "PUNCT", "punctuation + spacing"
    if pa.lower() == pb.lower():
        if strip_punct(a) == strip_punct(b) or True:
            return "CASE", "case (+punct/spacing)"
    has_br = any(c in a + b for c in "[]{}")
    if has_br:
        sa, sb = strip_punct(spoken(a)).lower().replace(" ", ""), strip_punct(spoken(b)).lower().replace(" ", "")
        if sa == sb:
            return "NOTATION", "bracket format only, spoken side same"
        wa, wb = strip_punct(written(a)).lower().replace(" ", ""), strip_punct(written(b)).lower().replace(" ", "")
        if wa == wb:
            return "NOTATION", "spoken side changed, written value same"
        return "NOTATION_CONTENT", "bracket pair with spoken+written change"
    if ("<is>" in a) != ("<is>" in b) or a.count("<is>") != b.count("<is>"):
        return "IS_TAG", "<is> added/removed"
    na = [strip_punct(x).lower() for x in src]
    nb = [strip_punct(x).lower() for x in gt]
    fa = [x for x in na if x and x not in FILLERS]
    fb = [x for x in nb if x and x not in FILLERS]
    if fa == fb:
        sa_f = [x for x in na if x in FILLERS]
        sb_f = [x for x in nb if x in FILLERS]
        if sa_f and sb_f:
            return "FILLER", "filler variant/count changed"
        if sb_f:
            return "FILLER", "filler inserted"
        return "FILLER", "filler deleted"
    # ah/eh/huh -> affirmation word
    ra = [x for x in na if x and x not in FILLERS | AFFIRM]
    rb = [x for x in nb if x and x not in FILLERS | AFFIRM]
    if ra == rb:
        return "AFFIRM", "affirmation/filler swap or insert"
    if any(ch.isdigit() for ch in a + b) and not all(ch.isdigit() for ch in strip_punct(ja + jb)):
        return "NUMBER", "digits vs words"
    sca = {script_of(x) for x in src if strip_punct(x)}
    scb = {script_of(x) for x in gt if strip_punct(x)}
    if src and gt and sca != scb and len(src) == len(gt) and (sca | scb) & {"latin"}:
        return "SCRIPT", "Latin vs native script"
    if not src:
        return "LEX_INSERT", "words missing in original"
    if not gt:
        return "LEX_DELETE", "extra words in original"
    ratio = Levenshtein.normalized_similarity(pa.lower(), pb.lower())
    if ratio >= 0.6:
        return "LEX_SPELL", f"near spelling (sim {ratio:.2f})"
    return "LEX_SUB", f"different words (sim {ratio:.2f})"


def hunks(src: list[str], gt: list[str]):
    ops = [o for o in Levenshtein.opcodes(src, gt) if o.tag != "equal"]
    merged = []
    for o in ops:
        if merged and merged[-1][1] == o.src_start and merged[-1][3] == o.dest_start:
            merged[-1][1], merged[-1][3] = o.src_end, o.dest_end
        else:
            merged.append([o.src_start, o.src_end, o.dest_start, o.dest_end])
    return merged


def apply(src: list[str], gt: list[str], hs, keep) -> list[str]:
    out, i = [], 0
    for (s0, s1, d0, d1), k in zip(hs, keep):
        out += src[i:s0]
        out += gt[d0:d1] if k else src[s0:s1]
        i = s1
    return out + src[i:]


def main():
    pairs = [json.loads(l) for l in (HERE / "pairs.jsonl").read_text().splitlines()]
    all_hunks = []
    view = defaultdict(list)
    per_row = []
    for p in pairs:
        src, gt = p["original"].split(), p["ground_truth"].split()
        hs = hunks(src, gt)
        row_h = []
        for n, (s0, s1, d0, d1) in enumerate(hs):
            cls, sub = classify(src[s0:s1], gt[d0:d1])
            # include one context word each side for readability
            ctx_l = src[s0 - 1] if s0 else "^"
            ctx_r = src[s1] if s1 < len(src) else "$"
            werr = Levenshtein.distance(src[s0:s1], gt[d0:d1])
            h = {"row": p["id"], "lang": p["lang"], "n": n, "cls": cls, "sub": sub,
                 "src": " ".join(src[s0:s1]), "gt": " ".join(gt[d0:d1]),
                 "ctx": f"{ctx_l} … {ctx_r}", "word_errors": werr, "span": [s0, s1, d0, d1]}
            row_h.append(h)
            all_hunks.append(h)
        per_row.append((p, src, gt, hs, row_h))

    classes = sorted({h["cls"] for h in all_hunks})
    summary = {"rows": len(pairs), "hunks": len(all_hunks), "by_lang": {}}
    for lang in ("Gujarati", "Telugu", "ALL"):
        rows = [r for r in per_row if lang == "ALL" or r[0]["lang"] == lang]
        ref = sum(len(r[2]) for r in rows)
        base = sum(Levenshtein.distance(r[1], r[2]) for r in rows)
        ref_n = sum(len(norm_words(r[0]["ground_truth"])) for r in rows)
        base_n = sum(Levenshtein.distance(norm_words(r[0]["original"]), norm_words(r[0]["ground_truth"])) for r in rows)
        stats = {"rows": len(rows), "ref_words": ref, "word_errors": base, "wer_raw": base / ref,
                 "wer_lenient(no punct, lowercase)": base_n / ref_n, "classes": {}}
        for c in classes:
            fixed = 0
            n_h = 0
            rows_touched = 0
            for p, src, gt, hs, rh in rows:
                keep = [h["cls"] == c for h in rh]
                n_h += sum(keep)
                rows_touched += any(keep)
                fixed += Levenshtein.distance(apply(src, gt, hs, keep), gt)
            stats["classes"][c] = {"hunks": n_h, "rows": rows_touched,
                                   "oracle_wer_if_fixed": fixed / ref,
                                   "abs_wer_drop": (base - fixed) / ref,
                                   "share_of_errors": (base - fixed) / base if base else 0}
        summary["by_lang"][lang] = stats
    sub_counts = Counter((h["lang"][:2], h["cls"], h["sub"].split(" (")[0]) for h in all_hunks)
    summary["subclasses"] = {" | ".join(k): v for k, v in sorted(sub_counts.items(), key=lambda x: -x[1])}

    (HERE / "hunks.jsonl").write_text("".join(json.dumps(h, ensure_ascii=False) + "\n" for h in all_hunks))
    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))

    # agent-readable batches of ~25 rows
    vd = HERE / "rows_view"
    vd.mkdir(exist_ok=True)
    for lang in ("Gujarati", "Telugu"):
        rows = [r for r in per_row if r[0]["lang"] == lang]
        for b in range(0, len(rows), 25):
            lines = []
            for p, src, gt, hs, rh in rows[b:b + 25]:
                lines.append(f"### {p['id']}  reviewer={p['reviewer']} verdict={p['verdict']} dup_group={p['dup_group']}")
                lines.append(f"REVIEWER_COMMENT: {p['reviewer_comment']}")
                if p["sheet_comment"]:
                    lines.append(f"SHEET_COMMENT: {p['sheet_comment']}")
                lines.append(f"ORIGINAL: {p['original']}")
                lines.append(f"GT      : {p['ground_truth']}")
                lines.append(f"word_errors={Levenshtein.distance(src, gt)} ref_words={len(gt)}")
                for h in rh:
                    lines.append(f"  h{h['n']} [{h['cls']}/{h['sub']}] «{h['src']}» -> «{h['gt']}»   ctx: {h['ctx']}")
                lines.append("")
            (vd / f"{lang[:2].upper()}_{b // 25 + 1:02d}.txt").write_text("\n".join(lines))

    for lang, s in summary["by_lang"].items():
        print(f"\n== {lang}: rows {s['rows']} ref_words {s['ref_words']} errors {s['word_errors']} "
              f"WER raw {s['wer_raw']:.4f} lenient {s['wer_lenient(no punct, lowercase)']:.4f}")
        for c, v in sorted(s["classes"].items(), key=lambda x: -x[1]["abs_wer_drop"]):
            print(f"  {c:17s} hunks {v['hunks']:4d} rows {v['rows']:3d}  WER drop {v['abs_wer_drop']*100:6.2f} pt"
                  f"  share {v['share_of_errors']*100:5.1f}%")


if __name__ == "__main__":
    main()
