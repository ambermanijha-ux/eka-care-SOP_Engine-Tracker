"""Fail if any dev/test transcript 6-gram (whitespace tokens) appears in prompts/, rules/ or engine/.
Usage: python scripts/check_leakage.py   (exit 1 on leakage)"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
N = 6


def grams(s):
    w = (s or "").split()
    return {" ".join(w[i:i + N]) for i in range(len(w) - N + 1)}


rows = [json.loads(l) for l in open(ROOT / "data/rows.jsonl")]
bad_grams = set()
for r in rows:
    if r["split"] in ("dev", "test"):
        for k in ("input", "ground_truth"):
            bad_grams |= grams(r[k])
# exclude grams that also occur in train (shared boilerplate is not leakage)
train_grams = set()
for r in rows:
    if r["split"] == "train":
        train_grams |= grams(r["input"]) | grams(r["ground_truth"])
bad_grams -= train_grams

hits = []
for d in ("prompts", "rules", "engine"):
    for p in (ROOT / d).rglob("*"):
        if p.is_file() and p.suffix in (".md", ".yaml", ".yml", ".py", ".jsonl", ".json", ".txt"):
            g = grams(p.read_text(errors="ignore"))
            for x in g & bad_grams:
                hits.append((str(p.relative_to(ROOT)), x))
if hits:
    for h in hits[:50]:
        print("LEAK", h)
    sys.exit(1)
print(f"leakage check OK ({len(bad_grams)} dev/test 6-grams checked)")
