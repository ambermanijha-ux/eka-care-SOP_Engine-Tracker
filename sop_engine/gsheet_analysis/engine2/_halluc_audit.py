"""Evidence for 'is the LLM hallucinating?': what Tier B proposed, what the guards blocked, and whether applied edits agree with GT_fixed."""
import json
import sys
from collections import Counter
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from spoken import spoken_projection  # noqa: E402

EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}
fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}
res = [json.loads(l) for l in open(HERE / "out/results.jsonl")]
out = []

r0 = res[0]
out.append("record keys: " + ", ".join(r0.keys()))
for k in ("b_edits", "b_suggestions", "b_rejected"):
    ex = next((r[k][0] for r in res if r[k]), None)
    out.append(f"{k} keys: {list(ex.keys()) if ex else None}")

n_app = sum(len(r["b_edits"]) for r in res)
n_sug = sum(len(r["b_suggestions"]) for r in res)
n_rej = sum(len(r["b_rejected"]) for r in res)
out.append(f"\nTier B: applied atoms {n_app}, single-model suggestions {n_sug}, guard-rejected {n_rej}")
out.append("reject reasons: " + json.dumps(Counter(e.get("blocked_reason", "?").split("'")[0].strip()
                                                    for r in res for e in r["b_rejected"]).most_common(), ensure_ascii=False))
out.append("applied by category: " + json.dumps(Counter(e["rule"] for r in res for e in r["b_edits"]).most_common()))

# spoken projection: tierA -> final must be identical (B may not change what was said)
bad_sp = [r["id"] + "/" + r["src"] for r in res if spoken_projection(r["tierA"]) != spoken_projection(r["final"])]
bad_sp_a = [r["id"] + "/" + r["src"] for r in res if spoken_projection(r["input"]) != spoken_projection(r["tierA"])]
out.append(f"rows where Tier B changed spoken words: {len(bad_sp)} {bad_sp[:10]}")
out.append(f"rows where Tier A changed spoken words: {len(bad_sp_a)} {bad_sp_a[:10]}")


def we(a, b):
    return Levenshtein.distance(a.split(), b.split())


# row-level effect of B against GT_fixed
g = b = s = 0
worse = []
for r in res:
    if r["id"] in EXCLUDE or not r["b_edits"]:
        continue
    ref = fixed[r["id"]]
    d = we(r["final"], ref) - we(r["tierA"], ref)
    if d < 0:
        g += 1
    elif d > 0:
        b += 1; worse.append(f"{r['id']}/{r['src']} +{d}: " + "; ".join(f"{e['before']!r}->{e['after']!r}" for e in r["b_edits"]))
    else:
        s += 1
out.append(f"\nrows with B edits vs GT_fixed: better {g}, worse {b}, same {s}")
out += worse
cat = Counter()
for r in res:
    if r["id"] in EXCLUDE:
        continue
    ref = fixed[r["id"]]
    for e in r["b_edits"]:
        d = we(e["text_after"], ref) - we(e["text_before"], ref)
        cat[(e["rule"], "good" if d < 0 else "bad" if d > 0 else "neutral")] += 1
out.append("\nper-atom effect vs GT_fixed:")
for rule in sorted({k[0] for k in cat}):
    out.append(f"  {rule:20s} good {cat[(rule, 'good')]:3d} bad {cat[(rule, 'bad')]:3d} neutral {cat[(rule, 'neutral')]:3d}")
(HERE / "out/_halluc_audit.txt").write_text("\n".join(out))
