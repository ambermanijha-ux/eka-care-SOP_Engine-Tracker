"""Pulse SOP compliance engine.

normalizer (code) -> 1a filler lexicon -> 1b medical dictionary -> 1c QC code rules (engine/qc_rules.py;
Telugu reply-position ah: the ah judge, Gemini + GPT must agree, else kept + audio flag) -> Gemini
(language/script) -> GPT (formats/heuristics) -> guards (every edit) -> apply policy (advisory channel)
-> judge (Gemini since 29 Nov 2026, was Sarvam: a factual yes/no verification per risky edit; never sees
SOP text; fails closed; also lists English words still in Indic script) -> <=1 retry of the owning stage on
those misses (retry edits are guarded and judged again) -> final whole-text safety check -> code normalizer
again (idempotent) -> audio flags -> review_writer -> verdict.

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
from engine import qc_rules as QC
from engine.medterms import find_casing_issues
from engine.normalizer import normalize
from engine.review_writer import write_review
from engine.stages import ask_ah, ask_judge, owned, run_judge, run_stage, lint_hints, valid_rule_ids
from engine.tokens import script_counts
from engine.verdict import verdict
from engine.categories import RULE_CATEGORY

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_OPTS = {"lint_hints": True, "judge": True, "retry": True, "advisory": True, "medical_dictionary": True, "filler_lexicon": True, "punctuation": True, "qc_rules": True, "llm_stages": True,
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
def _severity() -> dict:
    d = yaml.safe_load(open(ROOT / "rules/severity.yaml"))
    return {k: v.get("severity", "minor") for k, v in d.get("categories", {}).items()}


@lru_cache(maxsize=1)
def _policy() -> dict:
    f = ROOT / "rules/apply_policy.yaml"
    return yaml.safe_load(open(f))["policy"] if f.exists() else {}


def applies(rule_id: str, lang: str) -> bool:
    """rules/apply_policy.yaml (learned on train): may this rule change the text, or is it advisory?"""
    p = _policy().get(lang if lang in _policy() else "gu", {})
    return p.get(rule_id, {"apply": True})["apply"] if p else True


def _undecided(e: dict) -> bool:
    """QC: Gujarati joins not on the approved list (એ જ -> એજ, X માટે -> Xમાટે) are suggestions only.
    A clause comma (COMMA_LIST with clause=true) is never applied either: it becomes an audio flag."""
    if e["rule_id"] == "COMMA_LIST" and e.get("clause") is True:
        return True
    if e["rule_id"] != "SUFFIX_JOIN_NATIVE":
        return False
    joined = [w for w in e["before"].split() if w not in e["after"].split()]
    return any(w.rstrip(".,?!") in QC.UNDECIDED_JOIN for w in joined[1:])


def _split_applied(base: str, kept: list[dict], lang: str):
    app = [e for e in kept if applies(e["rule_id"], lang) and not _undecided(e)]
    adv = [{**e, "advisory": True} for e in kept if not applies(e["rule_id"], lang) or _undecided(e)]
    if not adv:
        return None, app, adv
    text, app2, _ = _reapply(base, app, lang)
    return text, app2, adv


def process(text: str, lang: str, llm: LLM, cfg: dict, opts: dict | None = None, tag: str = "") -> dict:
    opts = {**DEFAULT_OPTS, **(opts or {})}
    if not opts["llm_stages"]:  # code-only mode (tests, safety check): no model calls at all
        opts["judge"] = False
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
        if opts["qc_rules"]:  # QC: eh is code (Telugu -> uh) or not an error (Gujarati): no lexicon suggestion
            f_sug = [e for e in f_sug if e["before"].casefold() != "eh"]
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
    # 1c. QC-approved code rules (engine/qc_rules.py; decision sheet 29 Nov 2026), applied through the guards,
    #     right to left so position hints stay exact. Telugu reply-position `ah` and Gujarati reply-position
    #     `ah`/`huh` are decided by the judge (justification = its reason); every other change is code.
    audio_flags = []
    if opts["qc_rules"]:
        qc_owner = {"SUFFIX_JOIN_ENGLISH", "SUFFIX_JOIN_BRACKET", "SUFFIX_JOIN_NATIVE", "TELUGU_U_SUFFIX",
                    "SPLIT_EXCEPTIONS", "COMMA_LIST", "FILLER_PUNCT", "FILLER_AH_EH", "AFFIRMATION_NOT_FILLER",
                    "DATE_SPOKEN_CASE", "NUM_UNDER3_WORDS", "BRACKET_PAIR_SPACING"}

        def qc_apply(t, es):
            es = sorted(es, key=lambda e: -e["char_start"])
            t2, kept, rej = apply_guarded_edits(t, es, set(valid_rule_ids()), qc_owner, lang=lang, stage="code_qc")
            log["rejected"].extend({"stage": "code_qc", "edit": e, "reason": why} for e, why in rej)
            return t2, kept

        def decide(e):
            nonlocal cost, lat
            if not opts["judge"]:
                return False, "judge off"
            txt, q = t_code, None
            a, w = e.get("char_start", -1), e.get("before", "")
            if e.get("rule_id") == "AFFIRMATION_NOT_FILLER" and t_code[a:a + len(w)] == w:  # mark the one occurrence
                txt = t_code[:a] + "⟦" + w + "⟧" + t_code[a + len(w):]
                q = (f"In this context, is the marked ⟦{w}⟧ a 'yes' / 'okay' / acknowledgement reply (rather than a "
                     f"hesitation sound)? Look only at the marked one.")
            r = ask_judge(llm, txt, e, lang, pv["judge"], tag=f"{tag}:qc_judge", question=q)
            cost += r["cost"]; lat += r["latency_s"]
            log["judge"].append({"edit": e, "decision": "accept" if r["yes"] else "reject", "reason": r["reason"],
                                 "question": r["question"]})
            return r["yes"], r["reason"]

        t_code, k = qc_apply(t_code, QC.split_honorific_edits(t_code, lang) + QC.join_edits(t_code, lang)
                             + QC.list_comma_edits(t_code))
        code_edits += k
        # RT examples GPT kept missing, made deterministic (each a separate pass: spans may touch)
        for fn in (QC.bracket_glue_edits, QC.date_spoken_case_edits, QC.num_under3_edits):
            t_code, k = qc_apply(t_code, fn(t_code))
            code_edits += k
        suggestions += QC.join_suggestions(t_code, lang) + QC.bracket_glue_suggestions(t_code)
        if lang == "te":
            c, cand = QC.te_ah_split(t_code)

            def decide_ah(e):  # three-way judge that sees the one marked ah (prompt gemini_ah_judge)
                nonlocal cost, lat
                if not opts["judge"]:
                    return "unsure", "judge off"
                # config ah_judge_vote: every listed model must give the same label, else "unsure" (kept + flagged).
                # Train: Gemini alone 26 right / 14 wrong; Gemini+GPT agreement 16 / 5 (19 unsure).
                labs, why = [], ""
                for role in cfg.get("ah_judge_vote", ["gemini"]):
                    r = ask_ah(llm, t_code, e["char_start"], e["before"], lang, pv.get("ah_judge", "v001"),
                               tag=f"{tag}:qc_ah_judge", role=role)
                    cost += r["cost"]; lat += r["latency_s"]
                    labs.append(r["label"]); why = why or r["reason"]
                lab = labs[0] if len(set(labs)) == 1 else "unsure"
                log["judge"].append({"edit": e, "decision": lab, "votes": labs, "reason": why, "question": "ah_judge"})
                return lab, (why if lab != "unsure" or len(set(labs)) == 1 else f"models disagree ({', '.join(labs)})")
            ah_eds, ah_flags = QC.te_ah_resolve(t_code, cand, decide_ah)
            t_code, k = qc_apply(t_code, c + ah_eds)
            audio_flags += ah_flags  # unsure ah: left as typed, flagged (located later by text + position hint)
            code_edits += k
            # a judged ah (reply position) is a call made without audio: apply it AND flag the other reading
            for e in k:
                if "judge" in e.get("reason", ""):
                    alt = "uh" if e["after"] == "ఆ" else "ఆ"
                    suggestions.append({"rule_id": "AFFIRMATION_NOT_FILLER" if alt == "ఆ" else "FILLER_AH_EH",
                                        "before": e["after"], "after": alt, "char_start": e["char_start"],
                                        "stage": "code", "advisory": True, "severity": "minor",
                                        "reason": "judged without audio: if it is " + (
                                            "a 'yes'/'okay' reply, write ఆ" if alt == "ఆ" else "a hesitation, write uh")})
        if lang == "gu":
            yes, unsure = [], []
            for e in QC.gu_yes_candidates(t_code):
                (yes if decide(e)[0] else unsure).append(e)
            t_code, k = qc_apply(t_code, [{**e, "stage": "code", "confidence": 1.0,
                                           "reason": "Gujarati 'yes' is the word હા (judge-confirmed)"} for e in yes])
            code_edits += k
            # QC B: not clearly "yes" -> flag it (never applied)
            suggestions += [{**e, "stage": "code", "advisory": True, "severity": "minor",
                             "reason": "if this is a 'yes' reply, it is the word હા (QC B); left as typed"}
                            for e in unsure if e["before"] in t_code]
            t_code, k = qc_apply(t_code, QC.gu_final_filler_stop(t_code))
            code_edits += k
    cur = t_code

    # 2./3. Gemini then GPT
    for stage in (("gemini", "gpt") if opts["llm_stages"] else ()):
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

    final, llm_edits, missed = judged(t_code, llm_edits, cur) if opts["llm_stages"] else (cur, [], [])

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
    if opts["qc_rules"]:
        # QC D: punctuation around fillers is an AUDIO FLAG (never applied, severity minor)
        audio_flags += QC.filler_audio_flags(final, lang)
        audio_flags += QC.boundary_audio_flags(final)
        # LLM list commas: judge "list items vs clauses"; Gujarati clause commas -> audio flag, Telugu -> dropped
        keep_sug = []
        for e in suggestions:
            if e.get("rule_id") == "COMMA_LIST" and e.get("stage") in ("gpt", "gemini") and e.get("clause") is True:
                audio_flags.append({**e, "kind": "audio_flag", "severity": "minor",
                                    "reason": "comma between clauses: depends on the audio (COMMA_LIST; QC B / Q3.2), "
                                              "flag only" + (f" - {e['reason']}" if e.get("reason") else "")})
                continue
            if e.get("rule_id") == "COMMA_LIST" and e.get("stage") in ("gpt", "gemini"):
                yes, why = decide({**e})
                if yes:
                    keep_sug.append(e)
                else:  # gu: QC B (clause commas flag-only); te: list scope still open (Q3.2) -> flag, never applied
                    audio_flags.append({**e, "kind": "audio_flag", "severity": "minor",
                                        "reason": "comma between clauses: depends on the audio (QC B)" if lang == "gu"
                                        else "comma between clauses: Telugu list scope open (QC Q3.2), flag only"})
                continue
            keep_sug.append(e)
        suggestions = keep_sug
    if opts["punctuation"] and not opts["qc_rules"]:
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
    sev = _severity()
    for e in suggestions:
        e.setdefault("severity", sev.get(RULE_CATEGORY.get(e.get("rule_id", ""), ""), "minor"))
    for e in audio_flags:
        e.setdefault("severity", "minor")
    seen, uniq_flags = set(), []
    for f in flags:
        if f["drug"] not in seen:
            seen.add(f["drug"]); uniq_flags.append(f)
    sug_lines = [ln + " (advisory)" for ln in write_review(t_code, suggestions)]
    return {"text": final, "edits": edits, "review": write_review(final, edits, uniq_flags),
            "suggestions": sug_lines, "suggestion_edits": suggestions,
            "audio_flags": audio_flags,
            "audio_flag_lines": [f"flag (audio, {e['severity']}) - {e['after']}: {e['reason']}" for e in audio_flags],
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
    df["engine_audio_flags"] = ["\n".join(o.get("audio_flag_lines", [])) for o in outs]
    df["engine_verdict"] = [o["verdict"] for o in outs]
    df["engine_edits"] = [json.dumps([{k: e.get(k) for k in ("rule_id", "before", "after", "stage")} for e in o["edits"]],
                                     ensure_ascii=False) for o in outs]
    out = a.out or str(ROOT / "outputs" / (Path(a.inp).stem + "_engine.xlsx"))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(out, index=False)
    print("wrote", out, "| spend this run $%.3f" % llm.run_stats["cost_usd"])


if __name__ == "__main__":
    main()
