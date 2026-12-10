"""WER/CER: original 2une vs ground truth, before and after Tier A (rules only)."""
import json
import re
import string
import sys
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tier_a import run_tier_a  # noqa: E402

EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}
pairs = [json.loads(l) for l in open(HERE.parent / "pairs.jsonl")]
fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}
pairs = [p for p in pairs if p["id"] not in EXCLUDE]

PUNCT = re.compile("[" + re.escape(string.punctuation + "।॥“”‘’…–—") + "]")


def norm(t, lenient):
    if lenient:
        t = PUNCT.sub(" ", t.lower())
    return " ".join(t.split())


def score(hyps, refs, lenient):
    we = wn = ce = cn = 0
    for h, r in zip(hyps, refs):
        h, r = norm(h, lenient), norm(r, lenient)
        we += Levenshtein.distance(h.split(), r.split()); wn += len(r.split())
        ce += Levenshtein.distance(h, r); cn += len(r)
    return 100 * we / wn, 100 * ce / cn


A = {}
for p in pairs:
    A[(p["id"], "original")] = run_tier_a(p["original"], p["lang"])[0]
    A[(p["id"], "ground_truth")] = run_tier_a(p["ground_truth"], p["lang"])[0]

rows = []
for lang in ("ALL", "GU", "TE"):
    ps = [p for p in pairs if lang == "ALL" or p["lang"][:2].upper() == lang]
    orig = [p["original"] for p in ps]
    a_orig = [A[(p["id"], "original")] for p in ps]
    gt = [p["ground_truth"] for p in ps]
    a_gt = [A[(p["id"], "ground_truth")] for p in ps]
    gtf = [fixed[p["id"]] for p in ps]
    cases = [
        ("Original vs sheet GT (baseline)", orig, gt),
        ("Rules(Original) vs sheet GT", a_orig, gt),
        ("Rules(Original) vs Rules(sheet GT)", a_orig, a_gt),
        ("Original vs GT_fixed (baseline)", orig, gtf),
        ("Rules(Original) vs GT_fixed", a_orig, gtf),
    ]
    for name, h, r in cases:
        rw, rc = score(h, r, False)
        lw, lc = score(h, r, True)
        rows.append(f"{lang:3s} | {name:36s} | {rw:6.2f} | {rc:6.2f} | {lw:6.2f} | {lc:6.2f}")
    rows.append("")
hdr = f"{'':3s} | {'comparison':36s} | rawWER | rawCER | lenWER | lenCER"
(HERE / "out/_wer_cer_rules.txt").write_text(f"n={len(pairs)} rows\n" + hdr + "\n" + "\n".join(rows))
