"""v2 capitalisation audit: CASE atoms (applied / suggested / blocked) by LLM term type, judged against GT_fixed."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}
fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}


def gt_has(rid, after):
    w = re.sub(r"[.,?!]+$", "", after)
    return re.search(rf"(?<![A-Za-z]){re.escape(w)}(?![A-Za-z])", fixed[rid]) is not None


def run(path):
    res = [json.loads(l) for l in open(path)]
    out = [f"== {path.name}"]
    tab = defaultdict(Counter)
    bad = []
    for r in res:
        if r["id"] in EXCLUDE:
            continue
        for kind, es in (("applied", r["b_edits"]), ("suggested", r["b_suggestions"])):
            for e in es:
                if e["rule"] != "B_CASE":
                    continue
                t = (e.get("term_type") or "?").split(" | ")[0]
                ok = gt_has(r["id"], e["after"])
                tab[(kind, t)]["agree" if ok else "disagree"] += 1
                if kind == "applied" and not ok:
                    bad.append(f"  {r['id']}/{r['src']} [{t}] {e['before']} -> {e['after']}")
    for k in sorted(tab):
        out.append(f"{k[0]:10s} {k[1]:22s} agree {tab[k]['agree']:4d}  disagree {tab[k]['disagree']:4d}")
    tot = Counter()
    for (kind, _), c in tab.items():
        if kind == "applied":
            tot.update(c)
    out.append(f"APPLIED CASE total: agree {tot['agree']}, disagree {tot['disagree']}")
    rej = Counter(e["blocked_reason"].split("'")[0].strip() for r in res for e in r["b_rejected"] if e["rule"] == "B_CASE")
    out.append("CASE blocked reasons: " + json.dumps(rej.most_common(), ensure_ascii=False))
    out.append("applied CASE atoms that disagree with GT_fixed:")
    out += bad
    return out


lines = []
for p in ("out/results_v1.jsonl", "out/results.jsonl"):
    lines += run(HERE / p) + [""]
(HERE / "out/_case_v2.txt").write_text("\n".join(lines))
