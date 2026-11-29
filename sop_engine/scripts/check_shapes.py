"""Sanity check of engine/shapes.py on TRAIN hunks: SOP hunks should pass their rule's shape,
AUDIO hunks should fail under every LLM-owned rule. Prints pass rates per rule."""
import json, sys, yaml
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from eval.align import align
from engine.tokens import detok
from engine.shapes import shape_ok
owner = {r["id"]: r["owner"] for r in yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))}
rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
H = defaultdict(list)
for h in map(json.loads, open(ROOT / "data/labeled/hunks.jsonl")): H[h["row"]].append(h)
ok, bad, fails = Counter(), Counter(), defaultdict(list)
audio_pass = []
llm_rules = [r for r, o in owner.items() if o in ("gpt", "gemini")]
for rid, r in rows.items():
    if r["split"] != "train": continue
    st, tt, _ = align(r["input"], r["ground_truth"] or r["input"])
    for h in H.get(rid, []):
        a, b = max(0, h["i1"] - 1), min(len(st), h["i2"] + 1)
        ja, jb = h["j1"] - (h["i1"] - a), h["j2"] + (b - h["i2"])
        before, after = detok(st[a:b]).strip(), detok(tt[max(0,ja):jb]).strip()
        if h["label"] == "MIXED": continue
        if h["label"] == "SOP" and owner.get(h["rule_id"]) in ("gpt", "gemini"):
            g, why = shape_ok(h["rule_id"], before, after, r["lang"])
            (ok if g else bad)[h["rule_id"]] += 1
            if not g: fails[h["rule_id"]].append((rid, why, before, after))
        if h["label"] == "AUDIO":
            for rule in llm_rules:
                if shape_ok(rule, before, after, r["lang"])[0]:
                    audio_pass.append((rule, h["rule_id"], before, after)); break
for k in sorted(set(ok) | set(bad)): print(f"{k:28s} pass {ok[k]:3d} fail {bad[k]:3d}")
for k, v in fails.items():
    for x in v[:4]: print("FAIL", k, x)
print("AUDIO hunks passing some LLM rule shape:", len(audio_pass))
for x in audio_pass[:30]: print("  ", x)
