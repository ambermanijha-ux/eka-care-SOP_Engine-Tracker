"""Run the engine (Tier A rules -> Tier B LLM with guards + 2-model agreement -> Tier C flags) on both the
original 2une transcript and the sheet ground truth.

  python run.py [--limit N] [--ids GU-002,TE-003]   ->  out/results.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
from engine.llm import LLM  # noqa: E402
from tier_a import run_tier_a  # noqa: E402
from tier_b import run_tier_b  # noqa: E402
from tier_c import FLAG_HELP, code_flags  # noqa: E402

SOURCES = ("original", "ground_truth")


def process(llm, row, src):
    text = row[src] or ""
    lang = row["lang"]
    a_text, a_edits, a_blocked = run_tier_a(text, lang)
    b_text, b_edits, b_sugg, b_rej, llm_flags, errors = run_tier_b(llm, a_text, lang, row["id"], src)
    flags = code_flags(b_text, lang) + llm_flags
    for e in a_blocked:
        flags.append({"type": "GUARD_BLOCKED", "text": e["context_before"], "why": f"{e['rule']}: "
                      f"{e['before']!r}→{e['after']!r} would change spoken words. " + FLAG_HELP["GUARD_BLOCKED"],
                      "source": "code"})
    return {"id": row["id"], "lang": lang, "src": src, "input": text, "tierA": a_text, "final": b_text,
            "a_edits": a_edits, "a_blocked": a_blocked, "b_edits": b_edits, "b_suggestions": b_sugg,
            "b_rejected": b_rej, "flags": flags, "errors": errors}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids")
    ap.add_argument("--out", default=str(HERE / "out/results.jsonl"))
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(HERE.parent / "pairs.jsonl")]
    if args.ids:
        keep = set(args.ids.split(","))
        rows = [r for r in rows if r["id"] in keep]
    if args.limit:
        rows = rows[:args.limit]
    llm = LLM()
    jobs = [(r, s) for r in rows for s in SOURCES]
    res = llm.map(lambda j: process(llm, *j), jobs)
    Path(args.out).parent.mkdir(exist_ok=True)
    with open(args.out, "w") as f:
        for r in res:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    errs = sum(bool(r["errors"]) for r in res)
    print(f"{len(res)} runs, {errs} with LLM errors, stats {llm.run_stats}")


if __name__ == "__main__":
    main()
