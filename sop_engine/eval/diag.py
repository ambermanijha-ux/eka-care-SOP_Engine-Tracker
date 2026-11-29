"""List engine FP / FN hunks for a run (dev/train analysis only; never copy strings into prompts).
python -m eval.diag <run_id> [fp|fn|id] [target]"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from eval.align import align
run, what = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "fp")
target = sys.argv[3] if len(sys.argv) > 3 else "sop_target_clean"
rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
for o in map(json.loads, open(ROOT / f"experiments/runs/{run}/outputs.jsonl")):
    r = rows[o["row"]]
    assert r["split"] != "test"
    _, _, gold = align(r["input"], r[target]); _, _, eng = align(r["input"], o["text"])
    gk = {(h.i1, h.i2, tuple(h.tgt)): h for h in gold}; ek = {(h.i1, h.i2, tuple(h.tgt)): h for h in eng}
    if what == "id" and not r["identity_set"]: continue
    sel = (set(ek) - set(gk)) if what in ("fp", "id") else (set(gk) - set(ek))
    for k in sorted(sel):
        h = (ek if what in ("fp", "id") else gk)[k]
        rules = [e["rule_id"] for e in o["edits"] if e.get("before") and (e["before"] in h.ctx_before + " " + h.src_text + " " + h.ctx_after or h.src_text in e["before"])]
        print(f"{o['row']:4d} {r['lang']} | {h.ctx_before[-30:]} [[{h.src_text} => {h.tgt_text}]] {h.ctx_after[:30]} | {','.join(sorted(set(rules)))[:60]}")
