"""List Tier B CASE atoms that increased WER vs GT_fixed, with context and what GT_fixed has."""
import json
from collections import Counter, defaultdict
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}
fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}


def we(a, b):
    return Levenshtein.distance(a.split(), b.split())


by_word = defaultdict(list)
for l in open(HERE / "out/results.jsonl"):
    r = json.loads(l)
    if r["id"] in EXCLUDE:
        continue
    ref = fixed[r["id"]]
    for e in r["b_edits"]:
        if e["rule"] != "B_CASE":
            continue
        if we(e["text_after"], ref) - we(e["text_before"], ref) > 0:
            w = e["before"].strip(".,?!").lower()
            by_word[w].append(f"{r['id']}/{r['src']}: {e['context_before'].strip()}  →  {e['after']}")
cnt = Counter({w: len(v) for w, v in by_word.items()})
out = [f"{sum(cnt.values())} harmful CASE atoms, {len(cnt)} distinct words"]
for w, n in cnt.most_common():
    out.append(f"\n[{n}] {w}")
    out += ["   " + x for x in by_word[w][:2]]
(HERE / "out/_case_bad.txt").write_text("\n".join(out))
