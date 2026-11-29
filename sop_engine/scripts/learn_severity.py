"""Learn which SOP categories reviewers call major vs minor — TRAIN ONLY.
Evidence = SOP-labelled hunks + SOP-class reviewer comment entries on train error rows.
Writes rules/severity.yaml."""
import collections
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.categories import RULE_CATEGORY  # noqa: E402

rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl")) if r["split"] == "train"}
hunks = [h for h in map(json.loads, open(ROOT / "data/labeled/hunks.jsonl")) if h["split"] == "train"]
comments = [c for c in map(json.loads, open(ROOT / "data/labeled/comments.jsonl")) if c["split"] == "train"]

COMMENT_TO_CAT = {"Double Representation": "Double Representation", "Spell error": "Spell error", "Caps": "Caps",
                  "filler error": "filler error", "filler case": "filler error", "Punctuation": "Punctuation",
                  "combined word": "combined word", "Spacing": "Spacing", "Question mark": "Question mark"}

per_cat = collections.defaultdict(collections.Counter)
for rid, r in rows.items():
    if r["verdict"] not in ("minor", "major"):
        continue
    cats = {RULE_CATEGORY.get(h["rule_id"], h["rule_id"]) for h in hunks if h["row"] == rid and h["label"] in ("SOP", "MIXED")}
    cats |= {COMMENT_TO_CAT.get(c["category"], c["category"]) for c in comments if c["row"] == rid and c["class"] == "SOP"}
    for c in cats:
        per_cat[c][r["verdict"]] += 1

MIN_SUPPORT, MAJOR_P = 3, 0.5
out = {"_meta": {"learned_on": "train", "min_support": MIN_SUPPORT, "major_if_p_major_ge": MAJOR_P,
                 "default": "minor", "no_sop_issue": "correct",
                 "note": "A row with only AUDIO issues is `correct` for SOP purposes."},
       "categories": {}}
for c, v in sorted(per_cat.items(), key=lambda x: -sum(x[1].values())):
    n = v["major"] + v["minor"]
    p = v["major"] / n if n else 0
    sev = "major" if (n >= MIN_SUPPORT and p >= MAJOR_P) else "minor"
    out["categories"][c] = {"severity": sev, "major": v["major"], "minor": v["minor"], "p_major": round(p, 2)}
    print(f"{c:28s} major={v['major']:3d} minor={v['minor']:3d} p={p:.2f} -> {sev}")
yaml.safe_dump(out, open(ROOT / "rules/severity.yaml", "w"), sort_keys=False, allow_unicode=True)
