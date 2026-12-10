"""Merge pass-1 and pass-2 sub-agent reviews with the auto hunks and report how much of the
WER gap is fixable from text alone vs needs audio.

Final label policy (conservative): when the two passes disagree, the stricter label wins
(audio > text_lm > text_rule; no > debatable > yes).
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from rapidfuzz.distance import Levenshtein

from diff_classify import apply, hunks

HERE = Path(__file__).resolve().parent
DEC_RANK = {"text_rule": 0, "text_lm": 1, "audio": 2, "n/a": 3}
OK_RANK = {"yes": 0, "debatable": 1, "no": 2}


def load(pattern):
    out = []
    for f in sorted((HERE / "review").glob(pattern)):
        out += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    return out


def main():
    pairs = {p["id"]: p for p in map(json.loads, (HERE / "pairs.jsonl").read_text().splitlines())}
    p1 = {(x["row"], x["h"]): x for x in load("pass1_*.jsonl") if "h" in x and isinstance(x["h"], int)}
    p2 = {(x["row"], x["h"]): x for x in load("pass2_*.jsonl") if "h" in x and isinstance(x["h"], int)}
    unfixed1 = [x for x in load("pass1_*.jsonl") if "unfixed_in_gt" in x]
    unfixed2 = [c for x in load("pass2_*.jsonl") if "unfixed_check" in x for c in x["unfixed_check"]]
    hs = [json.loads(l) for l in (HERE / "hunks.jsonl").read_text().splitlines()]

    final = {}
    missing = []
    agree_dec = agree_ok = 0
    for h in hs:
        k = (h["row"], h["n"])
        a, b = p1.get(k), p2.get(k)
        if not a or not b:
            missing.append(k)
            continue
        d1, d2 = a.get("decidable", "audio"), b.get("p2_decidable", a.get("decidable"))
        o1, o2 = a.get("gt_ok", "debatable"), b.get("p2_gt_ok", a.get("gt_ok"))
        agree_dec += d1 == d2
        agree_ok += o1 == o2
        dec = max((d1, d2), key=lambda x: DEC_RANK.get(x, 2))
        ok = max((o1, o2), key=lambda x: OK_RANK.get(x, 1))
        final[k] = {**h, "pattern": a.get("pattern"), "sop_ref": a.get("sop_ref"), "decidable": dec,
                    "gt_ok": ok, "p1": [d1, o1], "p2": [d2, o2], "note": a.get("note"), "p2_comment": b.get("comment", "")}

    (HERE / "hunks_labelled.jsonl").write_text("".join(json.dumps(v, ensure_ascii=False) + "\n" for v in final.values()))
    n = len(final)
    print(f"hunks {len(hs)} labelled by both passes {n} missing {len(missing)} {missing[:5]}")
    print(f"pass1/pass2 agreement: decidable {agree_dec}/{n} = {agree_dec/n:.1%}, gt_ok {agree_ok}/{n} = {agree_ok/n:.1%}")
    print(f"unfixed-in-GT claims: pass1 {sum(len(x['unfixed_in_gt']) for x in unfixed1)}, "
          f"pass2 confirmed {sum(c.get('valid') is True for c in unfixed2)}/{len(unfixed2)}")

    by_row = defaultdict(list)
    for v in final.values():
        by_row[v["row"]].append(v)

    def oracle(lang, pred):
        ref = base = fixed = 0
        for pid, p in pairs.items():
            if lang != "ALL" and p["lang"] != lang:
                continue
            src, gt = p["original"].split(), p["ground_truth"].split()
            hh = hunks(src, gt)
            lab = {v["n"]: v for v in by_row.get(pid, [])}
            keep = [pred(lab.get(i)) for i in range(len(hh))]
            ref += len(gt)
            base += Levenshtein.distance(src, gt)
            fixed += Levenshtein.distance(apply(src, gt, hh, keep), gt)
        return ref, base, fixed

    buckets = {
        "text_rule & gt_ok=yes": lambda v: v and v["decidable"] == "text_rule" and v["gt_ok"] == "yes",
        "text_rule (any gt_ok)": lambda v: v and v["decidable"] == "text_rule",
        "text_lm & gt_ok=yes": lambda v: v and v["decidable"] == "text_lm" and v["gt_ok"] == "yes",
        "text_rule+text_lm, gt_ok=yes": lambda v: v and v["decidable"] in ("text_rule", "text_lm") and v["gt_ok"] == "yes",
        "audio": lambda v: v and v["decidable"] == "audio",
        "gt_ok=no (GT contradicts SOP/RT)": lambda v: v and v["gt_ok"] == "no",
        "n/a (corrupt GT row)": lambda v: v and v["decidable"] == "n/a",
    }
    report = {}
    for lang in ("Gujarati", "Telugu", "ALL"):
        ref, base, _ = oracle(lang, lambda v: False)
        print(f"\n== {lang}: WER {base/ref:.4f} ({base} errors / {ref} ref words)")
        report[lang] = {"wer": base / ref}
        for name, pred in buckets.items():
            _, _, fixed = oracle(lang, pred)
            cnt = sum(1 for v in final.values() if (lang == "ALL" or v["lang"] == lang) and pred(v))
            print(f"  {name:34s} hunks {cnt:4d}  WER if fixed {fixed/ref:.4f}  drop {(base-fixed)/ref*100:5.2f} pt  share {(base-fixed)/base:6.1%}")
            report[lang][name] = {"hunks": cnt, "wer_if_fixed": fixed / ref, "share": (base - fixed) / base}

    pat = Counter()
    for v in final.values():
        pat[(v["lang"][:2], v["decidable"], v["gt_ok"])] += 1
    print("\nlang/decidable/gt_ok counts:")
    for k, c in sorted(pat.items()):
        print("  ", k, c)
    (HERE / "merged_report.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
