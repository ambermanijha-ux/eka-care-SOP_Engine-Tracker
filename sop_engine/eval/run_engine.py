"""Run the engine on a split and score it.

python -m eval.run_engine --split dev --run-id v1 [--limit N] [--opts '{"judge": false}']
Primary target: sop_target_clean (checkpoint decision); literal sop_target also reported.
The test split is locked: it only runs with --final AND experiments/FROZEN present."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.llm import LLM, load_config  # noqa: E402
from engine.pipeline import process  # noqa: E402
from eval.metrics import load_labeled, score  # noqa: E402
from eval.report import metrics_table, write_report  # noqa: E402

KEYS = ["SOP_RER", "edit_P", "edit_R", "edit_F1", "identity_rate", "identity_rate_lenient", "content_changes",
        "guard_reverts_per100", "verdict_acc_sop", "verdict_macroF1_sop", "cost_per_row"]


def run(split: str, run_id: str, limit: int | None = None, opts: dict | None = None, final: bool = False,
        rows_override: list[int] | None = None):
    if split == "test" and not (final and (ROOT / "experiments/FROZEN").exists()):
        raise SystemExit("test split is locked (needs --final and experiments/FROZEN)")
    cfg = load_config()
    llm = LLM(cfg)
    rows, hunks, comments = load_labeled()
    ids = rows_override or sorted(r for r, x in rows.items() if x["split"] == split)
    if limit:
        ids = ids[:limit]
    spend0 = llm.total_spend()
    t0 = time.time()
    res = llm.map(lambda rid: (rid, process(rows[rid]["input"], rows[rid]["lang"], llm, cfg, opts, tag=f"{run_id}:{rid}")), ids)
    outs = {rid: o for rid, o in res}
    wall = time.time() - t0
    for o in outs.values():
        o["judge_notes"] = [(j["edit"]["rule_id"], j["edit"]["before"], j["edit"]["after"], j["decision"], j["reason"])
                            for j in o["log"]["judge"] if j["decision"] != "accept"]
    m_clean = score(ids, outs, rows, hunks, comments, target="sop_target_clean")
    m_lit = score(ids, outs, rows, hunks, comments, target="sop_target")
    # secondary: QC-updated target = reviewer target + the deterministic QC code rules (fills reviewer omissions;
    # circular for code rules by construction -> reported separately, confirmed via the re-labelling report)
    for rid in ids:
        rows[rid]["sop_target_qc"] = process(rows[rid]["sop_target_clean"], rows[rid]["lang"], None, cfg,
                                             {"llm_stages": False})["text"]
    m_qc = score(ids, outs, rows, hunks, comments, target="sop_target_qc")
    spent = llm.total_spend() - spend0
    rej = {}
    for o in outs.values():
        for x in o["log"]["rejected"]:
            rej[x["reason"]] = rej.get(x["reason"], 0) + 1
    extra = ["## Literal target (sop_target)", metrics_table(m_lit), "",
             f"## Run info\n- rows {len(ids)}, wall {wall:.0f}s, new spend ${spent:.3f}, opts {json.dumps(opts or {})}",
             f"- prompt versions {json.dumps(cfg['prompt_versions'])}",
             "- guard rejections by reason: " + json.dumps(dict(sorted(rej.items(), key=lambda x: -x[1])), ensure_ascii=False)]
    write_report(run_id, m_clean, outs, rows, title=f"Engine on {split} (primary target = sop_target_clean)",
                 extra_md="\n".join(extra))
    json.dump({"clean": {g: m_clean[g] for g in ("gu", "te", "all") if g in m_clean},
               "qc_target": {g: m_qc[g] for g in ("gu", "te", "all") if g in m_qc},
               "literal": {g: m_lit[g] for g in ("gu", "te", "all") if g in m_lit},
               "review": m_clean["review"], "spend": spent, "rejections": rej},
              open(ROOT / f"experiments/runs/{run_id}/summary.json", "w"), indent=2)
    a, l = m_clean["all"], m_lit["all"]
    print(f"[{run_id}] {split} n={len(ids)} spend=${spent:.3f} wall={wall:.0f}s")
    print("  clean  : " + "  ".join(f"{k}={a[k]:.3f}" for k in KEYS))
    print("  literal: " + "  ".join(f"{k}={l[k]:.3f}" for k in KEYS[:4]))
    for name, M in (("clean", m_clean), ("qc-tgt", m_qc)):
        for g in ("gu", "te", "all"):
            if g not in M:
                continue
            cv = M[g]["coverage"]
            fmt = lambda b: f"{b} {cv[b]['fixed']}+{cv[b]['flagged']}/{cv[b]['n']}"  # noqa: E731
            print(f"  {name:6s} {g:3s} SOP fix {cv['sop']['fix_rate'] or 0:.3f} coverage {cv['sop']['coverage'] or 0:.3f} "
                  f"P {M[g]['edit_P']:.3f} | {fmt('code')} {fmt('llm')} {fmt('audio_flag')} | "
                  f"sugg at-error {cv['suggestions']['at_an_error']}/{cv['suggestions']['n']} "
                  f"flags at-error {cv['flags']['at_an_error']}/{cv['flags']['n']}")
    print(f"  review P/R/F1 = {m_clean['review']['P']:.3f}/{m_clean['review']['R']:.3f}/{m_clean['review']['F1']:.3f}")
    print("  rejections:", json.dumps(dict(sorted(rej.items(), key=lambda x: -x[1])[:12]), ensure_ascii=False))
    print("  total spend so far: $%.2f" % llm.total_spend())
    return m_clean, m_lit, outs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--opts", default="{}")
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args()
    run(a.split, a.run_id, a.limit, json.loads(a.opts), a.final)


if __name__ == "__main__":
    main()
