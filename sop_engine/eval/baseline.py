"""Phase-2 baselines on train+dev: identity (output = input) and code-only normalizer."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.normalizer import normalize  # noqa: E402
from engine.review_writer import write_review  # noqa: E402
from engine.verdict import verdict  # noqa: E402
from eval.metrics import load_labeled, score  # noqa: E402
from eval.report import metrics_table, write_report  # noqa: E402


def main():
    rows, hunks, comments = load_labeled()
    ids = {s: [r for r, x in rows.items() if x["split"] == s] for s in ("train", "dev")}
    summary = {}
    for name in ("identity", "code_only"):
        for split in ("train", "dev"):
            outs = {}
            for rid in ids[split]:
                r = rows[rid]
                if name == "identity":
                    outs[rid] = {"text": r["input"], "edits": [], "review": [], "verdict": "correct"}
                else:
                    t, e = normalize(r["input"], r["lang"])
                    outs[rid] = {"text": t, "edits": e, "review": write_review(t, e), "verdict": verdict(e)}
            for tgt in ("sop_target", "sop_target_clean"):
                m = score(ids[split], outs, rows, hunks, comments, target=tgt)
                run_id = f"baseline_{name}_{split}" + ("_clean" if tgt.endswith("clean") else "")
                write_report(run_id, m, outs, rows, title=f"Baseline: {name} on {split} (target={tgt})")
                summary[(name, split, tgt)] = m
                print(f"\n== {name} / {split} / {tgt}\n" + metrics_table(m))
    json.dump({f"{a}/{b}/{c}": {g: v for g, v in m.items() if g in ("gu", "te", "all")} for (a, b, c), m in summary.items()},
              open(ROOT / "experiments/baselines.json", "w"), indent=2)


if __name__ == "__main__":
    main()
