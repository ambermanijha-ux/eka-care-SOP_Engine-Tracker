"""Add the engine's LLM (Tier B) results and Tier C review flags to the shared GT_SOP_check sheet.

Input : the Google Sheet export (xlsx) passed as argv[1]
Output: gsheet_analysis/gt_sop_corrections_with_llm.xlsx
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
E2 = HERE.parent / "engine2"
OUT = HERE.parent / "gt_sop_corrections_with_llm.xlsx"
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}

fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE / "gt_fixed.jsonl")}
res = defaultdict(dict)
for l in open(E2 / "out/results.jsonl"):
    r = json.loads(l)
    res[r["id"]][r["src"]] = r

HEAD = PatternFill("solid", fgColor="7030A0")
LLM_FILL = PatternFill("solid", fgColor="EDE7F6")
WORSE = PatternFill("solid", fgColor="FCE4D6")
WRAP = Alignment(wrap_text=True, vertical="top")


def werr(h, r):
    return Levenshtein.distance(h.split(), r.split())


def effect(rid, e):
    """Word-error change vs SOP-corrected GT caused by this one edit."""
    if rid in EXCLUDE or "text_after" not in e:
        return ""
    d = werr(e["text_after"], fixed[rid]) - werr(e["text_before"], fixed[rid])
    return "✓ matches corrected GT" if d < 0 else "✗ not in corrected GT" if d > 0 else "no effect"


def first_why(e):
    return (e.get("why") or "").split(" | ")[0].strip()


def kind(e):
    t = e["rule"].replace("B_", "").replace("_", " ").lower()
    return f"{t}, {e['term_type'].split(' | ')[0]}" if e.get("term_type") else t


def fmt_edits(rid, es):
    out, worse = [], False
    for k, e in enumerate(es, 1):
        eff = effect(rid, e)
        worse |= eff.startswith("✗")
        out.append(f"{k}. [{kind(e)}] '{e['before']}' → '{e['after']}' — {first_why(e)}" + (f" ({eff})" if eff else ""))
    return "\n".join(out), worse


def fmt_sugg(es):
    return "\n".join(f"{k}. [{kind(e)}, {e['model']} only] '{e['before']}' → '{e['after']}' — {first_why(e)}"
                     for k, e in enumerate(es, 1))


def fmt_flags(fs):
    return "\n".join(f"{k}. {f['type']}: '{f.get('text', '')}' — {f.get('why', '')}" for k, f in enumerate(fs, 1))


wb = load_workbook(sys.argv[1])
ws = wb["GT_SOP_check"]
hdr = [c.value for c in ws[1]]
assert hdr[:9] == ["ID", "Language", "Clip ID", "Chunk ID", "2une transcript (original)", "Ground truth (sheet)",
                   "Ground truth (SOP-corrected)", "What was wrong and why", "# fixes"], hdr
ws.delete_cols(10, ws.max_column)  # idempotent re-run

new_cols = [
    ("2une after engine (rules + LLM)", 60),
    ("LLM edits applied on 2une (both models agreed)", 70),
    ("LLM suggestions on 2une (one model only, NOT applied)", 60),
    ("Sheet GT after engine (rules + LLM)", 60),
    ("LLM edits applied on sheet GT (both models agreed)", 70),
    ("LLM suggestions on sheet GT (one model only, NOT applied)", 60),
    ("Human-review flags (Tier C) on sheet GT", 70),
    ("Human-review flags (Tier C) on 2une", 70),
    ("Row WER 2une vs GT, before → after engine on both (raw)", 18),
]
for j, (name, w) in enumerate(new_cols, 10):
    c = ws.cell(1, j, name)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = HEAD
    c.alignment = WRAP
    ws.column_dimensions[c.column_letter].width = w

for row in range(2, ws.max_row + 1):
    rid = ws.cell(row, 1).value
    if not rid:
        continue
    o, g = res[rid]["original"], res[rid]["ground_truth"]
    o_ed, o_worse = fmt_edits(rid, o["b_edits"])
    g_ed, g_worse = fmt_edits(rid, g["b_edits"])
    n = len(g["input"].split())
    wer = (f"{100 * werr(o['input'], g['input']) / n:.1f}% → {100 * werr(o['final'], g['final']) / n:.1f}%"
           if rid not in EXCLUDE else "excluded")
    vals = [o["final"], o_ed or "—", fmt_sugg(o["b_suggestions"]) or "—",
            g["final"], g_ed or "—", fmt_sugg(g["b_suggestions"]) or "—",
            fmt_flags(g["flags"]) or "—", fmt_flags(o["flags"]) or "—", wer]
    for j, v in enumerate(vals, 10):
        c = ws.cell(row, j, v)
        c.alignment = WRAP
    for j, has, worse in ((11, o["b_edits"], o_worse), (14, g["b_edits"], g_worse)):
        if has:
            ws.cell(row, j).fill = WORSE if worse else LLM_FILL
ws.auto_filter.ref = ws.dimensions

# ---- every LLM output, one per line
if "LLM_all_outputs" in wb.sheetnames:
    del wb["LLM_all_outputs"]
la = wb.create_sheet("LLM_all_outputs")
cols = [("ID", 10), ("Applied to", 14), ("Status", 12), ("Change type", 18), ("LLM term type", 20), ("Model", 12),
        ("Before", 25), ("After", 25), ("LLM reason", 80), ("Blocked because", 45), ("Effect vs SOP-corrected GT", 22)]
la.append([c for c, _ in cols])
for j, (_, w) in enumerate(cols, 1):
    la.column_dimensions[la.cell(1, j).column_letter].width = w
    la.cell(1, j).font = Font(bold=True, color="FFFFFF")
    la.cell(1, j).fill = HEAD
stat = Counter()
for rid in res:
    for src, label in (("original", "2une"), ("ground_truth", "sheet GT")):
        r = res[rid][src]
        for status, es in (("applied", r["b_edits"]), ("suggested", r["b_suggestions"]), ("blocked", r["b_rejected"])):
            for e in es:
                stat[(label, status)] += 1
                la.append([rid, label, status, e["rule"].replace("B_", ""), (e.get("term_type") or "").split(" | ")[0],
                           e.get("model", ""), e["before"], e["after"], first_why(e), e.get("blocked_reason", ""),
                           effect(rid, e) if status == "applied" else ""])
for row in la.iter_rows(min_row=2):
    for c in row:
        c.alignment = WRAP
la.freeze_panes = "A2"
la.auto_filter.ref = la.dimensions

# ---- WER summary (240 usable rows)
sys.path.insert(0, str(E2))
from evaluate import errs, toks  # noqa: E402

if "LLM_WER_summary" in wb.sheetnames:
    del wb["LLM_WER_summary"]
sm = wb.create_sheet("LLM_WER_summary", 1)
sm.append(["Comparison (hypothesis vs reference)", "Language", "Raw WER %", "Lenient WER %"])
for j, w in enumerate((55, 12, 12, 14), 1):
    sm.column_dimensions[sm.cell(1, j).column_letter].width = w
    sm.cell(1, j).font = Font(bold=True, color="FFFFFF")
    sm.cell(1, j).fill = HEAD
ids = [i for i in res if i not in EXCLUDE]
V = {i: {"2une": res[i]["original"]["input"], "2une rules": res[i]["original"]["tierA"],
         "2une rules+LLM": res[i]["original"]["final"], "sheet GT": res[i]["ground_truth"]["input"],
         "sheet GT rules": res[i]["ground_truth"]["tierA"], "sheet GT rules+LLM": res[i]["ground_truth"]["final"],
         "SOP-corrected GT": fixed[i]} for i in ids}
for h, r in (("2une", "sheet GT"), ("2une rules", "sheet GT rules"), ("2une rules+LLM", "sheet GT rules+LLM"),
             ("2une", "SOP-corrected GT"), ("2une rules", "SOP-corrected GT"), ("2une rules+LLM", "SOP-corrected GT")):
    for lang in ("All", "Gujarati", "Telugu"):
        s = [i for i in ids if lang == "All" or res[i]["original"]["lang"] == lang]
        cells = []
        for len_ in (False, True):
            e = sum(errs(V[i][h], V[i][r], len_) for i in s)
            n = sum(len(toks(V[i][r], len_)) for i in s)
            cells.append(round(100 * e / n, 2))
        sm.append([f"{h} vs {r}", lang] + cells)
sm.append([])
sm.append([f"LLM outputs: {dict(stat)}. Applied = Gemini and GPT both proposed it and it passed the SOP guards."])

wb.save(OUT)
print(OUT, dict(stat))
