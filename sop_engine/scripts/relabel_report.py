"""Re-labelling report for QC (decision sheet 29 Nov 2026): where do Batch-1 reviewer corrections conflict with
the QC-approved rules? Train + dev only (the test split stays locked).

  A. reviewer omitted a QC CODE RULE: the code rules still change the reviewer's SOP target
  B. reviewer made a change the QC answers rule out (Gujarati ah/eh -> uh; name glued to an honorific)
Plus a random 25-row sample (seed 1729) with input / reviewer target / engine output for QC to spot-check.

Writes outputs/relabel_report.xlsx (gitignored: contains transcript text) and experiments/relabel_report.md
(counts only). Usage: python scripts/relabel_report.py --runs i10_qc i10_qc_train"""
import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.llm import load_config  # noqa: E402
from engine.pipeline import process  # noqa: E402
from eval.align import align  # noqa: E402

HON = re.compile(r"[A-Za-z](?:ભાઈ|બેન|બહેન|ભાભી|સાહેબ|સાબ|साहब|గారు|అన్న|అక్క)")


def ctx(text, a, n=35):
    return text[max(0, a - n):a + n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=["i10_qc", "i10_qc_train"])
    a = ap.parse_args()
    cfg = load_config()
    rows = [json.loads(l) for l in open(ROOT / "data/labeled/rows_labeled.jsonl")]
    rows = [r for r in rows if r["split"] in ("train", "dev")]
    outs = {}
    for run in a.runs:
        f = ROOT / f"experiments/runs/{run}/outputs.jsonl"
        if f.exists():
            outs.update({o["row"]: o for o in map(json.loads, open(f))})
    conf = []
    for r in rows:
        tgt = r["sop_target_clean"]
        o = process(tgt, r["lang"], None, cfg, {"llm_stages": False})
        for e in o["edits"]:
            conf.append({"row": r["row"], "split": r["split"], "lang": r["lang"], "type": "A reviewer omitted QC code rule",
                         "rule_id": e["rule_id"], "reviewer_wrote": e["before"], "qc_rule_gives": e["after"],
                         "context (reviewer target)": ctx(tgt, e.get("char_start", 0))})
        _, _, hunks = align(r["input"], tgt)
        for h in hunks:
            gu_ah = r["lang"] == "gu" and re.fullmatch(r"(?i)[ae]h[.,?]?", h.src_text.strip() or "x") and \
                h.tgt_text.strip().lower().startswith("uh")
            hon = bool(HON.search(h.tgt_text)) and not HON.search(h.src_text)
            if gu_ah or hon:
                conf.append({"row": r["row"], "split": r["split"], "lang": r["lang"],
                             "type": "B reviewer change ruled out by QC",
                             "rule_id": "FILLER_AH_EH (gu: may stay)" if gu_ah else "SPLIT_EXCEPTIONS (honorific stays separate)",
                             "reviewer_wrote": h.tgt_text, "qc_rule_gives": h.src_text,
                             "context (reviewer target)": h.ctx_before[-30:] + " ⟨" + h.tgt_text + "⟩ " + h.ctx_after[:30]})
    random.seed(1729)
    sample = random.sample([r for r in rows if r["row"] in outs], 25)
    samp = []
    for r in sorted(sample, key=lambda r: (r["lang"], int(r["row"]))):
        o = outs[r["row"]]
        samp.append({"row": r["row"], "split": r["split"], "lang": r["lang"], "annotator_input": r["input"],
                     "reviewer_target (SOP only)": r["sop_target_clean"], "engine_output": o["text"],
                     "engine_fixes": "\n".join(o.get("review", [])),
                     "engine_suggestions": "\n".join(o.get("suggestions", [])),
                     "engine_audio_flags": "\n".join(f"{f['after']}: {f['reason']}" for f in o.get("audio_flags", [])),
                     "QC verdict (fill in)": "", "QC notes": ""})
    (ROOT / "outputs").mkdir(exist_ok=True)
    with pd.ExcelWriter(ROOT / "outputs/relabel_report.xlsx") as xw:
        pd.DataFrame(conf).to_excel(xw, sheet_name="conflicts", index=False)
        pd.DataFrame(samp).to_excel(xw, sheet_name="qc_sample_25", index=False)
    c = Counter((x["lang"], x["type"][0], x["rule_id"]) for x in conf)
    nrows = Counter(x["lang"] for x in {(x["row"], x["lang"]): x for x in conf}.values())
    md = ["# Re-labelling report (train + dev; test locked)", "",
          f"Rows checked: {len(rows)}. Rows with at least one conflict: gu {nrows['gu']}, te {nrows['te']}.", "",
          "| lang | type | rule | count |", "|---|---|---|---|"]
    md += [f"| {l} | {t} | {rid} | {n} |" for (l, t, rid), n in sorted(c.items(), key=lambda x: (x[0][0], -x[1]))]
    md += ["", "Type A = the reviewer's SOP target still violates a QC-approved code rule (reviewer omission).",
           "Type B = the reviewer made a change the QC answers rule out.",
           "Full list + a random 25-row QC spot-check sample: `outputs/relabel_report.xlsx` (not committed)."]
    (ROOT / "experiments/relabel_report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
