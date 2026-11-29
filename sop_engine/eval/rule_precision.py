"""Per-rule precision of applied edits for a run: an edit counts as correct if its `after` span is in
the target and its `before` span is not (or occurs fewer times). Train/dev only.
python -m eval.rule_precision <run_id> [target]"""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
run = sys.argv[1]; target = sys.argv[2] if len(sys.argv) > 2 else "sop_target_clean"
rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
ok, n, idn = Counter(), Counter(), Counter()
for o in map(json.loads, open(ROOT / f"experiments/runs/{run}/outputs.jsonl")):
    r = rows[o["row"]]; assert r["split"] != "test"
    t = r[target]
    for e in o["edits"] + o.get("suggestion_edits", []):
        if e.get("stage") == "code": continue
        k = (e["stage"], e["rule_id"], r["lang"])
        n[k] += 1
        good = e["after"].strip() in t and (e["before"].strip() not in t or t.count(e["before"].strip()) < r["input"].count(e["before"].strip()))
        ok[k] += good
        idn[k] += r["identity_set"]
print(f"{'stage':7s} {'rule':28s} lang  n  correct  prec  on_identity_rows")
for k in sorted(n, key=lambda k: -n[k]):
    print(f"{k[0]:7s} {k[1]:28s} {k[2]}  {n[k]:3d}  {ok[k]:3d}   {ok[k]/n[k]:.2f}  {idn[k]}")
