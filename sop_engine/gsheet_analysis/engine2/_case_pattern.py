"""Pattern analysis of Tier B CASE decisions: where in the sentence, which stated reason, and agreement with GT_fixed."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent))
from tier_b import PROMPT_VERSION, messages  # noqa: E402
from engine.llm import LLM  # noqa: E402

EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}
fixed = {json.loads(l)["id"]: json.loads(l)["gt_fixed"] for l in open(HERE.parent / "gtfix/gt_fixed.jsonl")}
res = [json.loads(l) for l in open(HERE / "out/results.jsonl")]
FILL = {"uh", "umm", "hmm", "umhm", "uhuh", "huh", "tch", "ah", "eh", "okay", "ఆ", "હા", "so", "and", "but"}
LATIN = re.compile(r"[A-Za-z]")
P = ".,?!;:"


def position(toks, i):
    j = i - 1
    while j >= 0 and not toks[j].endswith((".", "?", "!")):
        j -= 1
    before = toks[j + 1:i]
    if not before:
        return "1_SENTENCE_START"
    if all(t.strip(P).lower() in FILL for t in before):
        return "2_AFTER_FILLER_AT_START"
    if not any(LATIN.search(t) and t.strip(P).lower() not in FILL for t in before):
        return "3_FIRST_ENGLISH_WORD_IN_NATIVE_SENTENCE"
    return "4_MID_SENTENCE"


def reason(why):
    w = (why or "").lower()
    if re.search(r"first|sentence start|start of|begin", w):
        return "SENTENCE_START"
    if re.search(r"title|specialist|professional|doctor", w):
        return "TITLE"
    if re.search(r"diagnos|finding|test|procedure|drug|therap|vital|brand|medical term|main word|multi", w):
        return "MEDICAL_TERM_GROUP"
    if re.search(r"month", w):
        return "MONTH"
    return "OTHER"


def gt_verdict(rid, before, after):
    ref = set(t.strip(P) for t in fixed[rid].split())
    a, b = after.strip(P), before.strip(P)
    if a in ref and b not in ref:
        return "GT_AGREES"
    if b in ref and a not in ref:
        return "GT_DISAGREES"
    return "UNCLEAR"


pos_tab = defaultdict(Counter)
why_tab = defaultdict(Counter)
examples = defaultdict(list)
for r in res:
    if r["id"] in EXCLUDE:
        continue
    toks = r["tierA"].split()
    for kind in ("b_edits", "b_suggestions"):
        for e in r[kind]:
            if e["rule"] != "B_CASE" or e["before"].lower() != e["after"].lower():
                continue
            if not any(x.islower() and y.isupper() for x, y in zip(e["before"], e["after"])):
                continue  # only capitalisations
            p = position(toks, e["token_index"])
            v = gt_verdict(r["id"], e["before"], e["after"])
            rs = reason(e["why"])
            tag = "applied" if kind == "b_edits" else "suggested"
            pos_tab[p][v] += 1
            why_tab[rs][v] += 1
            if len(examples[(p, v)]) < 6:
                ctx = " ".join(toks[max(0, e["token_index"] - 5):e["token_index"]]) + " ⟦" + e["before"] + "⟧"
                examples[(p, v)].append(f"{r['id']} {tag} {e['model']}: {ctx} -> {e['after']}   [{e['why'][:90]}]")

out = ["CAPITALISATIONS proposed by Tier B (applied + suggested), by POSITION vs GT_fixed"]
for p in sorted(pos_tab):
    c = pos_tab[p]
    out.append(f"  {p:42s} GT agrees {c['GT_AGREES']:3d}  GT disagrees {c['GT_DISAGREES']:3d}  unclear {c['UNCLEAR']:3d}")
out.append("\nby STATED REASON")
for k in sorted(why_tab):
    c = why_tab[k]
    out.append(f"  {k:42s} GT agrees {c['GT_AGREES']:3d}  GT disagrees {c['GT_DISAGREES']:3d}  unclear {c['UNCLEAR']:3d}")
for k in sorted(examples):
    out.append(f"\n--- {k[0]} / {k[1]}")
    out += ["   " + x for x in examples[k]]

# raw model answers for the three rows the user asked about (from cache, no new calls)
llm = LLM()
out.append("\n\nRAW MODEL ANSWERS")
for rid, word in (("GU-026", "english"), ("GU-031", "time"), ("GU-150", "advise")):
    for r in res:
        if r["id"] != rid:
            continue
        for m in ("gemini", "gpt"):
            js = llm.chat_json(m, messages(r["tierA"], r["lang"]), PROMPT_VERSION, tag=f"{rid}:{r['src']}",
                               max_tokens=6000).get("json") or {}
            for e in js.get("edits") or []:
                if word in (e.get("before") or "").lower():
                    out.append(f"{rid}/{r['src']} {m}: {e.get('before')!r} -> {e.get('after')!r}  WHY: {e.get('why')}")
(HERE / "out/_case_pattern.txt").write_text("\n".join(out))
