"""Offline evaluation of engine/medterms.py (no LLM): precision of its casing edits vs sop_target_clean,
recall over gold CAPS_MEDICAL/LOWER_NON_MEDICAL hunks, edits on identity rows. Splits: train (default), dev."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from engine.medterms import find_casing_issues
from engine.normalizer import normalize
split = sys.argv[1] if len(sys.argv) > 1 else "train"
assert split in ("train", "dev")
rows = [r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl")) if r["split"] == split]
gold = [h for h in map(json.loads, open(ROOT / "data/labeled/hunks.jsonl")) if h["split"] == split and h["rule_id"] in ("CAPS_MEDICAL", "LOWER_NON_MEDICAL")]
for variant in ({"include_qc": True, "lowercase": True}, {"include_qc": False, "lowercase": True}, {"include_qc": False, "lowercase": False}):
    ok, n, idn = Counter(), Counter(), Counter(); hit = Counter(); wrong = []
    for r in rows:
        text = normalize(r["input"], r["lang"])[0]; t = r["sop_target_clean"]
        for e in find_casing_issues(text, **variant):
            k = (e["rule_id"], r["lang"]); n[k] += 1; idn[k] += r["identity_set"]
            # correct if the dictionary casing appears in the target at about the same place
            import re
            win = t[max(0, e["char_start"] - 25): e["char_start"] + len(e["after"]) + 25]
            good = e["after"] in win and not re.search(r"(?<![A-Za-z])" + re.escape(e["before"]) + r"(?![A-Za-z])", win)
            ok[k] += good
            if not good: wrong.append((r["row"], e["before"], e["after"]))
    for h in gold:
        r = next(x for x in rows if x["row"] == h["row"])
        es = find_casing_issues(normalize(r["input"], r["lang"])[0], **variant)
        hit[h["rule_id"]] += any(e["after"].casefold() in h["tgt_text"].casefold() or h["tgt_text"].strip(" .,").casefold() in e["after"].casefold() for e in es)
    print(variant)
    for k in sorted(n): print(f"   {k}: edits {n[k]}, correct {ok[k]} (P={ok[k]/n[k]:.2f}), on identity rows {idn[k]}")
    print(f"   gold recall: CAPS {hit['CAPS_MEDICAL']}/{sum(h['rule_id']=='CAPS_MEDICAL' for h in gold)}, LOWER {hit['LOWER_NON_MEDICAL']}/{sum(h['rule_id']=='LOWER_NON_MEDICAL' for h in gold)}")
    if split == "train": print("   wrong (train):", wrong[:40])
