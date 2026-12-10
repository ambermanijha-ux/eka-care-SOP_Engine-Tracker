"""LLM stages (Gemini: language/script, GPT: formats/heuristics) and the Sarvam judge.

Each stage proposes edits for the rules it OWNS; code re-applies them through the guards
(engine/guards.py + engine/shapes.py). The judge never sees SOP/rulebook text (Sarvam is not the
LiteLLM endpoint): it gets the transcript, the edits and rule ids only, and can only accept,
reject or shrink edits."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import yaml

from engine.guards import apply_guarded_edits
from engine.linter import lint

ROOT = Path(__file__).resolve().parents[1]
LANG_NAME = {"gu": "Gujarati", "te": "Telugu", "hi": "Hindi", "en": "English"}
PROMPT_FILE = {"gemini": "gemini_lang_script", "gpt": "gpt_format_heuristics", "judge": "sarvam_judge",
               "scan": "sarvam_scan", "ah_judge": "gemini_ah_judge"}
INDIC_ANY = re.compile(r"[\u0900-\u0D7F]")
STAGE_NAME = {"gemini": "LANGUAGE & SCRIPT", "gpt": "FORMAT & HEURISTICS"}
MIN_CONF = {"gemini": 0.6, "gpt": 0.6}


@lru_cache(maxsize=1)
def rulebook() -> list[dict]:
    return yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))


@lru_cache(maxsize=1)
def valid_rule_ids() -> frozenset:
    return frozenset(r["id"] for r in rulebook())


def owned(stage: str, lang: str) -> set:
    ids = {r["id"] for r in rulebook() if r["owner"] == stage}
    # QC 29 Nov 2026: Telugu ah is resolved by code + judge (engine/qc_rules.py); Gujarati ah/eh is not an error.
    ids.discard("FILLER_AH_EH")
    if lang == "te":
        ids.discard("AFFIRMATION_NOT_FILLER")
    return ids


@lru_cache(maxsize=8)
def _prompt(name: str, version: str) -> str:
    return (ROOT / f"prompts/{PROMPT_FILE[name]}_{version}.md").read_text()


def _fmt_rule(r: dict) -> str:
    ex = r.get("examples") or []
    exs = "; ".join(f"`{e.get('wrong', '')}` -> `{e.get('right', '')}`" for e in ex if isinstance(e, dict))
    return f"- {r['id']}: {r['statement']}" + (f" Examples: {exs}" if exs else "")


@lru_cache(maxsize=16)
def _fewshots(stage: str, lang: str) -> tuple[str, str]:
    pos = [json.loads(l) for l in open(ROOT / f"rules/fewshot/{stage}.jsonl")]
    neg = [json.loads(l) for l in open(ROOT / "rules/fewshot/negatives.jsonl")]
    # prefer the row's language, keep the others (rules are shared)
    pos.sort(key=lambda e: e["lang"] != lang)
    P = "\n".join(f"- {e['rule_id']}: `{e['before']}` -> `{e['after']}`" for e in pos) or "(none)"
    N = "\n".join(f"- `{e['before']}` -> `{e['after']}`  ({e['rule_id']}: needs audio)" for e in neg) or "(none)"
    return P, N


def stage_prompt(stage: str, text: str, lang: str, version: str, hints: list[str] | None = None) -> str:
    mine = owned(stage, lang)
    rules = "\n".join(_fmt_rule(r) for r in rulebook() if r["id"] in mine)
    if "FILLER_AH_EH" in mine and stage == "gemini":
        rules += "\n- FILLER_AH_EH: In Telugu, a hesitation `ah`/`Ah` is written `uh` (lowercase)."
    other = ", ".join(r["id"] for r in rulebook() if r["id"] not in mine and r["owner"] != "audio")
    P, N = _fewshots(stage, lang)
    H = ""
    if hints:
        H = "## Possible violations flagged by automatic checks (verify each; ignore false alarms)\n" + \
            "\n".join(f"- {h}" for h in hints) + "\n\n"
    extra = ', "flags": [{"drug": "<drug name as typed>", "reason": "<why the spelling is doubtful>"}]' if stage == "gpt" else ""
    t = _prompt(stage, version)
    for k, v in {"{{STAGE_NAME}}": STAGE_NAME[stage], "{{LANG_NAME}}": LANG_NAME.get(lang, lang),
                 "{{LANG}}": lang, "{{RULES}}": rules, "{{OTHER_RULES}}": other, "{{FEWSHOTS}}": P,
                 "{{NEGATIVES}}": N, "{{HINTS}}": H, "{{TEXT}}": text, "{{EXTRA_SCHEMA}}": extra}.items():
        t = t.replace(k, v)
    return t


def lint_hints(text: str, lang: str, stage: str) -> list[str]:
    mine = owned(stage, lang)
    out, seen = [], set()
    for f in lint(text, lang):
        if f["rule_id"] in mine and (f["rule_id"], f["snippet"]) not in seen:
            seen.add((f["rule_id"], f["snippet"]))
            out.append(f"{f['rule_id']}: `{f['snippet']}`")
    return out[:25]


def run_stage(llm, stage: str, text: str, lang: str, version: str, hints=None, tag="") -> dict:
    prompt = stage_prompt(stage, text, lang, version, hints)
    res = llm.chat_json(stage, [{"role": "user", "content": prompt}], prompt_version=f"{stage}_{version}", tag=tag)
    js = res.get("json") or {}
    edits = js.get("edits") if isinstance(js, dict) else None
    if not isinstance(edits, list):
        edits = []
    new, kept, rejected = apply_guarded_edits(text, edits, set(valid_rule_ids()), owned(stage, lang), lang=lang,
                                              min_conf=MIN_CONF[stage], stage=stage)
    flags = js.get("flags", []) if isinstance(js, dict) and isinstance(js.get("flags"), list) else []
    flags = [f for f in flags if isinstance(f, dict) and isinstance(f.get("drug"), str) and f["drug"] in text]
    return {"text": new, "kept": kept, "rejected": rejected, "flags": flags, "cost": res.get("cost_nominal", res.get("cost", 0.0)),
            "latency_s": res.get("latency_s", 0.0) or 0.0, "error": res.get("error"), "n_proposed": len(edits)}


def check_question(e: dict, lang: str) -> str | None:
    """Factual yes/no question that verifies an edit without quoting the SOP. None = no check needed
    (the code shape guard fully determines correctness, e.g. a space or filler spelling)."""
    r, b, a = e["rule_id"], e["before"], e["after"]
    L = LANG_NAME.get(lang, lang)
    if r in ("ENGLISH_WORD_LATIN_SCRIPT", "ENGLISH_MEDICAL_TERMS", "PROPER_NOUN_ENGLISH"):
        return (f"The transcript mixes {L} and English, and English words are sometimes typed in {L} letters. "
                f"Is `{b}` such an English word (or English/proper name) typed in {L} letters, so that `{a}` is the same "
                f"word written in Latin letters (a {L} suffix may stay attached)?")
    if r == "AFFIRMATION_NOT_FILLER":
        return f"In this context, is the `{b}` a 'yes' / 'okay' / acknowledgement reply (rather than a hesitation sound)?"
    if r == "FILLER_AH_EH" and lang == "te":
        return f"In this context, is the `ah` in `{b}` a hesitation sound (rather than a 'yes'/acknowledgement reply)?"
    if r == "SUFFIX_JOIN_NATIVE":
        bw, aw = b.split(), a.split()
        for i in range(len(bw) - 1):  # the pair the edit glues: bw[i] + bw[i+1] == one word of `after`
            if bw[i] + bw[i + 1] in aw:
                return (f"In `{b}`, is `{bw[i + 1]}` a postposition / case marker (such as from, in, to, of) that "
                        f"grammatically belongs to the word `{bw[i]}` right before it - not the tag 'right?' / 'and', "
                        f"not the negation 'no/not', not an emphasis particle, and not an independent word?")
        return None
    if r in ("SUFFIX_JOIN_ENGLISH", "SUFFIX_JOIN_BRACKET", "TELUGU_U_SUFFIX"):
        return f"In `{b}`, is the {L} piece after the English word/bracket a suffix or postposition attached to it (not a separate word, not an honorific after a name)?"
    if r == "CAPS_MEDICAL":
        return (f"Is the capitalised term in `{a}` a diagnosis/disease, clinical finding, drug or drug class/therapy, test, "
                f"procedure, specialist title, vital sign, or brand (not a body part, symptom, laterality or everyday word)?")
    if r == "LOWER_NON_MEDICAL":
        return (f"Is the lower-cased word in `{a}` a body part, symptom, laterality, examination method or everyday word "
                f"(not a disease name, drug, test, procedure, specialist title or vital sign, and not a sentence start)?")
    if r == "QUESTION_MARK":
        return f"Is the sentence that now ends with `?` in `{a}` unmistakably a question from its words alone (a question word or a tag question)?"
    if r == "COMMA_LIST":
        return f"Does the comma that the change adds in `{a}` separate two items of a list (not just a pause between clauses)?"
    if r == "SENTENCE_BOUNDARY":
        return f"Is the full stop added in `{a}` clearly the end of a sentence from the words alone?"
    if r == "FILLER_PUNCT":
        return (f"In the proposed `{a}`, is the punctuation around the filler sound right: a comma after a filler that sits "
                f"inside a sentence, or its own full stop when the filler stands alone between two sentences?")
    if r in ("SPOKEN_SIDE_VERBATIM", "BRAND_FORMAT"):
        return f"Is `{a}` only a spelling/format correction of the same word(s) as `{b}` (same word, nothing else changed)?"
    if r == "NUM_UNDER3_WORDS":
        return f"Is `{a}` the same number as `{b}`, written as an English word?"
    if r in ("DR_TO_DOCTOR", "DATE_SPOKEN_CASE", "CAPS_MONTH", "FILLER_ALLOWED_SET"):
        return None  # fully determined by the code shape guard
    # bracket / number / format rules
    return (f"In `{a}`, does every part in curly braces {{}} denote exactly the same value/term as the spoken words "
            f"in its square brackets [] (number values equal, nothing added or dropped)?")


def _fill(t: str, m: dict) -> str:
    for k, v in m.items():
        t = t.replace(k, v)
    return t


def judge_role(llm) -> str:
    return llm.cfg.get("judge_model", "sarvam")


def ask_judge(llm, text: str, e: dict, lang: str, version: str, tag: str = "", question: str | None = None) -> dict:
    """One yes/no verification of edit `e` against `text`. Fails closed (no answer = no)."""
    q = question or check_question(e, lang)
    t = _fill(_prompt("judge", version), {"{{LANG_NAME}}": LANG_NAME.get(lang, lang), "{{TEXT}}": text,
                                         "{{QUESTION}}": q, "{{BEFORE}}": e["before"], "{{AFTER}}": e["after"]})
    res = llm.chat_json(judge_role(llm), [{"role": "user", "content": t}], prompt_version=f"judge_{version}", tag=tag,
                        max_tokens=400)
    js = res.get("json") if isinstance(res.get("json"), dict) else {}
    ans = str(js.get("answer", "")).strip().lower()
    return {"yes": ans == "yes", "answer": ans, "reason": js.get("reason", "judge gave no answer"), "ok": bool(js),
            "question": q, "cost": res.get("cost_nominal", res.get("cost", 0.0)), "latency_s": res.get("latency_s", 0.0) or 0.0}


def ask_ah(llm, text: str, char_start: int, word: str, lang: str, version: str = "v001", tag: str = "",
           role: str | None = None) -> dict:
    """Telugu reply-position `ah` (rules AFFIRMATION_NOT_FILLER / FILLER_AH_EH): the one occurrence at char_start is
    marked ⟦ah⟧ so the judge knows which one is meant. label = yes | hesitation | unsure (fails to unsure)."""
    assert text[char_start:char_start + len(word)] == word
    marked = text[:char_start] + "⟦" + word + "⟧" + text[char_start + len(word):]
    t = _fill(_prompt("ah_judge", version), {"{{LANG_NAME}}": LANG_NAME.get(lang, lang), "{{TEXT}}": marked})
    res = llm.chat_json(role or judge_role(llm), [{"role": "user", "content": t}], prompt_version=f"ah_judge_{version}",
                        tag=tag, max_tokens=400 if (role or judge_role(llm)) != "gpt" else 2000)
    js = res.get("json") if isinstance(res.get("json"), dict) else {}
    lab = str(js.get("label", "")).strip().lower()
    conf = str(js.get("confidence", "low")).strip().lower()
    return {"label": lab if lab in ("yes", "hesitation", "unsure") else "unsure", "reason": js.get("reason", "no answer"),
            "confidence": conf if conf in ("high", "low") else "low",
            "ok": bool(js), "cost": res.get("cost_nominal", res.get("cost", 0.0)), "latency_s": res.get("latency_s", 0.0) or 0.0}


def run_judge(llm, before_text: str, edits: list[dict], final_text: str, lang: str, version: str, tag="",
              scan: bool = True) -> dict:
    """Verification judge (model: config `judge_model`, default gemini since QC sign-off 29 Nov 2026; was Sarvam):
    one yes/no call per edit that needs semantic verification (reason first = the justification), plus one scan
    call for English words still in Indic script (feeds the <=1 retry). The judge prompt quotes no SOP text."""
    L = LANG_NAME.get(lang, lang)
    veto = set(llm.cfg.get("judge_veto_rules", []))
    qs = [(i, check_question(e, lang)) for i, e in enumerate(edits) if e["rule_id"] in veto]
    qs = [(i, q) for i, q in qs if q]
    dec, cost, lat, ok = {}, 0.0, 0.0, True
    for i, q in qs:
        r = ask_judge(llm, before_text, edits[i], lang, version, tag, question=q)
        cost += r["cost"]; lat += r["latency_s"]
        ok = ok and r["ok"]
        dec[i] = {"decision": "accept" if r["yes"] else "reject", "answer": r["answer"], "reason": r["reason"],
                  "question": q}
    missed = []
    if scan and INDIC_ANY.search(final_text):
        t = _fill(_prompt("scan", version), {"{{LANG_NAME}}": L, "{{TEXT}}": final_text})
        res = llm.chat_json(judge_role(llm), [{"role": "user", "content": t}], prompt_version=f"scan_{version}", tag=tag,
                            max_tokens=800)
        cost += res.get("cost_nominal", res.get("cost", 0.0)); lat += res.get("latency_s", 0.0) or 0.0
        js = res.get("json") if isinstance(res.get("json"), dict) else {}
        for m in js.get("words", []) if isinstance(js.get("words"), list) else []:
            if isinstance(m, dict) and isinstance(m.get("span"), str) and m["span"].strip() and \
                    m["span"] in final_text and INDIC_ANY.search(m["span"]) and isinstance(m.get("english"), str):
                missed.append({"rule_id": "ENGLISH_WORD_LATIN_SCRIPT", "span": m["span"],
                               "reason": f"possibly the English word '{m['english']}' typed in Indic script"})
    return {"decisions": dec, "missed": missed, "cost": cost, "latency_s": lat, "ok": ok}
