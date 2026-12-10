"""Excel: sheet GT (wrong cells in light red) | SOP-corrected GT | what was wrong and why."""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "gt_sop_corrections.xlsx"

LABEL = {
    "JOIN": "Wrongly split (should be joined)",
    "SPLIT": "Wrongly joined (should be split)",
    "SPACING": "Spacing",
    "REVERT_TO_RT": "Reviewer edit that the SOP marks wrong (reverted)",
    "CASE": "Capitalisation",
    "COMMENT_FIX": "Reviewer comment not applied",
    "PUNCT_END": "Missing end punctuation",
    "PUNCT_Q": "Question mark",
    "PUNCT_LIST": "List punctuation",
    "RT_DOCUMENTED_WORD": "Word corrected in SOP retraining examples",
    "NOTATION": "Notation (numbers/units)",
    "FILLER_FORM": "Filler form",
    "QC policy": "QC policy",
}

pairs = [json.loads(l) for l in open(HERE.parent / "pairs.jsonl")]
fx = {json.loads(l)["id"]: json.loads(l) for l in open(HERE / "gt_fixed.jsonl")}

RED = PatternFill("solid", fgColor="FFC7CE")
GREEN = PatternFill("solid", fgColor="E2EFDA")
GREY = PatternFill("solid", fgColor="D9D9D9")
HEAD = PatternFill("solid", fgColor="305496")
WRAP = Alignment(wrap_text=True, vertical="top")

wb = Workbook()
ws = wb.active
ws.title = "GT_SOP_check"
cols = [("ID", 10), ("Language", 10), ("Clip ID", 22), ("Chunk ID", 10), ("2une transcript (original)", 60),
        ("Ground truth (sheet)", 60), ("Ground truth (SOP-corrected)", 60), ("What was wrong and why", 80),
        ("# fixes", 8)]
ws.append([c for c, _ in cols])
for i, (_, w) in enumerate(cols, 1):
    ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ws.cell(1, i).font = Font(bold=True, color="FFFFFF")
    ws.cell(1, i).fill = HEAD
    ws.cell(1, i).alignment = WRAP
ws.freeze_panes = "F2"

n_wrong = 0
for p in pairs:
    f = fx[p["id"]]
    ch = f["changes"]
    if f["exclude"]:
        desc = f"EXCLUDED from scoring: {f['exclude_why']}"
    else:
        desc = "\n".join(
            f"{k}. {LABEL.get(c['cat'], c['cat'])}: '{c['before']}' → '{c['after']}' — {c['why']}"
            for k, c in enumerate(ch, 1))
    ws.append([p["id"], p["lang"], p["clip_id"], p["chunk_id"], p["original"], p["ground_truth"],
               f["gt_fixed"], desc or "OK — follows SOP", len(ch)])
    r = ws.max_row
    for c in range(1, len(cols) + 1):
        ws.cell(r, c).alignment = WRAP
    if f["exclude"]:
        ws.cell(r, 6).fill = GREY
    elif ch:
        n_wrong += 1
        ws.cell(r, 6).fill = RED
        ws.cell(r, 7).fill = GREEN

ws.auto_filter.ref = ws.dimensions
wb.save(OUT)
print(f"{OUT} | rows {len(pairs)} | wrong GT (red) {n_wrong} | excluded (grey) {sum(fx[p['id']]['exclude'] for p in pairs)}")
