"""Write one review file per chunk for the GT-fix agents: every row with its original, GT, reviewer
comment and the findings of the two earlier review passes (hunks where the GT is wrong or debatable,
and SOP violations the reviewer left in the GT)."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHUNKS = {"GU_A": ("GU", 0, 50), "GU_B": ("GU", 50, None), "TE_A": ("TE", 0, 50), "TE_B": ("TE", 50, 100),
          "TE_C": ("TE", 100, None)}


def main():
    pairs = [json.loads(l) for l in (ROOT / "pairs.jsonl").read_text().splitlines()]
    hunks = defaultdict(list)
    for l in (ROOT / "hunks_labelled.jsonl").read_text().splitlines():
        h = json.loads(l)
        hunks[h["row"]].append(h)
    unfixed = defaultdict(list)
    for f in sorted((ROOT / "review").glob("pass2_*.jsonl")):
        for l in f.read_text().splitlines():
            if not l.strip():
                continue
            d = json.loads(l)
            if "unfixed_check" in d:
                unfixed[d["row"]] += [c["claim"] for c in d["unfixed_check"] if c.get("valid")]
            elif d.get("h") == "missed":
                unfixed[d["row"]].append(d["comment"])
    for name, (lang, a, b) in CHUNKS.items():
        rows = [p for p in pairs if p["id"].startswith(lang)][a:b]
        out = []
        for p in rows:
            out.append(f"### {p['id']} | reviewer={p['reviewer']} | verdict={p['verdict']} | dup_group={p['dup_group']}")
            out.append(f"REVIEWER_COMMENT: {' '.join(str(p['reviewer_comment'] or '').split())}")
            out.append(f"ORIGINAL: {p['original']}")
            out.append(f"GT: {p['ground_truth']}")
            notes = []
            for h in hunks[p["id"]]:
                if h.get("gt_ok") in ("no", "debatable"):
                    notes.append(f"  - hunk «{h['src']}» → «{h['gt']}» | {h.get('pattern','')} | gt_ok={h['gt_ok']}"
                                 f" | {h.get('note','')} {h.get('p2_comment','')}".rstrip())
            for c in unfixed[p["id"]]:
                notes.append(f"  - left in GT: {c}")
            if notes:
                out.append("EARLIER NOTES (verify them, do not trust blindly):")
                out += notes
            out.append("")
        (HERE / f"in_{name}.txt").write_text("\n".join(out))
        print(name, len(rows), "rows", rows[0]["id"], "..", rows[-1]["id"])


if __name__ == "__main__":
    main()
