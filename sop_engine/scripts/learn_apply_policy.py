"""Learn which LLM-owned rules may change the text (apply) vs only be reported (advisory), from a
TRAIN run's per-rule precision against sop_target_clean. -> rules/apply_policy.yaml

Policy: per (rule, lang) with n >= MIN_N proposals that survived the guards: apply iff precision >=
MIN_PREC. With less evidence, fall back to the rule family: bracket/number/date/spelling formats
(mechanical, verifiable in code) apply; everything else is advisory.
Advisory edits pass all guards but are not applied; they are emitted as suggestions."""
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.shapes import FORMAT_SPOKEN_KEPT, SPELLING  # noqa: E402

MIN_N, MIN_PREC = 2, 0.5
DEFAULT_APPLY = FORMAT_SPOKEN_KEPT | SPELLING | {"NUM_UNDER3_WORDS", "DATE_SPOKEN_CASE", "CAPS_MONTH", "DR_TO_DOCTOR",
                                                  "SUFFIX_JOIN_BRACKET", "FILLER_ALLOWED_SET", "SPLIT_EXCEPTIONS"}


def main(run_id: str, only: set | None = None):
    rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
    ok, n = Counter(), Counter()
    for o in map(json.loads, open(ROOT / f"experiments/runs/{run_id}/outputs.jsonl")):
        r = rows[o["row"]]
        assert r["split"] == "train", "policy must be learned on train only"
        t = r["sop_target_clean"]
        for e in o["edits"] + o.get("suggestion_edits", []):
            if e.get("stage") == "code":
                continue
            k = (e["rule_id"], r["lang"])
            n[k] += 1
            b, a = e["before"].strip(), e["after"].strip()
            ok[k] += a in t and (b not in t or t.count(b) < r["input"].count(b))
    rules = [x for x in yaml.safe_load(open(ROOT / "rules/rulebook.yaml")) if x["owner"] in ("gpt", "gemini")]
    ids = [x["id"] for x in rules] + ["FILLER_AH_EH"]
    pol = {}
    for rid in ids:
        for lang in ("gu", "te"):
            k = (rid, lang)
            if n[k] >= MIN_N:
                p = ok[k] / n[k]
                pol.setdefault(lang, {})[rid] = {"apply": p >= MIN_PREC, "n": n[k], "precision": round(p, 2),
                                                 "basis": "train precision"}
            else:
                pol.setdefault(lang, {})[rid] = {"apply": rid in DEFAULT_APPLY, "n": n[k],
                                                 "precision": round(ok[k] / n[k], 2) if n[k] else None,
                                                 "basis": "family default (little train evidence)"}
    if only:  # update only these rules, keep the rest of the existing policy
        old = yaml.safe_load(open(ROOT / "rules/apply_policy.yaml"))["policy"]
        for lang in ("gu", "te"):
            for rid in list(old[lang]):
                if rid not in only:
                    pol[lang][rid] = old[lang][rid]
                else:
                    pol[lang][rid]["basis"] += f" ({run_id})"
    for lang in ("hi", "en"):  # rows without gu/te script follow the gujarati/telugu block they sit in
        pol[lang] = pol["gu"]
    out = {"learned_from": run_id, "min_n": MIN_N, "min_precision": MIN_PREC, "policy": pol}
    yaml.safe_dump(out, open(ROOT / "rules/apply_policy.yaml", "w"), allow_unicode=True, sort_keys=True)
    for lang in ("gu", "te"):
        print(lang, "apply:", sorted(r for r, v in pol[lang].items() if v["apply"]))
        print(lang, "advisory (with evidence):", sorted(f"{r}({v['precision']})" for r, v in pol[lang].items()
                                                         if not v["apply"] and v["n"] >= MIN_N))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v1_train", set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
