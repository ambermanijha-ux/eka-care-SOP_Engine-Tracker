"""WER before/after the engine, on both the original 2une transcript and the ground truth.

  python evaluate.py  ->  out/wer_summary.json, out/rule_perf.json, out/row_wer.json, out/report.txt
Raw WER = whitespace tokens, case- and punctuation-sensitive (formatting errors count).
Lenient WER = lowercase, punctuation stripped (only word content counts).
The 4 rows whose sheet GT is corrupt are excluded from every number.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}


def toks(s, lenient=False):
    s = s or ""
    if lenient:
        s = re.sub(r"[.,?!;:\"'‘’“”।॥]", " ", s.lower())
    return s.split()


def errs(hyp, ref, lenient=False):
    return Levenshtein.distance(toks(hyp, lenient), toks(ref, lenient))


def load():
    pairs = {json.loads(l)["id"]: json.loads(l) for l in open(HERE.parent / "pairs.jsonl")}
    fixed = {json.loads(l)["id"]: json.loads(l) for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}
    res = defaultdict(dict)
    for l in open(OUT / "results.jsonl"):
        r = json.loads(l)
        res[r["id"]][r["src"]] = r
    return pairs, fixed, res


def main():
    pairs, fixed, res = load()
    ids = [i for i in pairs if i not in EXCLUDE]
    T = {}  # text versions per id
    for i in ids:
        o, g = res[i]["original"], res[i]["ground_truth"]
        T[i] = {"orig": o["input"], "orig_A": o["tierA"], "orig_AB": o["final"],
                "gt": g["input"], "gt_A": g["tierA"], "gt_AB": g["final"], "gt_fixed": fixed[i]["gt_fixed"]}

    comparisons = [
        # (name, group, hyp, ref)
        ("Original vs sheet GT", "1. Reference = sheet GT (as delivered)", "orig", "gt"),
        ("Engine A(original) vs sheet GT", "1. Reference = sheet GT (as delivered)", "orig_A", "gt"),
        ("Engine A+B(original) vs sheet GT", "1. Reference = sheet GT (as delivered)", "orig_AB", "gt"),
        ("Original vs GT_fixed", "2. Reference = GT_fixed (SOP-corrected, verified) — PRIMARY", "orig", "gt_fixed"),
        ("Engine A(original) vs GT_fixed", "2. Reference = GT_fixed (SOP-corrected, verified) — PRIMARY", "orig_A", "gt_fixed"),
        ("Engine A+B(original) vs GT_fixed", "2. Reference = GT_fixed (SOP-corrected, verified) — PRIMARY", "orig_AB", "gt_fixed"),
        ("Original vs sheet GT (no engine)", "3. Engine applied to BOTH sides", "orig", "gt"),
        ("A(original) vs A(GT)", "3. Engine applied to BOTH sides", "orig_A", "gt_A"),
        ("A+B(original) vs A+B(GT)", "3. Engine applied to BOTH sides", "orig_AB", "gt_AB"),
        ("Sheet GT vs GT_fixed", "4. How far each GT version is from GT_fixed", "gt", "gt_fixed"),
        ("A(GT) vs GT_fixed", "4. How far each GT version is from GT_fixed", "gt_A", "gt_fixed"),
        ("A+B(GT) vs GT_fixed", "4. How far each GT version is from GT_fixed", "gt_AB", "gt_fixed"),
    ]
    summary, row_wer = [], defaultdict(dict)
    for name, group, h, r in comparisons:
        for lang in ("Gujarati", "Telugu", "All"):
            sel = [i for i in ids if lang == "All" or pairs[i]["lang"] == lang]
            for len_ in (False, True):
                e = sum(errs(T[i][h], T[i][r], len_) for i in sel)
                n = sum(len(toks(T[i][r], len_)) for i in sel)
                summary.append({"group": group, "comparison": name, "hyp": h, "ref": r, "lang": lang,
                                "metric": "lenient" if len_ else "raw", "errors": e, "ref_words": n,
                                "wer": round(e / n, 5) if n else None, "rows": len(sel)})
        for i in ids:
            row_wer[i][f"{h}|{r}"] = errs(T[i][h], T[i][r])

    # row-level better/worse for the before->after pairs
    moves = []
    for label, before, after in [("ref=sheet GT: original -> A+B(original)", "orig|gt", "orig_AB|gt"),
                                 ("ref=GT_fixed: original -> A(original)", "orig|gt_fixed", "orig_A|gt_fixed"),
                                 ("ref=GT_fixed: original -> A+B(original)", "orig|gt_fixed", "orig_AB|gt_fixed"),
                                 ("ref=GT_fixed: A(original) -> A+B(original)", "orig_A|gt_fixed", "orig_AB|gt_fixed"),
                                 ("both sides: (original,GT) -> (A+B(original),A+B(GT))", "orig|gt", "orig_AB|gt_AB")]:
        b = [row_wer[i][after] - row_wer[i][before] for i in ids]
        moves.append({"change": label, "better": sum(x < 0 for x in b), "worse": sum(x > 0 for x in b),
                      "same": sum(x == 0 for x in b),
                      "worse_ids": [i for i, x in zip(ids, b) if x > 0]})

    # per-rule attribution (sequential deltas sum exactly to the total change), vs GT_fixed
    perf = defaultdict(lambda: {"edits": 0, "better": 0, "worse": 0, "neutral": 0, "word_errors_delta": 0})
    edit_rows = []
    for i in ids:
        ref = T[i]["gt_fixed"]
        for src in ("original", "ground_truth"):
            r = res[i][src]
            for e in r["a_edits"] + r["b_edits"]:
                d = errs(e["text_after"], ref) - errs(e["text_before"], ref)
                k = (src, e["rule"])
                p = perf[k]
                p["edits"] += 1
                p["word_errors_delta"] += d
                p["better" if d < 0 else "worse" if d > 0 else "neutral"] += 1
                edit_rows.append({"id": i, "src": src, "tier": e["tier"], "rule": e["rule"], "before": e["before"],
                                  "after": e["after"], "context_before": e.get("context_before"),
                                  "context_after": e.get("context_after"), "delta_vs_gt_fixed": d,
                                  "model": e.get("model", "code"), "why": e.get("why") or e.get("ref", "")})
    rule_perf = [{"src": s, "rule": r, **v} for (s, r), v in sorted(perf.items())]

    json.dump(summary, open(OUT / "wer_summary.json", "w"), ensure_ascii=False, indent=1)
    json.dump(rule_perf, open(OUT / "rule_perf.json", "w"), ensure_ascii=False, indent=1)
    json.dump({"rows": row_wer, "moves": moves}, open(OUT / "row_wer.json", "w"), ensure_ascii=False, indent=1)
    json.dump(edit_rows, open(OUT / "edit_attribution.json", "w"), ensure_ascii=False, indent=1)

    lines = []
    for s in summary:
        if s["metric"] == "raw" or True:
            lines.append(f"{s['comparison']:42s} {s['lang']:8s} {s['metric']:7s} {100 * s['wer']:6.2f}%  "
                         f"({s['errors']}/{s['ref_words']})")
    lines.append("")
    for m in moves:
        lines.append(f"{m['change']:55s} better {m['better']:3d} worse {m['worse']:3d} same {m['same']:3d} "
                     f"worse: {','.join(m['worse_ids'][:30])}")
    lines.append("")
    for p in rule_perf:
        lines.append(f"{p['src']:12s} {p['rule']:26s} edits {p['edits']:3d} better {p['better']:3d} "
                     f"worse {p['worse']:3d} neutral {p['neutral']:3d} Δerr {p['word_errors_delta']:+d}")
    lines.append("\nWORSE EDITS:")
    for e in edit_rows:
        if e["delta_vs_gt_fixed"] > 0:
            lines.append(f"{e['src']:12s} {e['rule']:24s} {e['id']} {e['context_before']}  →  {e['context_after']}")
    (OUT / "report.txt").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
