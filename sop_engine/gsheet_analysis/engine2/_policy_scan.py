"""Scan GT_fixed for edits/words affected by the 30-Nov capitalisation policy."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
out = []
pairs = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "pairs.jsonl").read_text().splitlines()}
for line in (ROOT / "gtfix" / "gt_fixed.jsonl").read_text().splitlines():
    d = json.loads(line)
    for c in d["changes"]:
        if c["cat"] == "CASE":
            out.append(f"CASE {d['id']} «{c['before']}» → «{c['after']}» | {c.get('why', '')} | {c.get('ref', '')}")
out.append("")
out.append("=== Doctor/doctor occurrences (GT_fixed / original) ===")
rx = re.compile(r"(?i)\b(?:dr\.?|doctors?)(?=[^A-Za-z]|$)\S*(?:\s+\S+)?")
for line in (ROOT / "gtfix" / "gt_fixed.jsonl").read_text().splitlines():
    d = json.loads(line)
    for m in rx.finditer(d["gt_fixed"]):
        out.append(f"GT  {d['id']}: {d['gt_fixed'][max(0, m.start() - 25):m.end()]}")
for rid, p in pairs.items():
    for m in rx.finditer(p["original"]):
        out.append(f"ORI {rid}: {p['original'][max(0, m.start() - 25):m.end()]}")
(HERE / "out" / "_policy_scan.txt").write_text("\n".join(out) + "\n")
