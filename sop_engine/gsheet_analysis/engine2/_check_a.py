"""Quick Tier A check: per-rule good/bad/neutral vs GT_fixed on the original transcripts (and on the GT)."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tier_a import run_tier_a  # noqa: E402

EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}
pairs = {json.loads(l)["id"]: json.loads(l) for l in open(HERE.parent / "pairs.jsonl")}
fixed = {json.loads(l)["id"]: json.loads(l) for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}


def we(a, b):
    return Levenshtein.distance(a.split(), b.split())


src = sys.argv[1] if len(sys.argv) > 1 else "original"
stats = defaultdict(lambda: [0, 0, 0])
bad, blocked = [], []
tot0 = tot1 = n = 0
for rid, p in pairs.items():
    if rid in EXCLUDE:
        continue
    ref = fixed[rid]["gt_fixed"]
    text = p[src]
    out, edits, blk = run_tier_a(text, p["lang"])
    tot0 += we(text, ref); tot1 += we(out, ref); n += len(ref.split())
    for e in edits:
        d = we(e["text_after"], ref) - we(e["text_before"], ref)
        stats[e["rule"]][0 if d < 0 else 1 if d > 0 else 2] += 1
        if d > 0:
            bad.append(f"{e['rule']}\t{rid}\t{e['context_before']}  →  {e['context_after']}")
    for e in blk:
        blocked.append(f"{e['rule']}\t{rid}\t{e['context_before']}  →  {e['after']!r}")
lines = [f"{src}: WER vs GT_fixed {tot0/n:.4f} -> {tot1/n:.4f}"]
lines += [f"{k:28s} good {v[0]:3d} bad {v[1]:3d} neutral {v[2]:3d}" for k, v in sorted(stats.items())]
lines += ["", "BAD:"] + bad + ["", "BLOCKED:"] + blocked
(HERE / f"_check_{src}.txt").write_text("\n".join(lines))
