"""Safety test (QC sign-off): across the whole Batch-1 set, the CODE rules must change zero spoken words.
After removing punctuation, spacing, case, filler normalisation and digits-vs-English-number-words (same value), the spoken sequence must be identical
before and after. Code-only (no model calls); prints counts only, never row text.
Usage: python scripts/check_spoken_safety.py   (exit 1 on any change)"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.llm import load_config  # noqa: E402
from engine.pipeline import process  # noqa: E402
from engine.normalizer import normalize  # noqa: E402
from engine.tokens import FILLERS, NONSOP_FILLERS, spoken  # noqa: E402
from engine.qc_rules import en_words  # noqa: E402

ALLF = FILLERS | NONSOP_FILLERS


def key(s: str) -> str:
    s = spoken(s or "")
    # NUM_UNDER3_WORDS writes a bare 1-2 digit number as English words of the SAME value: compare in words
    s = re.sub(r"(?<![\d.,/:])\d{1,2}(?![\d.,/:])", lambda m: " " + en_words(int(m.group(0))) + " ", s)
    s = re.sub(r"[.,?!;:।॥]", " ", s)
    toks = ["§" if t.casefold() in ALLF else t.casefold() for t in s.split()]   # filler normalisation
    toks = [re.sub(r"(.)\1+", r"\1", t) for t in toks]                         # exam-sound elongation (aaaa -> aa)
    return "".join(toks)                                                       # spacing (joins / splits)


def main():
    cfg = load_config()
    rows = [json.loads(l) for l in open(ROOT / "data/rows.jsonl")]
    bad = []
    for r in rows:
        o = process(r["input"] or "", r["lang"], None, cfg, {"llm_stages": False})
        # a broken bracket (`{x]`) cannot be parsed into spoken/desired sides; compare on the bracket-repaired
        # input (BRACKET_BROKEN only changes bracket characters, never words)
        before = normalize(r["input"] or "", r["lang"], {"only_rules": {"BRACKET_BROKEN"}})[0]
        if key(before) != key(o["text"]):
            bad.append(r["row"])
    print(f"spoken-word safety: {len(rows)} rows, {len(bad)} with a spoken-word change" + (f" -> rows {bad}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
