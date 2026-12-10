"""Extract (2une transcript, ground truth) pairs from the shared Google Sheet export.

Output: gsheet_analysis/pairs.jsonl, one row per sheet row with both columns filled.
The same chunk can appear twice (two reviewers); those rows share a dup_group.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
SHEET = HERE.parent / "data" / "gsheet" / "sheet.xlsx"
TRIAL = HERE.parent.parent / "trial_data" / "Batch1_QC_reviews_GU_TE_clean.xlsx"


def table(ws):
    rows = [r for r in ws.values if any(c not in (None, "") for c in r)]
    header = [str(x).strip().lower() if x else "" for x in rows[0]]
    return header, rows[1:]


def text(v):
    return str(v).strip() if v is not None else ""


def main():
    wb = load_workbook(SHEET, data_only=True)
    trial_h, trial_rows = table(load_workbook(TRIAL, data_only=True).active)
    trial_by_src = defaultdict(list)
    for r in trial_rows:
        trial_by_src[text(r[trial_h.index("2une_transcripts")])].append(text(r[trial_h.index("ground_truth")]))

    out, conflicts = [], []
    for lang in ("Gujarati", "Telugu"):
        h, body = table(wb[lang])
        ti = h.index("2une_transcript")
        gi = next(i for i, x in enumerate(h) if x.startswith("ground"))
        ci = h.index("comments") if "comments" in h else None
        by_chunk = defaultdict(list)
        for idx, r in enumerate(body, start=2):
            src, gt = text(r[ti]), text(r[gi])
            if src and gt:
                by_chunk[r[2]].append((idx, r, src, gt))
        for chunk, items in by_chunk.items():
            gts = {g for _, _, _, g in items}
            srcs = {s for _, _, s, _ in items}
            if len(gts) > 1 or len(srcs) > 1:
                conflicts.append({"lang": lang, "chunk_id": chunk, "rows": [i for i, *_ in items]})
            for idx, r, src, gt in items:
                trial_gts = trial_by_src.get(src, [])
                out.append({
                    "id": f"{lang[:2].upper()}-{idx:03d}",
                    "lang": lang,
                    "sheet_row": idx,
                    "clip_id": r[1],
                    "chunk_id": chunk,
                    "dup_group": chunk if len(items) > 1 else None,
                    "reviewer": r[h.index("reviewer")],
                    "verdict": r[h.index("verdict")],
                    "reviewer_comment": text(r[h.index("reviewer_comment")]),
                    "sheet_comment": text(r[ci]) if ci is not None else "",
                    "original": src,
                    "ground_truth": gt,
                    "in_trial_data": bool(trial_gts),
                    "trial_gt_same": bool(trial_gts) and gt in trial_gts,
                })
    (HERE / "pairs.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out))
    print(f"pairs: {len(out)}  (gu {sum(x['lang']=='Gujarati' for x in out)}, te {sum(x['lang']=='Telugu' for x in out)})")
    print(f"duplicate chunks with differing text: {[c for c in conflicts if c]}")
    print(f"in trial data: {sum(x['in_trial_data'] for x in out)}; same GT as trial: {sum(x['trial_gt_same'] for x in out)}")
    print(f"identical src==gt: {sum(x['original']==x['ground_truth'] for x in out)}")


if __name__ == "__main__":
    main()
