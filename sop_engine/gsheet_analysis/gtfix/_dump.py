import json
rows = [json.loads(l) for l in open("gt_fixed.jsonl")]
print(list(rows[0].keys()))
for r in rows:
    if r["changes"]:
        print(list(r["changes"][0].keys()))
        break
out = []
for r in rows:
    for c in r["changes"]:
        out.append(f"{c.get('cat')}\t{r['id']}\t{c['before']!r} -> {c['after']!r}")
open("_acc.txt", "w").write("\n".join(sorted(out)))
