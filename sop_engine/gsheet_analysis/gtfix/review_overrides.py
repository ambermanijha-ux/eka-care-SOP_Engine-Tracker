"""Apply the 'review' tab verdicts (Google Sheet 1VJE-Wi5...) to the ground truth, then WER (rules only).

A 'Wrong' verdict = the 2une original was already correct (reviewer: the change cannot be decided without
the audio), so the 2une word goes back into the ground truth (sheet GT and SOP-corrected GT).

  python review_overrides.py <review.xlsx>  ->  gt_reviewed.jsonl, ../engine2/out/_wer_review.txt
"""
import json
import re
import string
import sys
from pathlib import Path

from openpyxl import load_workbook
from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "engine2"))
from tier_a import run_tier_a  # noqa: E402

# (ID, change #) -> (text right before the word, regex for the GT word, 2une word)
OVERRIDES = {
    ("TE-183", 4): ("కదా ", "ఆ", "ah"),
    ("TE-034", 1): ("note ", "అయిపోతది", "అయిపోద్ది"),
    ("TE-034", 2): ("అంటే ", "హిందీ", "ఇంద్"),
    ("GU-200", 2): ("baby ", "બઉં?", "bone"),
}
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}

ws = load_workbook(sys.argv[1], read_only=True)["review"]
rows = list(ws.values)
H = rows[0]
wrong = {(r[H.index("ID")], int(r[H.index("Change #")])): r[H.index("WRong and why")]
         for r in rows[1:] if r and r[0] and r[0].strip().lower() == "wrong"}
assert set(wrong) == set(OVERRIDES), f"review tab has new 'Wrong' rows to map: {set(wrong) ^ set(OVERRIDES)}"

pairs = [json.loads(l) for l in open(HERE.parent / "pairs.jsonl")]
fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE / "gt_fixed.jsonl")}
out = {p["id"]: {"id": p["id"], "ground_truth": p["ground_truth"], "gt_fixed": fixed[p["id"]], "review": []}
       for p in pairs}
for (rid, n), (pre, old, new) in OVERRIDES.items():
    rec = out[rid]
    for key in ("ground_truth", "gt_fixed"):
        rx = re.compile(re.escape(pre) + f"({old})(?![\\u0A80-\\u0AFF\\u0C00-\\u0C7F])")
        hits = list(rx.finditer(rec[key]))
        assert len(hits) == 1, (rid, key, len(hits))
        m = hits[0]
        rec[key] = rec[key][:m.start(1)] + new + rec[key][m.end(1):]
    rec["review"].append({"change": n, "before": m.group(1), "after": new, "why": wrong[(rid, n)]})
with open(HERE / "gt_reviewed.jsonl", "w") as f:
    for p in pairs:
        f.write(json.dumps(out[p["id"]], ensure_ascii=False) + "\n")

# ---- WER, rules only (Tier A), no LLM
PUNCT = re.compile("[" + re.escape(string.punctuation + "।॥“”‘’…–—") + "]")


def toks(t, lenient):
    return (PUNCT.sub(" ", t.lower()) if lenient else t).split()


def wer(hyps, refs, lenient):
    e = sum(Levenshtein.distance(toks(h, lenient), toks(r, lenient)) for h, r in zip(hyps, refs))
    return 100 * e / sum(len(toks(r, lenient)) for r in refs)


REFS = {  # reference files
    "sheet GT (as delivered)": {p["id"]: p["ground_truth"] for p in pairs},
    "sheet GT (review applied)": {i: r["ground_truth"] for i, r in out.items()},
    "SOP-corrected GT": fixed,
    "SOP-corrected GT (review applied)": {i: r["gt_fixed"] for i, r in out.items()},
}
lang_of = {p["id"]: p["lang"] for p in pairs}
H0 = {p["id"]: p["original"] for p in pairs}
HA = {i: run_tier_a(t, lang_of[i])[0] for i, t in H0.items()}
RA = {k: {i: run_tier_a(t, lang_of[i])[0] for i, t in v.items()} for k, v in REFS.items()}

lines = []
for scope, keep in (("all 244 chunks", lambda i: True), ("240 (corrupt GT rows excluded)", lambda i: i not in EXCLUDE)):
    lines.append(f"== {scope}   (raw WER / lenient WER, %)")
    lines.append(f"{'reference':36s} | {'hyp':12s} {'ref':10s} | {'ALL':>13s} | {'GU':>13s} | {'TE':>13s}")
    for ref_name in REFS:
        for hname, hyp, rname, ref in (("2une", H0, "as is", REFS[ref_name]), ("Rules(2une)", HA, "as is", REFS[ref_name]),
                                       ("2une", H0, "Rules(GT)", RA[ref_name]),
                                       ("Rules(2une)", HA, "Rules(GT)", RA[ref_name])):
            cells = []
            for lang in ("ALL", "GU", "TE"):
                ids = [i for i in H0 if keep(i) and (lang == "ALL" or lang_of[i][:2].upper() == lang)]
                h, r = [hyp[i] for i in ids], [ref[i] for i in ids]
                cells.append(f"{wer(h, r, False):5.2f} / {wer(h, r, True):5.2f}")
            lines.append(f"{ref_name:36s} | {hname:12s} {rname:10s} | " + " | ".join(cells))
        lines.append("")
(HERE.parent / "engine2/out/_wer_review.txt").write_text("\n".join(lines))
print("\n".join(lines))
for r in out.values():
    for x in r["review"]:
        print(r["id"], x)
