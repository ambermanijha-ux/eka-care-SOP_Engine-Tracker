import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = []
for l in open(HERE / "out/results.jsonl"):
    r = json.loads(l)
    if r["id"] in ("GU-158", "GU-040") :
        out.append(f"== {r['id']}/{r['src']}\nINPUT: {r['input']}")
        for k in ("b_edits", "b_suggestions"):
            for e in r[k]:
                if "octor" in e["before"]:
                    out.append(f"  {k} {e['model']} {e['rule']} {e['before']!r}->{e['after']!r} WHY: {e.get('why')}")
(HERE / "out/_doctor.txt").write_text("\n".join(out))
