"""Build few-shot examples for the LLM stages from TRAIN hunks only.
-> rules/fewshot/{gemini,gpt}.jsonl  (positives: SOP edits owned by the stage)
-> rules/fewshot/negatives.jsonl     (AUDIO edits: things the engine must never do)
Each example: {rule_id, lang, before, after, row}. Context = 2 tokens either side; an
example is skipped if its context window touches another hunk (keeps it a single-rule edit)."""
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval.align import align  # noqa: E402
from engine.tokens import detok  # noqa: E402

K_POS, K_NEG, CTX = 3, 2, 2
# Hand-curated: train GT edits that contradict the Retraining doc or are not a single clear
# rule application are never shown to the model as positives (see rules/CONFLICTS.md).
CURATED_OUT = {
    (76, "SUFFIX_JOIN_ENGLISH"): "name + honorific stays separate (RT: Sufiyan ભાઈ)",
    (66, "SUFFIX_JOIN_NATIVE"): "emphatic જ is not a listed postposition",
    (63, "SUFFIX_JOIN_NATIVE"): "emphatic જ is not a listed postposition",
    (304, "QUESTION_MARK"): "removing '?' depends on intonation",
    (269, "COMMA_LIST"): "not a list; clause comma depends on intonation",
    (268, "COMMA_LIST"): "not a list; clause comma depends on intonation",
    (140, "COMMA_LIST"): "not a list; clause comma depends on intonation",
    (30, "COMMA_LIST"): "not a list; clause comma depends on intonation",
    (184, "CAPS_MEDICAL"): "GT capitalises only half of 'lubricating drops'",
    (379, "AFFIRMATION_NOT_FILLER"): "example also carries an intonation full stop",
    (210, "AFFIRMATION_NOT_FILLER"): "example also changes punctuation",
}
rng = random.Random(1729)
owner = {r["id"]: r["owner"] for r in yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))}
rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
hunks = defaultdict(list)
for h in map(json.loads, open(ROOT / "data/labeled/hunks.jsonl")):
    hunks[h["row"]].append(h)

HONORIFIC = re.compile(r"[A-Za-z](?:ભાઈ|બેન|ભાભી|કાકા|ગારુ|గారు|అన్న|అక్క)")
SINGLE_TOKEN = {"AFFIRMATION_NOT_FILLER", "FILLER_AH_EH", "FILLER_ALLOWED_SET", "CAPS_MEDICAL", "LOWER_NON_MEDICAL",
                "ENGLISH_WORD_LATIN_SCRIPT", "NUM_UNDER3_WORDS"}
NO_POSITIVES = {"COMMA_LIST"}  # train GT commas are mostly clause/intonation commas; rule text + RT example only


def example_ok(h, before, after):
    if h["label"] == "AUDIO":
        return True
    if h["rule_id"] in NO_POSITIVES or HONORIFIC.search(after) or " ," in after or "  " in after:
        return False
    r = h["rule_id"]
    if r.startswith("SUFFIX_JOIN") or r == "TELUGU_U_SUFFIX":   # only a space removed, nothing else
        if after.replace(" ", "") != before.replace(" ", "") or after.count(" ") != before.count(" ") - 1:
            return False
    if r == "SPLIT_EXCEPTIONS" and before.replace(" ", "") != after.replace(" ", ""):
        return False
    if r in ("CAPS_MEDICAL", "LOWER_NON_MEDICAL") and before.casefold() != after.casefold():
        return False
    if r == "LOWER_NON_MEDICAL" and re.search(r"(?i)disease|syndrome|disorder", before):
        return False  # CONFLICTS B3: RT capitalises every main word of a diagnosis
    if h["rule_id"] in SINGLE_TOKEN and not (len(h["src"]) == len(h["tgt"]) == 1):
        return False
    return True


pos = defaultdict(list)   # (stage, rule) -> examples
neg = defaultdict(list)
for rid, r in rows.items():
    if r["split"] != "train":
        continue
    st, tt, gold = align(r["input"], r["ground_truth"] if r["ground_truth"].strip() else r["input"])
    lab = hunks.get(rid, [])
    spans = [(h["i1"], h["i2"]) for h in lab]
    for h in lab:
        i1, i2, j1, j2 = h["i1"], h["i2"], h["j1"], h["j2"]
        a, b = max(0, i1 - CTX), min(len(st), i2 + CTX)
        if any((s, e) != (i1, i2) and s < b and a < max(e, s + 1) for s, e in spans):
            continue
        before = detok(st[a:b]).strip()
        ja, jb = j1 - (i1 - a), j2 + (b - i2)
        # context must be unchanged on both sides (no neighbouring edit leaks into the example)
        if ja < 0 or jb > len(tt) or [t.text for t in st[a:i1]] != [t.text for t in tt[ja:j1]] \
                or [t.text for t in st[i2:b]] != [t.text for t in tt[j2:jb]]:
            continue
        if h["label"] == "MIXED":
            if h.get("sop_text") is None:
                continue
            after = " ".join(x for x in (detok(tt[ja:j1]).strip(), h["sop_text"].strip(), detok(tt[j2:jb]).strip()) if x)
        else:
            after = detok(tt[ja:jb]).strip()
        if before == after or not before or (rid, h["rule_id"]) in CURATED_OUT:
            continue
        if not example_ok(h, before, after):
            continue
        if any(before == e["before"] and after == e["after"] for v in (pos, neg) for L in v.values() for e in L):
            continue  # duplicate reviews of the same clip
        if h["rule_id"] == "DOUBLE_REP_TEST_FULL" and "Omega" in before:
            h["rule_id"] = "DOUBLE_REP_DRUG_LETTERS"  # spot-check #23: Omega 3 is a drug, not a test
        ex = {"rule_id": h["rule_id"], "lang": r["lang"], "before": before, "after": after, "row": rid}
        o = owner.get(h["rule_id"], "audio")
        if h["label"] == "AUDIO":
            neg[h["rule_id"]].append(ex)
        elif o in ("gemini", "gpt"):
            pos[(o, h["rule_id"])].append(ex)
        elif h["rule_id"] == "FILLER_AH_EH" and r["lang"] == "te":
            pos[("gemini", "FILLER_AH_EH")].append(ex)  # Telugu ah is decided by gemini (see LOG)


def pick(exs, k):
    by_lang = defaultdict(list)
    for e in exs:
        by_lang[e["lang"]].append(e)
    for v in by_lang.values():
        rng.shuffle(v)
    out = []
    while len(out) < k and any(by_lang.values()):
        for L in sorted(by_lang):
            if by_lang[L] and len(out) < k:
                out.append(by_lang[L].pop())
    return out


(ROOT / "rules/fewshot").mkdir(parents=True, exist_ok=True)
for stage in ("gemini", "gpt"):
    with open(ROOT / f"rules/fewshot/{stage}.jsonl", "w") as f:
        for (s, rule), exs in sorted(pos.items()):
            if s == stage:
                for e in pick(exs, K_POS):
                    f.write(json.dumps(e, ensure_ascii=False) + "\n")
with open(ROOT / "rules/fewshot/negatives.jsonl", "w") as f:
    for rule, exs in sorted(neg.items()):
        for e in pick(exs, K_NEG + 1):
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
for p in sorted((ROOT / "rules/fewshot").glob("*.jsonl")):
    print(p.name, sum(1 for _ in open(p)))
