"""Write experiments/runs/<run_id>/report.md (+ metrics.json, outputs.jsonl)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HEAD = ["SOP_coverage", "SOP_fix_rate", "SOP_RER", "edit_P", "edit_R", "edit_F1", "identity_rate", "identity_rate_lenient", "content_changes",
        "guard_reverts_per100", "plain_WER", "mWER", "PER", "lint_remaining", "verdict_acc_sop", "verdict_macroF1_sop",
        "verdict_acc_reviewer", "cost_per_row", "latency_per_row"]


def fmt(v):
    if isinstance(v, float):
        return f"{v:.3f}"
    return str(v)


def metrics_table(m: dict, groups=("gu", "te", "all")) -> str:
    lines = ["| metric | " + " | ".join(groups) + " |", "|---|" + "---|" * len(groups)]
    for k in ["rows"] + HEAD:
        lines.append(f"| {k} | " + " | ".join(fmt(m.get(g, {}).get(k, "")) for g in groups) + " |")
    for k, base in [("plain_WER", "plain_WER_in"), ("mWER", "mWER_in"), ("PER", "PER_in"), ("lint_remaining", "lint_in")]:
        lines.append(f"| {k} (input) | " + " | ".join(fmt(m.get(g, {}).get(base, "")) for g in groups) + " |")
    return "\n".join(lines)


def write_report(run_id: str, metrics: dict, outputs: dict, rows: dict, title: str = "", extra_md: str = "") -> Path:
    d = ROOT / "experiments/runs" / run_id
    d.mkdir(parents=True, exist_ok=True)
    m2 = {k: v for k, v in metrics.items() if k != "per_row"}
    json.dump(m2, open(d / "metrics.json", "w"), indent=2, ensure_ascii=False)
    with open(d / "outputs.jsonl", "w") as f:
        for rid, o in outputs.items():
            f.write(json.dumps({"row": rid, **o}, ensure_ascii=False) + "\n")
    md = [f"# Run {run_id}", title, "", "## Metrics (vs sop_target)", metrics_table(metrics), ""]
    md += ["## Coverage (QC buckets): an SOP error counts as covered if fixed, or suggested/flagged at its place",
           "| lang | bucket | n | fixed | suggested/flagged | missed | fix rate | coverage |", "|---|---|---|---|---|---|---|---|"]
    for g in ("gu", "te", "all"):
        cv = metrics.get(g, {}).get("coverage", {})
        for b in ("code", "llm", "audio_flag", "sop"):
            v = cv.get(b)
            if v:
                md.append(f"| {g} | {b} | {v['n']} | {v['fixed']} | {v['flagged']} | {v['missed']} | "
                          f"{fmt(v['fix_rate']) if v['fix_rate'] is not None else '-'} | "
                          f"{fmt(v['coverage']) if v['coverage'] is not None else '-'} |")
        for b in ("suggestions", "flags"):
            v = cv.get(b)
            if v:
                md.append(f"| {g} | {b}: at an SOP error | {v['n']} | {v['at_an_error']} | | | | "
                          f"{fmt(v['precision']) if v['precision'] is not None else '-'} |")
    md += [""]
    md += ["## Per-category edit P/R (all)", "| category | tp | fp | fn | P | R |", "|---|---|---|---|---|---|"]
    for c, v in sorted(metrics["per_category"].items(), key=lambda x: -(x[1]["tp"] + x[1]["fn"] + x[1]["fp"])):
        md.append(f"| {c} | {v['tp']} | {v['fp']} | {v['fn']} | {fmt(v['P']) if v['P'] is not None else '-'} | "
                  f"{fmt(v['R']) if v['R'] is not None else '-'} |")
    rv = metrics["review"]
    md += ["", f"## Review comments (category-level vs SOP-class reviewer entries): P={rv['P']:.3f} R={rv['R']:.3f} F1={rv['F1']:.3f}",
           "| category | tp | fp | fn |", "|---|---|---|---|"]
    for c, v in rv["per_category"].items():
        md.append(f"| {c} | {v['tp']} | {v['fp']} | {v['fn']} |")
    # worst rows
    pr = metrics.get("per_row", {})
    worst = sorted(pr.items(), key=lambda x: -(x[1]["ed_out"] + x[1]["fp"]))[:15]
    md += ["", "## 15 worst rows"]
    for rid, v in worst:
        r, o = rows[rid], outputs[rid]
        md += [f"### row {rid} ({r['lang']}, {r['verdict']}) ed_in={v['ed_in']} ed_out={v['ed_out']} fp={v['fp']} fn={v['fn']} "
               f"verdict gold/eng={v['gold_v']}/{v['eng_v']}",
               f"- **input**: {r['input']}", f"- **output**: {o['text']}", f"- **sop_target**: {r['sop_target']}",
               f"- **edits**: {json.dumps([(e.get('rule_id'), e.get('before'), e.get('after')) for e in o.get('edits', [])], ensure_ascii=False)}",
               f"- **judge**: {json.dumps(o.get('judge_notes', ''), ensure_ascii=False)[:600]}", ""]
    if extra_md:
        md += ["", extra_md]
    (d / "report.md").write_text("\n".join(md))
    return d / "report.md"
