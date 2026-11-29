"""Pulse SOP compliance engine.

normalizer (code) -> Gemini (language/script) -> GPT (formats/heuristics) -> guards (every edit)
-> Sarvam judge (a factual yes/no verification per risky edit; never sees SOP text; fails closed;
also lists English words still in Indic script) -> <=1 retry of the owning stage on those
misses (retry edits are guarded and judged again) -> final whole-text safety check -> code
normalizer again (idempotent) -> review_writer -> verdict.

Usage:  python -m engine.pipeline --in X.xlsx --lang auto [--out outputs/X_engine.xlsx]
"""
from __future__ import annotations

import argparse
import json
import time
from functools import lru_cache
from pathlib import Path

import yaml

from engine.guards import apply_guarded_edits, content_ok
from engine.llm import LLM, load_config
from engine.fillers import apply_filler_lexicon
from engine.punctuation import apply_punctuation, _is_filler_comma_only
from engine.medterms import find_casing_issues
from engine.normalizer import normalize
from engine.review_writer import write_review
from engine.stages import owned, run_judge, run_stage, lint_hints, valid_rule_ids
from engine.tokens import script_counts
from engine.verdict import verdict

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_OPTS = {"lint_hints": True, "judge": True, "retry": True, "advisory": True, "medical_dictionary": True, "filler_lexicon": True, "punctuation": True,
                "verdict_includes_advisory": False}


def _reapply(base: str, edits: list[dict], lang: str) -> tuple[str, list, list]:
    """Re-apply a subset of previously accepted edits (in order) to base, through all guards."""
    text, kept, rej = base, [], []
    for e in edits:
        e = {k: v for k, v in e.items() if k != "occurrence"}  # positions now come from char_start
        t2, k, r = apply_guarded_edits(text, [e], set(valid_rule_ids()), set(), lang=lang, stage=e.get("stage", ""))
        if k:
            text = t2
            kept += k
        else:
            rej += r
    return text, kept, rej


@lru_cache(maxsize=1)
def _policy() -> dict:
    f = ROOT / "rules/apply_policy.yaml"
    return yaml.safe_load(open(f))["policy"] if f.exists() else {}


def applies(rule_id: str, lang: str) -> bool:
    """rules/apply_policy.yaml (learned on train): may this rule change the text, or is it advisory?"""
    p = _policy().get(lang if lang in _policy() else "gu", {})
    return p.get(rule_id, {"apply": True})["apply"] if p else True


def _split_applied(base: str, kept: list[dict], lang: str):
    app = [e for e in kept if applies(e["rule_id"], lang)]
    adv = [{**e, "advisory": True} for e in kept if not applies(e["rule_id"], lang)]
    if not adv:
        return None, app, adv
    text, app2, _ = _reapply(base, app, lang)
    return text, app2, adv


def process(text: str, lang: str, llm: LLM, cfg: dict, opts: dict | None = None, tag: str = "") -> dict:
    opts = {**DEFAULT_OPTS, **(opts or {})}
    pv = cfg["prompt_versions"]
    t0 = time.time()
    log = {"rejected": [], "judge": [], "retry": []}
    cost, lat = 0.0, 0.0

    # 1. deterministic normalizer
    t_code, code_edits = normalize(text, lang)
    llm_edits, flags, suggestions = [], [], []

    # 1a. filler lexicon (rules/filler_lexicon.json): unconditional SOP/QC_SHEET mappings applied in code,
    #     PROPOSED / conditional ones suggested only
    if opts["filler_lexicon"]:
        fl = cfg.get("fillers", {})
        t_code, f_app, f_sug = apply_filler_lexicon(t_code, lang, apply_sources=tuple(fl.get("apply_sources", ["SOP", "QC_SHEET"])),
                                                    suggest_sources=tuple(fl.get("suggest_sources", ["PROPOSED"])))
        code_edits += f_app
        suggestions += [{**e, "advisory": True} for e in f_sug]

    # 1b. medical-term casing from rules/medical_terms.yaml (CAPS_MEDICAL's source of truth; option B).
    #     Dictionary terms are applied through the guards; QC-flagged terms are only suggested.
    if opts["medical_dictionary"]:
        sure = find_casing_issues(t_code, include_qc=False, lowercase=False)
        t_code, kept, rej = apply_guarded_edits(t_code, [{**e, "confidence": 1.0} for e in sure],
                                                set(valid_rule_ids()), {"CAPS_MEDICAL"}, lang=lang,
                                                stage="dictionary")
        code_edits += kept
        log["rejected"] += [{"stage": "dictionary", "edit": e, "reason": why} for e, why in rej]
        suggestions += [{**e, "stage": "dictionary", "advisory": True, "reason": "QC-flagged term"}
                        for e in find_casing_issues(t_code, include_qc=True, lowercase=False)]
    cur = t_code

    # 2./3. Gemini then GPT
    for stage in ("gemini", "gpt"):
        hints = lint_hints(cur, lang, stage) if opts["lint_hints"] else None
        r = run_stage(llm, stage, cur, lang, pv[stage], hints, tag=f"{tag}:{stage}")
        cost += r["cost"]; lat += r["latency_s"]
        t_app, app, adv = _split_applied(cur, r["kept"], lang) if opts["advisory"] else (None, r["kept"], [])
        cur = r["text"] if t_app is None else t_app
        llm_edits += app
        suggestions += adv
        flags += r["flags"]
        log["rejected"] += [{"stage": stage, "edit": e, "reason": why} for e, why in r["rejected"]]
        if r.get("error"):
            log.setdefault("errors", []).append({stage: r["error"]})

    # 4. judge
    def judged(base, edits, final, scan=True):
        if not opts["judge"]:
            return final, edits, []
        j = run_judge(llm, base, edits, final, lang, pv["judge"], tag=f"{tag}:judge", scan=scan and opts["retry"])
        nonlocal cost, lat
        cost += j["cost"]; lat += j["latency_s"]
        if not j.get("ok", True):  # an unanswered check is already a reject (fail closed)
            log.setdefault("errors", []).append({"judge": "some checks unanswered"})
        keep = []
        for i, e in enumerate(edits):
            d = j["decisions"].get(i, {"decision": "accept"})
            dec = str(d.get("decision", "accept")).lower()
            log["judge"].append({"edit": e, "decision": dec, "reason": d.get("reason", ""), "question": d.get("question")})
            if dec == "reject":
                continue
            if dec == "revise" and isinstance(d.get("after"), str) and d["after"] != e["after"]:
                keep.append({**e, "after": d["after"], "judge_revised": True})
            else:
                keep.append(e)
        new, kept, rej = _reapply(base, keep, lang)
        log["rejected"] += [{"stage": "judge_reapply", "edit": e, "reason": why} for e, why in rej]
        return new, kept, j["missed"]

    final, llm_edits, missed = judged(t_code, llm_edits, cur)

    # 5. <=1 retry of the owning stage on judge-reported misses
    if opts["retry"] and missed:
        for stage in ("gemini", "gpt"):
            mine = owned(stage, lang)
            ms = [m for m in missed if m["rule_id"] in mine]
            if not ms:
                continue
            hints = [f"{m['rule_id']}: `{m['span']}` ({m.get('reason', '')})" for m in ms]
            r = run_stage(llm, stage, final, lang, pv[stage], hints, tag=f"{tag}:{stage}:retry")
            cost += r["cost"]; lat += r["latency_s"]
            log["retry"].append({"stage": stage, "hints": hints, "kept": r["kept"]})
            log["rejected"] += [{"stage": stage + "_retry", "edit": e, "reason": why} for e, why in r["rejected"]]
            t_app, app, adv = _split_applied(final, r["kept"], lang) if opts["advisory"] else (None, r["kept"], [])
            suggestions += adv
            if app:
                base = final
                f2, k2, _ = judged(base, app, r["text"] if t_app is None else t_app, scan=False)
                final = f2
                llm_edits += k2
            flags += r["flags"]

    # 6. whole-text safety: the LLM edits together must still preserve content
    ok, why = content_ok(t_code, final, "")
    if not ok and why != "number_changed":
        while llm_edits and not ok:
            llm_edits = llm_edits[:-1]
            final, llm_edits, _ = _reapply(t_code, llm_edits, lang)
            ok, why = content_ok(t_code, final, "")
        log["whole_text_fallback"] = True

    # 7. code normalizer again (idempotent mechanics after LLM edits)
    final2, code2 = normalize(final, lang)
    final = final2

    # 8. deterministic punctuation rules (engine/punctuation.py; modes in config.yaml -> punctuation).
    #    Runs on the final text so LLM inputs (and their cache) are unaffected; applied edits go through the guards.
    punct_edits = []
    if opts["punctuation"]:
        modes = {**cfg.get("punctuation", {}), **opts.get("punctuation_modes", {})}  # opts override for experiments
        guard = lambda t, es: apply_guarded_edits(t, es, set(valid_rule_ids()), {"FILLER_PUNCT"}, lang=lang,
                                                  stage="code_punct")
        final, punct_edits, p_sug, p_rej = apply_punctuation(final, lang, modes, guard)
        log["rejected"] += [{"stage": "code_punct", "edit": e, "reason": why} for e, why in p_rej]
        if modes.get("filler_comma", "suggest") != "off":  # code owns comma-after-filler: drop LLM duplicates
            suggestions = [e for e in suggestions if not (e.get("rule_id") == "FILLER_PUNCT" and e.get("stage") != "code"
                                                          and _is_filler_comma_only(e))]
        suggestions += p_sug
    edits = code_edits + llm_edits + code2 + punct_edits
    seen, uniq_flags = set(), []
    for f in flags:
        if f["drug"] not in seen:
            seen.add(f["drug"]); uniq_flags.append(f)
    sug_lines = [ln + " (advisory)" for ln in write_review(t_code, suggestions)]
    return {"text": final, "edits": edits, "review": write_review(final, edits, uniq_flags),
            "suggestions": sug_lines, "suggestion_edits": suggestions,
            "verdict": verdict(edits + (suggestions if opts["verdict_includes_advisory"] else [])), "flags": uniq_flags, "guard_reverts": len(log["rejected"]),
            "cost_usd": cost, "latency_s": lat, "wall_s": time.time() - t0, "log": log}


def detect_lang(text: str, fallback: str) -> str:
    sc = script_counts(text)
    best = max(("gu", "te", "hi"), key=lambda k: sc[k])
    return best if sc[best] > 0 else fallback


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--lang", default="auto", help="gu | te | auto (script; English-only rows inherit the previous row's language)")
    ap.add_argument("--col", default="2une_transcripts")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    import pandas as pd
    cfg = load_config()
    llm = LLM(cfg)
    df = pd.read_excel(a.inp)
    texts = ["" if pd.isna(x) else str(x) for x in df[a.col]]
    langs, prev = [], "gu"
    for t in texts:
        L = detect_lang(t, prev) if a.lang == "auto" else a.lang
        if L in ("gu", "te"):
            prev = L
        langs.append(L)
    outs = llm.map(lambda i: process(texts[i], langs[i], llm, cfg, tag=f"cli:{i + 1}") if texts[i].strip()
                   else {"text": "", "edits": [], "review": [], "verdict": "", "flags": []}, range(len(texts)))
    df["engine_lang"] = langs
    df["engine_corrected"] = [o["text"] for o in outs]
    df["engine_review"] = ["\n".join(o["review"]) for o in outs]
    df["engine_suggestions"] = ["\n".join(o.get("suggestions", [])) for o in outs]
    df["engine_verdict"] = [o["verdict"] for o in outs]
    df["engine_edits"] = [json.dumps([{k: e.get(k) for k in ("rule_id", "before", "after", "stage")} for e in o["edits"]],
                                     ensure_ascii=False) for o in outs]
    out = a.out or str(ROOT / "outputs" / (Path(a.inp).stem + "_engine.xlsx"))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(out, index=False)
    print("wrote", out, "| spend this run $%.3f" % llm.run_stats["cost_usd"])


if __name__ == "__main__":
    main()
