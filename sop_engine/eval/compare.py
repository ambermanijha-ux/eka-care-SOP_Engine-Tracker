"""Compare two dev runs and apply the Phase-4 keep rule.
keep iff (SOP_RER or edit_F1 improves) and edit_P drops <= 1pt and lenient identity >= min(0.97, base)
and content_changes does not increase.  python -m eval.compare <base_run> <new_run>"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
b, n = (json.load(open(ROOT / f"experiments/runs/{x}/summary.json")) for x in sys.argv[1:3])
B, N = b["clean"]["all"], n["clean"]["all"]
keys = ["SOP_RER", "edit_P", "edit_R", "edit_F1", "identity_rate", "identity_rate_lenient", "content_changes",
        "verdict_acc_sop", "verdict_macroF1_sop", "cost_per_row"]
for k in keys:
    print(f"{k:24s} {B[k]:7.3f} -> {N[k]:7.3f}  ({N[k] - B[k]:+.3f})")
print(f"{'literal SOP_RER':24s} {b['literal']['all']['SOP_RER']:7.3f} -> {n['literal']['all']['SOP_RER']:7.3f}")
print(f"{'review F1':24s} {b['review']['F1']:7.3f} -> {n['review']['F1']:7.3f}")
eps = 1e-9
improves = N["SOP_RER"] > B["SOP_RER"] + eps or N["edit_F1"] > B["edit_F1"] + eps
prec_ok = N["edit_P"] >= B["edit_P"] - 0.01
id_ok = N["identity_rate_lenient"] >= min(0.97, B["identity_rate_lenient"]) - eps
hall_ok = N["content_changes"] <= B["content_changes"]
print("KEEP" if improves and prec_ok and id_ok and hall_ok else "REVERT",
      dict(improves=improves, precision_ok=prec_ok, identity_ok=id_ok, hallucination_ok=hall_ok))
