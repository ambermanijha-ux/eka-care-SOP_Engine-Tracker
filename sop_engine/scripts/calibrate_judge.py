"""Judge calibration on TRAIN gold SOP hunks owned by LLM stages: how often does the Sarvam
verification check accept a correct edit (per rule family)? Rows train-only."""
import json, sys, yaml
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from eval.align import align
from engine.tokens import detok
from engine.llm import LLM, load_config
from engine.stages import check_question, run_judge
from engine.normalizer import normalize
cfg = load_config(); llm = LLM(cfg)
llm.cfg["judge_veto_rules"] = [r["id"] for r in yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))]  # judge every family
print("judge model:", llm.cfg.get("judge_model", "sarvam"))
owner = {r["id"]: r["owner"] for r in yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))}
rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
H = defaultdict(list)
for h in map(json.loads, open(ROOT / "data/labeled/hunks.jsonl")): H[h["row"]].append(h)
items = []
for rid, r in rows.items():
    if r["split"] != "train": continue
    st, tt, _ = align(r["input"], r["ground_truth"] or r["input"])
    for h in H.get(rid, []):
        if h["label"] != "SOP" or owner.get(h["rule_id"]) not in ("gpt", "gemini") and not (h["rule_id"] == "FILLER_AH_EH" and r["lang"] == "te"): continue
        a, b = max(0, h["i1"] - 1), min(len(st), h["i2"] + 1)
        ja, jb = h["j1"] - (h["i1"] - a), h["j2"] + (b - h["i2"])
        if ja < 0 or [t.text for t in st[a:h["i1"]]] != [t.text for t in tt[ja:h["j1"]]] or [t.text for t in st[h["i2"]:b]] != [t.text for t in tt[h["j2"]:jb]]: continue
        e = {"rule_id": h["rule_id"], "before": detok(st[a:b]).strip(), "after": detok(tt[ja:jb]).strip()}
        if check_question(e, r["lang"]):
            items.append((rid, r, e))
def go(x):
    rid, r, e = x
    j = run_judge(llm, normalize(r["input"], r["lang"])[0], [e], "", r["lang"], cfg["prompt_versions"]["judge"], tag="calib", scan=False)
    return rid, e, j["decisions"][0]
res = llm.map(go, items)
acc = Counter(); n = Counter()
for rid, e, d in res:
    n[e["rule_id"]] += 1; acc[e["rule_id"]] += d["decision"] == "accept"
    if d["decision"] != "accept": print("REJ", rid, e["rule_id"], repr(e["before"]), "->", repr(e["after"]), "|", d["reason"][:140])
print()
for k in sorted(n): print(f"{k:28s} accept {acc[k]}/{n[k]}")
print("total", sum(acc.values()), "/", sum(n.values()), "| cost", llm.run_stats["cost_usd"])
