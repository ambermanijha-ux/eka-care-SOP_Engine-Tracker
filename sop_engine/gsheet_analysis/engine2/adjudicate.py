"""Engine vs GT_fixed disagreements -> input for an independent adjudicator; then apply its accepted verdicts.

  python adjudicate.py collect   -> ../gtfix/adjudication_input.txt
  python adjudicate.py apply     -> ../gtfix/gt_fixed.jsonl (v1 kept as gt_fixed_v1.jsonl)
A disagreement = an engine edit (Tier A or agreed Tier B) that moves the text AWAY from GT_fixed. Accepted verdicts
must be form-only (spoken projection unchanged) and are recorded as category ENGINE_ADJUDICATED.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GA = HERE.parent
sys.path.insert(0, str(GA))
from spoken import spoken_projection  # noqa: E402

FIX = GA / "gtfix/gt_fixed.jsonl"
V1 = GA / "gtfix/gt_fixed_v1.jsonl"


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def collect():
    fixed = {r["id"]: r for r in jl(V1 if V1.exists() else FIX)}
    pairs = {r["id"]: r for r in jl(GA / "pairs.jsonl")}
    att = json.load(open(HERE / "out/edit_attribution.json"))
    seen, blocks = set(), []
    for e in att:
        if e["delta_vs_gt_fixed"] <= 0:
            continue
        key = (e["id"], e["rule"], e["after"], e["context_after"][-25:])
        if key in seen:
            continue
        seen.add(key)
        blocks.append(
            f"### {e['id']} ({pairs[e['id']]['lang']}) — engine rule {e['rule']} [{e['tier']}] applied to {e['src']}\n"
            f"ENGINE BEFORE: {e['context_before']}\nENGINE AFTER : {e['context_after']}\n"
            f"RULE REF/REASON: {e['why']}\n"
            f"GT_FIXED (full): {fixed[e['id']]['gt_fixed']}\n")
    (GA / "gtfix/adjudication_input.txt").write_text(
        f"{len(blocks)} disagreements (⟦ ⟧ marks the changed span)\n\n" + "\n".join(blocks))
    print(len(blocks), "disagreements")


def apply():
    if not V1.exists():
        shutil.copy(FIX, V1)
    rows = jl(V1)
    adj = jl(GA / "gtfix/adjudicated.jsonl")
    by_id = {}
    for a in adj:
        if a.get("verdict") == "accept":
            by_id.setdefault(a["id"], []).append(a)
    n_ok, problems = 0, []
    for r in rows:
        for a in by_id.get(r["id"], []):
            t = r["gt_fixed"]
            b, af = a["gt_before"], a["gt_after"]
            if t.count(b) != 1:
                problems.append((r["id"], b, f"found {t.count(b)}x"))
                continue
            new = t.replace(b, af)
            if spoken_projection(new) != spoken_projection(t):
                problems.append((r["id"], b, "spoken change"))
                continue
            r["gt_fixed"] = new
            r["changes"].append({"before": b, "after": af, "occ": 1, "cat": "ENGINE_ADJUDICATED",
                                 "ref": a.get("ref", ""), "why": a.get("comment", ""),
                                 "verifier": "adjudicator agent", "source": "engine-adjudication",
                                 "char_start": t.index(b)})
            n_ok += 1
    with open(FIX, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"applied {n_ok}; problems {problems}")


if __name__ == "__main__":
    {"collect": collect, "apply": apply}[sys.argv[1]]()
