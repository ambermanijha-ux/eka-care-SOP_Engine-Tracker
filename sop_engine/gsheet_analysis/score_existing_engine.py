"""Score the existing SOP engine export (outputs/batch1_engine_output.xlsx) on the sheet rows:
per-row word errors before vs after, so we can see how often the engine makes a row worse."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook
from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "outputs" / "batch1_engine_output.xlsx"
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}


def main():
    wb = load_workbook(ENGINE, read_only=True, data_only=True)
    header, *rows = list(wb.active.values)
    i_src, i_eng, i_gt = (header.index(k) for k in ("2une_transcripts", "engine_transcript", "ground_truth"))
    engine = {}
    for r in rows:
        engine[(str(r[i_src] or "").strip(), str(r[i_gt] or "").strip())] = str(r[i_eng] or "").strip()
    pairs = [json.loads(l) for l in (HERE / "pairs.jsonl").read_text().splitlines()]
    tally = Counter()
    ref = before = after = 0
    worse = []
    for p in pairs:
        if p["id"] in EXCLUDE:
            continue
        eng = engine.get((p["original"], p["ground_truth"]))
        if eng is None:
            tally["no engine output"] += 1
            continue
        src, gt = p["original"].split(), p["ground_truth"].split()
        b, a = Levenshtein.distance(src, gt), Levenshtein.distance(eng.split(), gt)
        ref += len(gt)
        before += b
        after += a
        key = "unchanged" if eng == p["original"] else "better" if a < b else "worse" if a > b else "changed, same WER"
        tally[key] += 1
        if a > b:
            worse.append({"row": p["id"], "before": b, "after": a})
    print(dict(tally))
    print(f"WER before {before/ref:.4f}  after {after/ref:.4f}  ({before} → {after} errors, {ref} ref words)")
    print("rows made worse:", worse)


if __name__ == "__main__":
    main()
