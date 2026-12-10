"""Apply the QC capitalisation policy of 30 Nov to GT_fixed.

  1. Sentence position never decides case: CASE changes that only capitalised the first word of a sentence are
     reverted (the reviewer's own text is left as typed).
  2. Doctor / Doctors always take a capital D (QC decision 1 Dec, replaces the 30 Nov lowercase rule) — same code
     as Tier A A18_DOCTOR_CAPITAL.
The previous file is kept as gt_fixed_pre_policy.jsonl; the script always starts from it, so it can be re-run.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "engine2"))
from apply import apply_spans, check_edits  # noqa: E402
from spoken import spoken_projection  # noqa: E402
from tier_a import r_doctor_capital  # noqa: E402

FIX = HERE / "gt_fixed.jsonl"
PRE = HERE / "gt_fixed_pre_policy.jsonl"
REF = "QC policy 30 Nov"


def sentence_start_cap(gt, c):
    b, a = c["before"], c["after"]
    if c["cat"] != "CASE" or a == b or a[1:] != b[1:] or not (b[:1].islower() and a[:1] == b[:1].upper()):
        return False
    pre = gt[:c["char_start"]].rstrip()
    return not pre or pre[-1] in ".?!"


def main():
    if not PRE.exists():
        shutil.copy(FIX, PRE)
    pairs = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "pairs.jsonl").read_text().splitlines()}
    rows = [json.loads(l) for l in PRE.read_text().splitlines() if l.strip()]
    log = []
    for r in rows:
        gt = pairs[r["id"]]["ground_truth"]
        keep = [c for c in r["changes"] if not sentence_start_cap(gt, c)]
        drop = [c for c in r["changes"] if sentence_start_cap(gt, c)]
        checked = check_edits(gt, keep)
        assert all(st == "ok" for _, st, _ in checked), r["id"]
        text = apply_spans(gt, [sp for _, st, sp in checked])
        if not drop:
            assert text == r["gt_fixed"], f"{r['id']}: rebuild differs"
        r["policy_reverted"] = [{**c, "policy_why": f"{REF}: sentence position does not decide case"} for c in drop]
        for c in drop:
            log.append(f"REVERT {r['id']}: «{c['before']}» → «{c['after']}» undone")
        for a, b, new in sorted(r_doctor_capital(text, r.get("lang", "")), reverse=True):
            cand = text[:a] + new + text[b:]
            assert spoken_projection(cand) == spoken_projection(text)
            word = text[a:].split()[0]
            keep.append({"before": word, "after": new + word[1:], "occ": 1, "cat": "CASE", "ref": "QC decision 1 Dec",
                         "why": "Doctor/Doctors always take a capital D (QC decision 1 Dec)",
                         "verifier": "deterministic rule (Tier A A18_DOCTOR_CAPITAL)", "source": "QC policy",
                         "char_start": a})
            log.append(f"DOCTOR {r['id']}: …{text[max(0, a - 20):a + 20]}…")
            text = cand
        r["gt_fixed"], r["changes"] = text, sorted(keep, key=lambda x: x["char_start"])
    FIX.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n")
    print("\n".join(log))
    print(f"{sum(len(r['policy_reverted']) for r in rows)} reverted, "
          f"{sum(c.get('source') == 'QC policy' for r in rows for c in r['changes'])} doctor fixes, "
          f"{sum(len(r['changes']) for r in rows)} changes total")


if __name__ == "__main__":
    main()
