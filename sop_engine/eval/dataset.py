"""Load the Batch-1 sheet -> data/rows.jsonl, apply exclusions, build splits.

Policy (documented in experiments/LOG.md):
  * language = row block (1-211 gu, 212-413 te); script is re-derived and asserted to agree
    wherever the row contains Gujarati/Telugu script. Pure-English / Hindi rows fall back to block.
  * exclude: bad_audio, not rated, empty input, minor/major with empty GT, GT that is clearly
    another clip's text (char similarity < 40).
  * `correct` rows: target = input (identity set), unless the GT is aligned and differs (reviewer
    edited anyway) -> target = GT, not in identity set.
  * duplicate inputs (same text reviewed twice) are one group, kept in one split. If one copy is
    `correct` and its twin has a GT, the `correct` copy takes the twin's GT as target and is
    removed from the identity set (flag dup_conflict).
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
from rapidfuzz import fuzz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.llm import load_config  # noqa: E402
from engine.tokens import script_counts  # noqa: E402


def _s(x):
    return "" if (x is None or (isinstance(x, float) and pd.isna(x))) else str(x)


def build_rows(xlsx: str | Path) -> list[dict]:
    df = pd.read_excel(xlsx)
    rows = []
    for i, r in df.iterrows():
        rid = i + 1
        inp, gt = _s(r["2une_transcripts"]), _s(r["ground_truth"])
        sc = script_counts(inp)
        block = "gu" if rid <= 211 else "te"
        script = max(["gu", "te", "hi"], key=lambda k: sc[k]) if max(sc["gu"], sc["te"], sc["hi"]) > 0 else "en"
        if script in ("gu", "te"):
            assert script == block, f"row {rid}: script {script} != block {block}"
        rows.append(dict(row=rid, lang=block, script=script, verdict=_s(r["verdict"]),
                         reviewer_comment=_s(r["reviewer_comment"]), input=inp, ground_truth=gt))

    groups = defaultdict(list)
    for x in rows:
        groups[x["input"]].append(x)
    for gi, (k, members) in enumerate(groups.items()):
        for x in members:
            x["group"] = gi
            x["dup_rows"] = [m["row"] for m in members if m is not x]

    for x in rows:
        v, inp, gt = x["verdict"], x["input"], x["ground_truth"]
        x["excluded"] = ""
        x["flags"] = []
        x["identity_set"] = False
        if v in ("bad_audio", "not rated"):
            x["excluded"] = v
        elif not inp.strip():
            x["excluded"] = "empty_input"
        elif v in ("minor", "major") and not gt.strip():
            x["excluded"] = "no_ground_truth"
        elif gt.strip() and fuzz.ratio(inp, gt) < 40:
            if v == "correct":
                x["flags"].append("gt_misaligned_ignored")
                gt = ""
            else:
                x["excluded"] = "gt_misaligned"
        if x["excluded"]:
            x["target_raw"] = None
            continue
        if v == "correct":
            if gt.strip() and gt != inp:
                x["target_raw"] = gt
                x["flags"].append("correct_with_edits")
            else:
                x["target_raw"] = inp
                x["identity_set"] = True
        else:
            x["target_raw"] = gt

    # duplicate conflicts
    for x in rows:
        if x["excluded"] or x["verdict"] != "correct":
            continue
        twins = [t for t in rows if t["group"] == x["group"] and t is not x and not t["excluded"]
                 and t["verdict"] in ("minor", "major") and t["target_raw"]]
        if twins:
            x["target_raw"] = twins[0]["target_raw"]
            x["identity_set"] = False
            x["flags"].append(f"dup_conflict:twin={twins[0]['row']}")
    return rows


def make_splits(rows: list[dict], seed: int, fracs: dict) -> dict:
    """Group-aware stratified split (language x verdict) over scorable rows."""
    rng = random.Random(seed)
    scorable = [x for x in rows if not x["excluded"]]
    gmembers = defaultdict(list)
    for x in scorable:
        gmembers[x["group"]].append(x)
    strata = defaultdict(list)
    for g, mem in gmembers.items():
        # stratum from the "worst" verdict in the group
        order = {"major": 0, "minor": 1, "correct": 2}
        v = min((m["verdict"] for m in mem), key=lambda z: order.get(z, 9))
        strata[(mem[0]["lang"], v)].append(g)
    assign = {}
    for key in sorted(strata):
        gs = sorted(strata[key])
        rng.shuffle(gs)
        n = len(gs)
        n_tr = round(n * fracs["train"])
        n_dv = round(n * fracs["dev"])
        for k, g in enumerate(gs):
            assign[g] = "train" if k < n_tr else "dev" if k < n_tr + n_dv else "test"
    return {s: sorted(x["row"] for x in scorable if assign[x["group"]] == s) for s in ("train", "dev", "test")}


def main():
    cfg = load_config()
    rows = build_rows(ROOT / cfg["paths"]["dataset"])
    splits = make_splits(rows, cfg["seed"], cfg["splits"])
    # splits are frozen once written: reuse them; newly-scorable rows go to train
    if all((ROOT / f"data/splits/{k}.txt").exists() for k in ("train", "dev", "test")):
        old = {k: [int(x) for x in (ROOT / f"data/splits/{k}.txt").read_text().split()] for k in ("train", "dev", "test")}
        assigned = {r for v in old.values() for r in v}
        scorable = {x["row"] for x in rows if not x["excluded"]}
        old = {k: [r for r in v if r in scorable] for k, v in old.items()}
        old["train"] = sorted(old["train"] + [r for r in scorable if r not in assigned])
        splits = old
    sp_of = {r: s for s, rs in splits.items() for r in rs}
    for x in rows:
        x["split"] = sp_of.get(x["row"], "excluded")
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data/rows.jsonl", "w") as f:
        for x in rows:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    for s, rs in splits.items():
        (ROOT / f"data/splits/{s}.txt").write_text("\n".join(map(str, rs)) + "\n")
    ex = [x for x in rows if x["excluded"]]
    (ROOT / "data/excluded.jsonl").write_text("".join(
        json.dumps({k: x[k] for k in ("row", "lang", "verdict", "excluded", "reviewer_comment")}, ensure_ascii=False) + "\n"
        for x in ex))
    # summary
    print("excluded:", {r: sum(1 for x in ex if x["excluded"] == r) for r in sorted({x["excluded"] for x in ex})})
    print("script vs block:", dict(pd.Series([f"{x['script']}/{x['lang']}" for x in rows]).value_counts()))
    for s in ("train", "dev", "test"):
        sub = [x for x in rows if x["split"] == s]
        print(s, len(sub), dict(pd.Series([f"{x['lang']}-{x['verdict']}" for x in sub]).value_counts().sort_index()),
              "identity_set:", sum(x["identity_set"] for x in sub))
    print("flags:", dict(pd.Series([f.split(':')[0] for x in rows for f in x["flags"]]).value_counts()))


if __name__ == "__main__":
    main()
