"""Run the current engine on all 413 Batch-1 rows -> outputs/batch1_engine_output.xlsx
(the Phase-5 frozen engine's export, if present, is kept as outputs/batch1_engine_output_frozen_phase5.xlsx)"""
import json, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from engine.llm import LLM, load_config
from engine.pipeline import process
assert (ROOT / "experiments/FROZEN").exists(), "freeze first"
cfg = load_config(); llm = LLM(cfg)
rows = [json.loads(l) for l in open(ROOT / "data/rows.jsonl")]
lab = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
def run(r):
    if not r["input"].strip():
        return {"text": "", "edits": [], "review": [], "suggestions": [], "verdict": "", "log": {"judge": []}, "cost_usd": 0}
    return process(r["input"], r["lang"], llm, cfg, tag=f"export:{r['row']}")
outs = llm.map(run, rows)
recs = []
for r, o in zip(rows, outs):
    L = lab.get(r["row"], {})
    recs.append({
        "row": r["row"], "language": r["lang"], "split": r["split"], "excluded": r["excluded"],
        "2une_transcripts": r["input"], "engine_transcript": o["text"],
        "engine_review": "\n".join(o["review"]), "engine_suggestions": "\n".join(o.get("suggestions", [])),
        "engine_audio_flags": "\n".join(o.get("audio_flag_lines", [])),
        "engine_verdict": o["verdict"], "ground_truth": r["ground_truth"],
        "sop_target": L.get("sop_target", ""), "reviewer_comment": r["reviewer_comment"], "verdict": r["verdict"],
        "edits_json": json.dumps([{k: e.get(k) for k in ("rule_id", "stage", "before", "after")} for e in o["edits"]], ensure_ascii=False),
        "judge_notes": json.dumps([{"rule_id": j["edit"]["rule_id"], "change": f"{j['edit']['before']} -> {j['edit']['after']}",
                                    "decision": j["decision"], "reason": j.get("reason", "")} for j in o["log"]["judge"]
                                   if j.get("question") or j["decision"] != "accept"], ensure_ascii=False),
    })
df = pd.DataFrame(recs)
cols = ["language", "2une_transcripts", "engine_transcript", "engine_review", "engine_verdict", "ground_truth", "sop_target",
        "reviewer_comment", "verdict", "edits_json", "judge_notes", "engine_suggestions", "engine_audio_flags", "row", "split", "excluded"]
(ROOT / "outputs").mkdir(exist_ok=True)
out = ROOT / "outputs/batch1_engine_output.xlsx"
old = ROOT / "outputs/batch1_engine_output_frozen_phase5.xlsx"
if out.exists() and not old.exists():
    out.rename(old)
df[cols].to_excel(out, index=False)
print("wrote", out, len(df), "rows | run spend $%.3f" % llm.run_stats["cost_usd"], "| total $%.2f" % llm.total_spend())
print(df["engine_verdict"].value_counts().to_dict())
