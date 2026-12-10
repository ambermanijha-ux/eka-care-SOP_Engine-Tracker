#!/usr/bin/env python
"""Batch mode of the Pulse LLM Check ruleset (Pulse_LLM_Check.md, section 1b).

  python scripts/batch_check.py in.csv out.csv [--lang gu|te] [--full] [--text-col "User transcript"]

- Only rows with Status = Approved are checked. Other statuses go to "Flagged" (not counted as errors),
  except Reject / Deferred rows that still have text: [Major · File status].
- Adds QC Review, Issue count, Highest severity, Issue types right after the transcript column, and writes
  <out>.summary.md (by severity, category and annotator).
- --full also runs the guarded LLM tier (needs the LLM keys in the environment or SOP_TRACKER_ENV_FILE).
"""
from __future__ import annotations

import argparse
import collections
import csv
import os
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME), str(HOME / "sop_engine")]

from service.pulse_check import code_check, full_check  # noqa: E402


def _col(header, *names):
    low = {h.strip().lower(): h for h in header}
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    return None


def _lang(text, default):
    if any("ఀ" <= c <= "౿" for c in text):
        return "te"
    if any("઀" <= c <= "૿" for c in text):
        return "gu"
    return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--lang", default="gu")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--text-col", default=None)
    a = ap.parse_args()

    llm = None
    if a.full:
        from dotenv import load_dotenv
        env = os.environ.get("SOP_TRACKER_ENV_FILE")
        if env:
            load_dotenv(env)
        from engine.llm import LLM, load_config
        from service.settings import ENGINE_ENV_VARS
        llm = LLM(load_config())
        llm.env = {k: os.environ[k] for k in ENGINE_ENV_VARS if os.environ.get(k)}   # keys from the environment only

    with open(a.inp, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        header = list(rd.fieldnames or [])
        rows = list(rd)
    tcol = a.text_col or _col(header, "User transcript", "User Transcript", "transcript", "text")
    scol = _col(header, "Status")
    acol = _col(header, "Annotator", "Annotator email", "User", "Annotator Email")
    if not tcol:
        sys.exit(f"no transcript column in {header}")
    added = ["QC Review", "Issue count", "Highest severity", "Issue types"]
    k = header.index(tcol) + 1
    out_header = header[:k] + added + [h for h in header[k:] if h not in added]

    by_sev, by_cat, by_ann = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    for row in rows:
        text = (row.get(tcol) or "").strip()
        status = (row.get(scol) or "Approved").strip() if scol else "Approved"
        ann = (row.get(acol) or "?").strip() if acol else "?"
        st = status.lower()
        if st in ("reject", "rejected", "deferred"):
            if text:
                review, n, hi, types = ("Fix (1):\n1. [Major · File status] – Reject/Deferred file has text – the box "
                                        "must be empty"), 1, "Major", "File status"
                by_cat["File status"] += 1
            else:
                review, n, hi, types = "✅ No issues found.", 0, "OK", ""
        elif st != "approved":
            review, n, hi, types = f"Flagged: status “{status}” – not reviewed", 0, "Flagged", ""
        elif not text:
            review, n, hi, types = "✅ No issues found.", 0, "OK", ""
        else:
            lang = _lang(text, a.lang)
            r = full_check(text, lang, llm) if llm else code_check(text, lang)
            iss = r["issues"]
            review, n = r["review_text"], len(iss)
            sevs = {x["severity"] for x in iss}
            hi = "Major" if "major" in sevs else "Minor" if "minor" in sevs else "Check" if sevs else "OK"
            types = ", ".join(sorted({x["category"] for x in iss}))
            for x in iss:
                by_cat[x["category"]] += 1
        row.update({"QC Review": review, "Issue count": n, "Highest severity": hi, "Issue types": types})
        by_sev[hi] += 1
        by_ann[ann][hi] += 1

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_header, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    sevs = ["Major", "Minor", "Check", "OK", "Flagged"]
    md = [f"# QC summary – {Path(a.inp).name}", "", f"Rows: {len(rows)}", "", "## By highest severity", "",
          "| Severity | Rows |", "|---|---|"] + [f"| {s} | {by_sev[s]} |" for s in sevs] + \
         ["", "## Issues by category", "", "| Category | Issues |", "|---|---|"] + \
         [f"| {c} | {n} |" for c, n in by_cat.most_common()] + \
         ["", "## By annotator", "", "| Annotator | " + " | ".join(sevs) + " |", "|---" * (len(sevs) + 1) + "|"] + \
         [f"| {ann} | " + " | ".join(str(c[s]) for s in sevs) + " |" for ann, c in sorted(by_ann.items())]
    Path(a.out + ".summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"wrote {a.out} and {a.out}.summary.md ({len(rows)} rows)")


if __name__ == "__main__":
    main()
