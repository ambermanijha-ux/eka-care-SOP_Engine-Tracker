"""Before/after the QC-approved rules, per language, on the same scoring (QC buckets + coverage).
Before = the engine's last pre-QC outputs; after = the QC engine. Train + dev only (test locked).
Usage: python scripts/qc_before_after.py dev:i09_punct_suggest:i10_qc train:final_train:i10_qc_train"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.llm import load_config  # noqa: E402
from engine.pipeline import process  # noqa: E402
from eval.metrics import load_labeled, score  # noqa: E402


def load(run):
    return {o["row"]: o for o in map(json.loads, open(ROOT / f"experiments/runs/{run}/outputs.jsonl"))}


def pct(x):
    return "-" if x is None else f"{100 * x:.1f}%"


def main():
    cfg = load_config()
    rows, H, C = load_labeled()
    for r in rows.values():
        if r["split"] != "test":
            r["sop_target_qc"] = process(r["sop_target_clean"], r["lang"], None, cfg, {"llm_stages": False})["text"]
    md = ["# Before / after the QC-approved rules (decision sheet 29 Nov 2026)", "",
          "Same scoring for both columns. **Fix rate** = SOP errors the engine fixed. **Coverage** = fixed, or "
          "suggested / flagged at the error. Audio-flag items and QC 'not an error' items are excluded from precision, "
          "recall, fix rate and SOP coverage; audio flags have their own row.",
          "Target **reviewer** = Batch-1 reviewer corrections (SOP only). Target **QC-updated** = reviewer target + the "
          "QC code rules the reviewer missed (circular for code rules; QC must confirm via the re-labelling report).", ""]
    for spec in sys.argv[1:]:
        split, before, after = spec.split(":")
        ob, oa = load(before), load(after)
        ids = sorted(set(ob) & set(oa))
        assert all(rows[i]["split"] == split != "test" for i in ids)
        for tname, tgt in (("reviewer", "sop_target_clean"), ("QC-updated", "sop_target_qc")):
            mb, ma = score(ids, ob, rows, H, C, target=tgt), score(ids, oa, rows, H, C, target=tgt)
            md += [f"## {split} ({len(ids)} rows), target: {tname}", "",
                   "| lang | SOP errors | fix rate before → after | coverage before → after | precision before → after | "
                   "audio flags covered (after) | identity lenient before → after |", "|---|---|---|---|---|---|---|"]
            for g in ("gu", "te", "all"):
                b, a = mb[g], ma[g]
                cb, ca = b["coverage"], a["coverage"]
                af = ca["audio_flag"]
                md.append(f"| {g} | {ca['sop']['n']} | {pct(cb['sop']['fix_rate'])} → **{pct(ca['sop']['fix_rate'])}** | "
                          f"{pct(cb['sop']['coverage'])} → **{pct(ca['sop']['coverage'])}** | "
                          f"{b['edit_P']:.3f} → {a['edit_P']:.3f} | {af['flagged']}/{af['n']} | "
                          f"{b['identity_rate_lenient']:.3f} → {a['identity_rate_lenient']:.3f} |")
            md += ["", "| lang | bucket | n | fixed | suggested/flagged | missed |", "|---|---|---|---|---|---|"]
            for g in ("gu", "te"):
                for bk in ("code", "llm", "audio_flag"):
                    v = ma[g]["coverage"][bk]
                    md.append(f"| {g} | {bk} | {v['n']} | {v['fixed']} | {v['flagged']} | {v['missed']} |")
            s = ma["all"]["coverage"]
            md += ["", f"Suggestions at an SOP error: {s['suggestions']['at_an_error']}/{s['suggestions']['n']}; "
                       f"audio flags at an error: {s['flags']['at_an_error']}/{s['flags']['n']} (false-alarm check).", ""]
    out = ROOT / "experiments/qc_before_after.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
