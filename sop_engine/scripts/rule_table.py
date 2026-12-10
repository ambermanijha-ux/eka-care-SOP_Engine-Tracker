"""Per-SOP-rule table (train + dev; the test split stays locked), same matching as eval.metrics.score.
Usage: python scripts/rule_table.py <dev_run> <train_run> <out_name>   e.g. i11_ah_caps i11_ah_caps_train i11"""
import json, sys
from collections import defaultdict, Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from engine.llm import load_config
from engine.pipeline import process
from engine.categories import RULE_CATEGORY
from eval.metrics import load_labeled, _hkey, _rule_for, _qc_not_error, bucket, _side_hunks, _overlap
from eval.align import align
cfg = load_config(); rows, H, C = load_labeled()
T = defaultdict(Counter)
DEV, TRAIN, NAME = sys.argv[1:4]
for split, run in (("dev", DEV), ("train", TRAIN)):
    O = {o["row"]: o for o in map(json.loads, open(ROOT/f"experiments/runs/{run}/outputs.jsonl"))}
    for i, o in O.items():
        r = rows[i]; assert r["split"] == split != "test"; L = r["lang"]; inp, tgt, out = r["input"], r["sop_target_clean"], o["text"]
        qct = process(tgt, L, None, cfg, {"llm_stages": False})["text"]
        sti, _, gold = align(inp, tgt); sto, _, eng = align(inp, out); _, _, gq = align(inp, qct)
        lab = [h for h in H.get(i, []) if h["label"] in ("SOP", "MIXED")]
        def gold_rule(h):
            for x in lab:
                if x["i1"] < max(h.i2, h.i1 + 1) and h.i1 < max(x["i2"], x["i1"] + 1):
                    return x["rule_id"]
            return _rule_for(h, sti)
        info = {}
        for h in gold:
            rid = gold_rule(h); b = "not_error" if _qc_not_error(h) else bucket(rid, L)
            info[_hkey(h)] = (rid, b, h)
        excl = {k for k, v in info.items() if v[1] not in ("code", "llm")}
        ek = {_hkey(h): h for h in eng if _hkey(h) not in excl}
        eng_all = {_hkey(h) for h in eng}
        sug = _side_hunks(inp, out, eng_all, o.get("suggestion_edits", []))
        flg = _side_hunks(inp, out, eng_all, o.get("audio_flags", []))
        for k, (rid, b, h) in info.items():
            c = T[(L, rid, b)]; c["n"] += 1
            if b == "not_error": continue
            if k in ek or (b == "audio_flag" and k in eng_all): c["fixed"] += 1
            elif any(_overlap(h.i1, h.i2, x.i1, x.i2) for x in sug) or any(_overlap(h.i1-1, h.i2+1, x.i1, x.i2) for x in flg):
                c["flagged"] += 1
            else: c["missed"] += 1
        qk = {_hkey(h) for h in gq}
        for k, h in ek.items():
            if k in info: continue
            rid = _rule_for(h, sto); b = bucket(rid, L)
            c = T[(L, rid, b)]; c["fp"] += 1; c["fp_qc"] += k in qk
lines = ["| lang | SOP area | rule | bucket | errors | fixed | suggested/flagged | missed | coverage | extra changes (FP) | FP that QC rules require |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
tot = defaultdict(Counter)
for (L, rid, b), c in sorted(T.items(), key=lambda kv: (kv[0][0], RULE_CATEGORY.get(kv[0][1], "OTHER"), -kv[1]["n"])):
    cov = "-" if b == "not_error" or not c["n"] else f"{100*(c['fixed']+c['flagged'])/c['n']:.0f}%"
    lines.append(f"| {L} | {RULE_CATEGORY.get(rid,'OTHER')} | {rid} | {b} | {c['n']} | {c['fixed']} | {c['flagged']} | {c['missed']} | {cov} | {c['fp']} | {c['fp_qc']} |")
    for g in (L, "all"):
        for f in ("n","fixed","flagged","missed","fp","fp_qc"):
            if b in ("code","llm") or f.startswith("fp"): tot[g][f] += c[f]
for g, c in tot.items():
    lines.append(f"| **{g} total (code+llm)** | | | | {c['n']} | {c['fixed']} | {c['flagged']} | {c['missed']} | {100*(c['fixed']+c['flagged'])/c['n']:.0f}% | {c['fp']} | {c['fp_qc']} |")
out = "\n".join(lines); print(out)
(ROOT/f"experiments/{NAME}_rule_table.md").write_text(f"# {NAME}: per-SOP-rule table (train + dev, target = reviewer)\n\n" + out + "\n")
