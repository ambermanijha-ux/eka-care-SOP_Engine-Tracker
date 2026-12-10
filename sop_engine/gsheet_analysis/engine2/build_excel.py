"""Build the review workbook: fixed GT + why, engine edits (Tier A/B), human-review flags (Tier C), WER.

  python build_excel.py  ->  ../gt_fixed_engine_review.xlsx
"""
from __future__ import annotations

import glob
import json
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
GA = HERE.parent
OUT = HERE / "out"
XLSX = GA / "gt_fixed_engine_review.xlsx"
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def main():
    pairs = {r["id"]: r for r in jl(GA / "pairs.jsonl")}
    fixed = {r["id"]: r for r in jl(GA / "gtfix/gt_fixed.jsonl")}
    res = defaultdict(dict)
    for r in jl(OUT / "results.jsonl"):
        res[r["id"]][r["src"]] = r
    summary = json.load(open(OUT / "wer_summary.json"))
    rule_perf = json.load(open(OUT / "rule_perf.json"))
    roww = json.load(open(OUT / "row_wer.json"))
    attrib = json.load(open(OUT / "edit_attribution.json"))
    att_key = {(e["id"], e["src"], e["rule"], e["context_before"]): e["delta_vs_gt_fixed"] for e in attrib}

    # GT-fix review trail: first-pass verifier + adversarial verdicts
    cands = {(c["id"], c["k"]): c for c in jl(GA / "gtfix/candidates.jsonl")}
    ver, adv = {}, {}
    for p in sorted(glob.glob(str(GA / "gtfix/verdicts_*.jsonl"))):
        for v in jl(p):
            (adv if p.endswith("zadv.jsonl") else ver)[(v["id"], v["k"])] = v
    adjud = {}
    if (GA / "gtfix/adjudicated.jsonl").exists():
        for a in jl(GA / "gtfix/adjudicated.jsonl"):
            adjud[(a["id"], a["gt_before"])] = a

    wb = Workbook()
    H = Font(bold=True, color="FFFFFF")
    HF = PatternFill("solid", fgColor="305496")
    WRAP = Alignment(wrap_text=True, vertical="top")

    def sheet(title, headers, rows, widths=None):
        ws = wb.create_sheet(title)
        ws.append(headers)
        for c in ws[1]:
            c.font, c.fill, c.alignment = H, HF, Alignment(wrap_text=True, vertical="center")
        for r in rows:
            ws.append([("" if v is None else v) for v in r])
        for i, h in enumerate(headers, 1):
            w = (widths or {}).get(h, 14)
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = WRAP
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        return ws

    # ---------------------------------------------------------------- README
    ws = wb.active
    ws.title = "README"
    n_changes = sum(len(f["changes"]) for f in fixed.values())
    n_rows_changed = sum(bool(f["changes"]) for f in fixed.values())
    readme = [
        ["Pulse Batch-1 sheet (Gujarati + Telugu, 244 rows): fixed ground truth + reliable SOP engine"],
        [""],
        ["GT fixing"],
        ["1. Five proposer agents read every row against the SOP + Retraining guide (RT) + QC decisions and proposed edits in closed categories (spacing, joins, case, end punctuation, notation, comment fixes, RT-documented words...)."],
        ["2. Code guard: every edit must match the text exactly; form-only categories must keep the spoken words identical (spoken projection)."],
        ["3. Five fresh verifier agents accepted/rejected each edit; then an adversarial agent re-checked the 34 riskiest (word-changing, comment-based, question marks) and vetoed 8."],
        ["4. Engine–GT disagreements (engine changed something GT_fixed did not) were adjudicated by a separate agent against the RT; only RT-backed ones were added (source = engine-adjudication)." if adjud else "4. (no adjudication round)"],
        [f"Result: {n_changes} changes in {n_rows_changed} rows; 4 rows excluded (sheet GT corrupt: copied from another clip / truncated): {', '.join(sorted(EXCLUDE))}."],
        ["Capitalisation policy (QC, 30 Nov), applied to GT_fixed and the engine: fillers always lowercase; sentence position never decides case (no capital just because a word starts a sentence; GT-fix edits that did only that were reverted — see GT_rejected); doctor/doctors lowercase unless a name follows (Doctor Bhavesh, Dr. Aadi); every main word of diagnoses, findings, drugs, drug classes/therapies, tests, procedures, specialist titles, vitals and brands is capitalised; body parts, left/right, symptoms, exam methods, everyday words and anatomy describing a procedure stay lowercase."],
        ["Never edited in the GT: filler punctuation, clause commas/sentence breaks, misheard words, Telugu ah, -ఉ, <is> — these need the audio and are listed as flags."],
        [""],
        ["Engine (engine2/)"],
        ["Tier A (tier_a.py): 26 deterministic RT/SOP/QC rules (incl. fillers lowercase, doctor lowercase). Each edit is blocked if it would change any spoken word. No position-based or list-based capitalisation: medical terms go to Tier B."],
        ["Tier B (tier_b.py): gemini + gpt each propose edits in 6 categories (CASE, QUESTION_MARK, LIST_COMMA, BRACKET_FORMAT, JOIN_SUFFIX, SENTENCE_BREAK). For CASE each model must classify the term (diagnosis, test, procedure, drug, ... / body_part, symptom, everyday_word, ...); code allows capitalising only medical term types and lowercasing only the keep-lowercase types. An edit must pass a category shape check + the spoken-words guard, and is APPLIED only if BOTH models propose the identical token change. Single-model edits are SUGGESTIONS only."],
        ["Tier C (tier_c.py + LLM flags): never applied; human-review flags for audio-dependent issues (ah vs ఆ, filler punctuation, sentence boundaries, misheard words, native-script English, number format...)."],
        ["The engine was run on BOTH the original 2une transcript and the sheet GT."],
        [""],
        ["WER: raw = whitespace tokens, case- and punctuation-sensitive (formatting errors count); lenient = lowercase, punctuation removed. 240 rows (4 excluded)."],
        [""],
        ["Sheets"],
        ["WER_summary — before/after WER per language, raw and lenient; row-level better/worse counts."],
        ["Rows — one line per sheet row with all fields, original, GT, GT_fixed, what changed and why, engine outputs, counts, per-row word errors."],
        ["GT_changes — every accepted GT change: before/after, category, rule reference, reason, verifier + adversarial comments."],
        ["GT_rejected — proposed GT edits that were rejected/vetoed, with the reason."],
        ["GT_flags — issues found while fixing the GT that need the audio (not edited)."],
        ["Engine_edits — every edit the engine applied (Tier A and agreed Tier B), on original and on GT, with its effect on word errors vs GT_fixed."],
        ["Engine_suggestions — Tier B edits only one model proposed, and LLM edits blocked by the guards (with reason). Not applied."],
        ["Human_review_flags — Tier C flags on the engine output (code + both LLMs)."],
        ["Rule_performance — per rule: edits, better/worse/neutral vs GT_fixed, net word-error change."],
    ]
    for r in readme:
        ws.append(r)
    ws.column_dimensions["A"].width = 160
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in (1, 3, 12, 20):
        ws.cell(r, 1).font = Font(bold=True, size=12 if r > 1 else 14)

    # ---------------------------------------------------------------- WER_summary
    ws = wb.create_sheet("WER_summary")
    hdr = ["Group", "Comparison (hyp vs ref)", "Gujarati raw", "Telugu raw", "All raw", "Gujarati lenient",
           "Telugu lenient", "All lenient", "All errors / ref words (raw)"]
    ws.append(hdr)
    idx = {(s["comparison"], s["lang"], s["metric"]): s for s in summary}
    seen = []
    for s in summary:
        if (s["group"], s["comparison"]) not in seen:
            seen.append((s["group"], s["comparison"]))
    last_group = None
    for g, c in seen:
        if g != last_group:
            ws.append([g])
            ws.cell(ws.max_row, 1).font = Font(bold=True)
            last_group = g
        vals = [idx[(c, l, m)]["wer"] for m in ("raw", "lenient") for l in ("Gujarati", "Telugu", "All")]
        a = idx[(c, "All", "raw")]
        ws.append(["", c] + vals + [f"{a['errors']} / {a['ref_words']}"])
        for col in range(3, 9):
            ws.cell(ws.max_row, col).number_format = "0.00%"
    ws.append([])
    ws.append(["Row-level change", "", "Better", "Worse", "Same", "Rows that got worse"])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    for m in roww["moves"]:
        ws.append([m["change"], "", m["better"], m["worse"], m["same"], ", ".join(m["worse_ids"])])
    for i, w in enumerate([44, 44, 13, 13, 13, 15, 15, 15, 26], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font, c.fill = H, HF

    # ---------------------------------------------------------------- Rows
    def chg_text(cs):
        return "\n".join(f"• [{c.get('cat')}] {c['before']!r} → {c['after']!r} — {c.get('why', '')}" for c in cs)

    def edits_text(es):
        return "\n".join(f"• {e['rule']}: {e['before']!r} → {e['after']!r}" for e in es)

    rows = []
    for i, p in pairs.items():
        f = fixed[i]
        o, g = res[i]["original"], res[i]["ground_truth"]
        rw = roww["rows"].get(i, {})
        n_ref = len((f["gt_fixed"] or "").split())
        rows.append([
            i, p["lang"], p.get("sheet_row"), p.get("clip_id"), p.get("chunk_id"), p.get("dup_group"),
            p.get("reviewer"), p.get("verdict"), p.get("reviewer_comment"), p.get("sheet_comment"),
            p.get("in_trial_data"), p.get("trial_gt_same"),
            "YES" if i in EXCLUDE else "", f.get("exclude_why") if i in EXCLUDE else "",
            p["original"], p["ground_truth"], f["gt_fixed"], len(f["changes"]), chg_text(f["changes"]),
            "\n".join(f"• {x.get('type')}: {x.get('text')!r} — {x.get('why', '')}" for x in f["flags"]),
            o["tierA"], o["final"], len(o["a_edits"]), len(o["b_edits"]), edits_text(o["a_edits"] + o["b_edits"]),
            len(o["b_suggestions"]), len(o["flags"]),
            g["tierA"], g["final"], len(g["a_edits"]), len(g["b_edits"]), edits_text(g["a_edits"] + g["b_edits"]),
            len(g["b_suggestions"]), len(g["flags"]),
            n_ref, rw.get("orig|gt"), rw.get("orig|gt_fixed"), rw.get("orig_A|gt_fixed"), rw.get("orig_AB|gt_fixed"),
            rw.get("orig_AB|gt_AB"), rw.get("gt|gt_fixed"), rw.get("gt_AB|gt_fixed"),
        ])
    hdr = ["id", "lang", "sheet_row", "clip_id", "chunk_id", "dup_group", "reviewer", "verdict", "reviewer_comment",
           "sheet_comment", "in_trial_data", "trial_gt_same", "excluded", "exclude_why",
           "original (2une)", "ground_truth (sheet)", "GT_fixed", "# GT changes", "GT changes: what and why",
           "GT flags (need audio)",
           "engine(original) Tier A", "engine(original) A+B", "# A edits (orig)", "# B edits (orig)",
           "engine edits on original", "# B suggestions (orig)", "# Tier C flags (orig)",
           "engine(GT) Tier A", "engine(GT) A+B", "# A edits (GT)", "# B edits (GT)", "engine edits on GT",
           "# B suggestions (GT)", "# Tier C flags (GT)",
           "GT_fixed words", "err: original vs GT", "err: original vs GT_fixed", "err: A(orig) vs GT_fixed",
           "err: A+B(orig) vs GT_fixed", "err: A+B(orig) vs A+B(GT)", "err: GT vs GT_fixed", "err: A+B(GT) vs GT_fixed"]
    wide = {h: 55 for h in ["original (2une)", "ground_truth (sheet)", "GT_fixed", "GT changes: what and why",
                            "engine(original) A+B", "engine(GT) A+B", "engine edits on original", "engine edits on GT",
                            "engine(original) Tier A", "engine(GT) Tier A", "GT flags (need audio)"]}
    wide.update({"reviewer_comment": 35, "sheet_comment": 30, "exclude_why": 30})
    ws = sheet("Rows", hdr, rows, wide)
    for r in range(2, ws.max_row + 1):
        ws.row_dimensions[r].height = 120

    # ---------------------------------------------------------------- GT_changes
    rows = []
    for i, f in fixed.items():
        for c in f["changes"]:
            k = next((k for (cid, k), cd in cands.items() if cid == i and cd["before"] == c["before"]
                      and cd["after"] == c["after"]), None)
            v1 = ver.get((i, k), {}).get("comment", "") if k is not None else ""
            v2 = adv.get((i, k), {}).get("comment", "") if k is not None else ""
            rows.append([i, pairs[i]["lang"], c.get("cat"), c["before"], c["after"], c.get("ref", ""),
                         c.get("why", ""), c.get("source", "proposer"), v1, v2 or "(not in risky subset)",
                         "yes" if cands.get((i, k), {}).get("spoken_change") else "no"])
    sheet("GT_changes", ["id", "lang", "category", "before", "after", "SOP/RT reference", "why",
                         "source", "verifier comment", "adversarial check", "changes spoken words?"], rows,
          {"before": 35, "after": 35, "SOP/RT reference": 40, "why": 50, "verifier comment": 45,
           "adversarial check": 45})

    # ---------------------------------------------------------------- GT_rejected
    rows = []
    for (i, k), c in sorted(cands.items()):
        final = adv.get((i, k)) or ver.get((i, k)) or {}
        if final.get("verdict") in ("reject", "veto"):
            by = "adversarial" if (i, k) in adv and adv[(i, k)].get("verdict") == "reject" else "verifier"
            rows.append([i, pairs[i]["lang"], c["cat"], c["before"], c["after"], c.get("why", ""), by,
                         final.get("comment", ""), ver.get((i, k), {}).get("comment", "")])
    for (i, gb), a in adjud.items():
        if a.get("verdict") != "accept":
            rows.append([i, pairs[i]["lang"], "ENGINE_DISAGREEMENT", a.get("gt_before"), a.get("gt_after"),
                         a.get("engine_rule", ""), "adjudicator", a.get("comment", ""), ""])
    for i, f in fixed.items():
        for c in f.get("policy_reverted", []):
            rows.append([i, pairs[i]["lang"], c.get("cat"), c["before"], c["after"], c.get("why", ""),
                         "QC policy 30 Nov (reverted after acceptance)", c.get("policy_why", ""), c.get("verifier", "")])
    sheet("GT_rejected", ["id", "lang", "category", "before", "after", "proposer why", "rejected by",
                          "reason", "first verifier comment"], rows,
          {"before": 35, "after": 35, "proposer why": 45, "reason": 55, "first verifier comment": 45})

    # ---------------------------------------------------------------- GT_flags
    rows = [[i, pairs[i]["lang"], x.get("type"), x.get("text"), x.get("why", "")]
            for i, f in fixed.items() for x in f["flags"]]
    sheet("GT_flags", ["id", "lang", "flag type", "text", "why (needs the audio)"], rows,
          {"text": 45, "why (needs the audio)": 70})

    # ---------------------------------------------------------------- Engine_edits
    rows = []
    for i in pairs:
        for src in ("original", "ground_truth"):
            r = res[i][src]
            for e in r["a_edits"] + r["b_edits"]:
                d = att_key.get((i, src, e["rule"], e.get("context_before")))
                rows.append([i, pairs[i]["lang"], src, e["tier"], e["rule"], e.get("model", "code"), e["before"],
                             e["after"], e.get("term_type", ""), e.get("context_before"), e.get("context_after"),
                             e.get("ref") or e.get("why", ""), "" if i in EXCLUDE else d,
                             "" if d is None else ("better" if d < 0 else "worse" if d > 0 else "neutral")])
    sheet("Engine_edits", ["id", "lang", "applied to", "tier", "rule", "model", "before", "after", "LLM term type",
                           "context before", "context after", "SOP/RT reference / reason",
                           "Δ word errors vs GT_fixed", "effect"], rows,
          {"context before": 45, "context after": 45, "SOP/RT reference / reason": 45})

    # ---------------------------------------------------------------- Engine_suggestions
    rows = []
    for i in pairs:
        for src in ("original", "ground_truth"):
            r = res[i][src]
            for e in r["b_suggestions"]:
                rows.append([i, pairs[i]["lang"], src, "SUGGESTION (one model only)", e["rule"], e["model"],
                             e["before"], e["after"], e.get("term_type", ""), e.get("why", ""), ""])
            for e in r["b_rejected"]:
                rows.append([i, pairs[i]["lang"], src, "BLOCKED by guard", e["rule"], e["model"], e["before"],
                             e["after"], e.get("term_type", ""), e.get("why", ""), e.get("blocked_reason", "")])
            for e in r["a_blocked"]:
                rows.append([i, pairs[i]["lang"], src, "BLOCKED by guard", e["rule"], "code", e["before"],
                             e["after"], "", e.get("ref", ""), e.get("blocked_reason", "")])
    sheet("Engine_suggestions", ["id", "lang", "on", "status", "rule/category", "model", "before", "after",
                                 "LLM term type", "model reason", "guard reason"], rows,
          {"before": 35, "after": 35, "model reason": 50, "guard reason": 35})

    # ---------------------------------------------------------------- Human_review_flags
    rows = []
    for i in pairs:
        for src in ("original", "ground_truth"):
            for x in res[i][src]["flags"]:
                rows.append([i, pairs[i]["lang"], src, x["type"], x.get("source"), x.get("text"), x.get("why", "")])
    sheet("Human_review_flags", ["id", "lang", "on", "flag type", "raised by", "text", "why / what to check"],
          rows, {"text": 50, "why / what to check": 70})

    # ---------------------------------------------------------------- Rule_performance
    rows = [[p["src"], p["rule"], p["edits"], p["better"], p["worse"], p["neutral"], p["word_errors_delta"]]
            for p in rule_perf]
    sheet("Rule_performance", ["applied to", "rule", "edits", "better vs GT_fixed", "worse vs GT_fixed",
                               "neutral", "net Δ word errors"], rows, {"rule": 30})

    wb.save(XLSX)
    print("wrote", XLSX)


if __name__ == "__main__":
    main()
