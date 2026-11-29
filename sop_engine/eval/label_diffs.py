"""Label every 2une->ground_truth diff hunk as SOP or AUDIO (or MIXED with an SOP-only
version), build `sop_target`, and normalise reviewer comments.

Deterministic heuristics run first; leftover hunks go to one cached GPT labeling call per row.
Outputs: data/labeled/hunks.jsonl, data/labeled/rows_labeled.jsonl, data/labeled/comments.jsonl
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from rapidfuzz.distance import Levenshtein as Lev

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.categories import RULE_CATEGORY, split_comment  # noqa: E402
from engine.normalizer import TARGET_CLEAN_RULES, normalize  # noqa: E402
from engine.tokens import FILLERS, NONSOP_FILLERS, PUNCT, has_indic, spoken  # noqa: E402
from eval.align import align, apply_hunks  # noqa: E402

AFFIRM = {"હા", "ఆ", "हां", "हाँ", "ఆఁ"}
MONTHS = {m.lower() for m in "January February March April May June July August September October November December".split()}
EN_NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                     "fifteen sixteen seventeen eighteen nineteen".split())}
for t, w in zip(range(20, 100, 10), "twenty thirty forty fifty sixty seventy eighty ninety".split()):
    EN_NUM[w] = t


def strip_mark(k: str) -> str:
    if k == "␣$":
        return ""
    return re.sub(r"^[\^␣⏎⁀]+", "", k)


def is_punct(k: str) -> bool:
    s = strip_mark(k)
    return len(s) == 1 and s in PUNCT


def content(keys):
    return [strip_mark(k) for k in keys if strip_mark(k) and not is_punct(k)]


def puncts(keys):
    return [strip_mark(k) for k in keys if is_punct(k)]


def fold(s: str) -> str:
    return s.casefold()


def spoken_norm(s: str) -> str:
    return re.sub(r"[\s\W_]+", "", spoken(s)).casefold()


def has_bracket(s: str) -> bool:
    return bool(re.search(r"[\[\]{}]", s))


def is_filler_word(w: str) -> bool:
    return fold(w) in FILLERS


def ws_rule(src, tgt) -> str:
    both = " ".join(src + tgt)
    if "⏎" in both:
        return "WS_LINEBREAK"
    if "^" in both or "␣$" in both:
        return "WS_TRIM"
    if "␣␣" in both:
        return "WS_DOUBLE_SPACE"
    if any(k.startswith("␣") and is_punct(k) for k in src + tgt):
        return "WS_SPACE_BEFORE_PUNCT"
    if "⁀" in both:
        return "WS_SPACE_AFTER_PUNCT"
    return "WS_DOUBLE_SPACE"


def words_to_num(ws: list[str]):
    tot = 0
    for w in ws:
        w = fold(w)
        if w not in EN_NUM:
            return None
        tot += EN_NUM[w]
    return tot


def case_rule(s: str, t: str, prev_key: str) -> str:
    if is_filler_word(s):
        return "FILLER_LOWERCASE"
    if has_bracket(s):
        inner = spoken(s)
        if any(fold(w) in MONTHS for w in re.findall(r"\w+", inner)):
            return "DATE_SPOKEN_CASE"
        return "CAPS_MEDICAL"
    if fold(s) in MONTHS:
        return "CAPS_MONTH"
    if strip_mark(prev_key) in (".", "?", "!") and s[:1].islower() and t[:1].isupper() and s[1:] == t[1:]:
        return "SENT_START_CAP"
    upper_t = sum(c.isupper() for c in t)
    upper_s = sum(c.isupper() for c in s)
    return "CAPS_MEDICAL" if upper_t > upper_s else "LOWER_NON_MEDICAL"


def punct_rule(h, sc_keys, prev_key) -> str:
    sp, tp = puncts(h.src), puncts(h.tgt)
    ctxw = content(h.src) + [strip_mark(prev_key)]
    if any(is_filler_word(w) for w in ctxw) or any(is_filler_word(w) for w in re.findall(r"\S+", h.ctx_after)[:1]):
        return "FILLER_PUNCT"
    if "?" in sp + tp and sp.count("?") != tp.count("?"):
        return "QUESTION_MARK"
    if ("." in tp and "," in sp) or ("," in tp and "." in sp):
        return "SENTENCE_BOUNDARY"
    if tp.count(",") > sp.count(","):
        return "COMMA_LIST"
    return "SENTENCE_BOUNDARY"


def pair_rule(s: str, t: str, prev_key: str):
    """Classify a 1:1 content-token substitution. Returns (label, rule) or None."""
    if s == t:
        return ("EQ", "")
    if fold(s) == fold(t):
        return ("SOP", case_rule(s, t, prev_key))
    fs, ft = fold(s), fold(t)
    if fs in NONSOP_FILLERS | {"ah", "eh"} and ft == "uh":
        return ("SOP", "FILLER_AH_EH")
    if fs in {"ah", "huh", "eh"} and t in AFFIRM:
        return ("SOP", "AFFIRMATION_NOT_FILLER")
    if fs in NONSOP_FILLERS and ft in FILLERS:
        return ("SOP", "FILLER_ALLOWED_SET")
    if fs in FILLERS and ft in FILLERS:
        return ("AUDIO", "AUDIO_FILLER_PRESENCE")
    if fs in FILLERS and t in AFFIRM or s in AFFIRM and ft in FILLERS:
        return None  # ambiguous: audio vs rule
    if s.isdigit() and not has_bracket(t) and words_to_num(t.split()) == int(s):
        return ("SOP", "NUM_UNDER3_WORDS")
    if has_bracket(s) or has_bracket(t):
        if spoken_norm(s) == spoken_norm(t):
            return ("SOP", bracket_rule(s, t))
        return None
    if has_indic(s) and has_indic(t) and not re.search(r"[A-Za-z]", s + t):
        return ("AUDIO", "AUDIO_MISHEARD")
    return None


def bracket_rule(s: str, t: str) -> str:
    bs, bt = s.count("{"), t.count("{")
    if bs and not bt:
        m = re.search(r"\[([^\]]*)\]\{([^}]*)\}", s)
        if m and fold(m.group(1).strip()) == fold(m.group(2).strip()):
            return "DOUBLE_REP_IDENTICAL_SIDES"
        if m and re.fullmatch(r"[\d.]+", m.group(2).strip()):
            return "NUM_UNDER3_WORDS"
        return "DOUBLE_REP_SAID_AS_WORD"
    if bt and not bs:
        m = re.search(r"\{([^}]*)\}", t)
        c = m.group(1) if m else ""
        if re.fullmatch(r"[\d,]+", c):
            return "NUM_3PLUS_ANNOTATE" if len(c.replace(",", "")) >= 3 else "NUM_UNDER3_CLINICAL"
        if re.search(r"(?i)grade|stage|class", c):
            return "GRADE_STAGE_CLASS"
        if re.fullmatch(r"[A-Z0-9&/ ]+", c):
            return "ACRONYM_SPACED"
        return "BRACKET_NOTATION"
    sb = re.findall(r"\{([^}]*)\}", s)
    tb = re.findall(r"\{([^}]*)\}", t)
    if len(sb) == len(tb) and all(fold(a) == fold(b) for a, b in zip(sb, tb)):
        return "DATE_SPOKEN_CASE" if any(fold(w) in MONTHS for w in re.findall(r"\w+", s)) else "SPOKEN_SIDE_VERBATIM"
    if len(tb) < len(sb):
        return "DOUBLE_REP_STRENGTH_SEPARATE" if False else "DOUBLE_REP_TEST_FULL"
    if re.search(r"(?i)grade|stage|class", " ".join(tb)):
        return "GRADE_STAGE_CLASS"
    if re.search(r"\d/\d|\d-\d", " ".join(tb)) and re.search(r"\d", " ".join(sb)):
        return "DATE_FORMAT"
    return "DOUBLE_REP_TEST_FULL"


def heuristic(h, st, prev_key: str):
    """Returns (label, rule_id, how) or None for LLM fallback."""
    S, T = h.src, h.tgt
    Sc, Tc = content(S), content(T)
    Sp, Tp = puncts(S), puncts(T)
    s_is, t_is = sum(x == "<is>" for x in Sc), sum(x == "<is>" for x in Tc)
    # 1) <is> added/removed
    if s_is != t_is:
        rest_s = [x for x in Sc if x != "<is>"]
        rest_t = [x for x in Tc if x != "<is>"]
        if not rest_t or not rest_s or [fold(x) for x in rest_s] == [fold(x) for x in rest_t]:
            return ("AUDIO", "AUDIO_IS_PLACEMENT", "is_tag")
        return None
    # 2) whitespace-only
    if [strip_mark(k) for k in S if strip_mark(k)] == [strip_mark(k) for k in T if strip_mark(k)]:
        return ("SOP", ws_rule(S, T), "whitespace")
    # 3) join / split (same chars, different tokenisation)
    if Sp == Tp and Sc and Tc and len(Sc) != len(Tc) and fold("".join(Sc)) == fold("".join(Tc)):
        if len(Tc) < len(Sc):
            joined = " ".join(Sc)
            if "}" in joined:
                return ("SOP", "SUFFIX_JOIN_BRACKET", "join")
            if any(x == "ఉ" for x in Sc):
                return ("SOP", "TELUGU_U_SUFFIX", "join")
            if re.search(r"[A-Za-z]", joined) and has_indic(joined):
                return ("SOP", "SUFFIX_JOIN_ENGLISH", "join")
            if has_bracket(joined):
                return ("SOP", "BRACKET_NOTATION", "join")
            if has_indic(joined):
                return ("SOP", "SUFFIX_JOIN_NATIVE", "join")
            return None
        joined = " ".join(Tc)
        if "{" in joined and joined.count("{") > 1:
            return ("SOP", "BRACKET_PAIR_SPACING", "split")
        return ("SOP", "SPLIT_EXCEPTIONS", "split")
    # 4) pure insertion / deletion of content
    if not Sc and Tc:
        if all(is_filler_word(x) for x in Tc):
            return ("AUDIO", "AUDIO_FILLER_PRESENCE", "ins_filler")
        return ("AUDIO", "AUDIO_MISSED", "ins_content")
    if Sc and not Tc:
        if all(is_filler_word(x) for x in Sc):
            return ("AUDIO", "AUDIO_FILLER_PRESENCE", "del_filler")
        return ("AUDIO", "AUDIO_MISSED", "del_content")
    # 5) same number of content tokens: pairwise
    if len(Sc) == len(Tc):
        labels, rules = [], []
        prev = prev_key
        for s, t in zip(Sc, Tc):
            r = pair_rule(s, t, prev)
            if r is None:
                return None
            if r[0] != "EQ":
                labels.append(r[0]); rules.append(r[1])
            prev = t
        if Sp != Tp:
            labels.append("SOP"); rules.append(punct_rule(h, Sc, prev_key))
        if not labels:
            return ("SOP", ws_rule(S, T), "ws_in_pairs")
        if all(x == "SOP" for x in labels):
            # punctuation-only boundary changes that are not around fillers/questions -> LLM decides SOP vs prosody
            if rules == ["SENTENCE_BOUNDARY"]:
                return None
            return ("SOP", rules[0], "pairwise" + ("+" + "+".join(rules[1:]) if len(rules) > 1 else ""))
        if all(x == "AUDIO" for x in labels):
            return ("AUDIO", rules[0], "pairwise")
        return None
    # 6) bracket regrouping with equal spoken content (e.g. Calvoli [X T]{XT} -> [Calvoli X T]{Calvoli XT})
    s_txt, t_txt = " ".join(Sc), " ".join(Tc)
    if (has_bracket(s_txt) or has_bracket(t_txt)) and spoken_norm(s_txt) == spoken_norm(t_txt):
        if Sp == Tp:
            return ("SOP", bracket_rule(s_txt, t_txt), "bracket_regroup")
        return None
    # 7) number words <-> digits across tokens ("10" -> "ten" handled pairwise; here multiword)
    return None


# ───────────────────────── LLM fallback ─────────────────────────

def rules_brief(rulebook) -> str:
    return "\n".join(f"- {r['id']} [{r['owner']}]: {r['statement']}" for r in rulebook)


def llm_label_row(llm, prompt_tmpl: str, rb_text: str, row: dict, pending: list, pv: str) -> dict:
    hunks_txt = "\n".join(
        f'{{"id": {k}, "context_before": {json.dumps(h.ctx_before[-60:], ensure_ascii=False)}, '
        f'"annotator": {json.dumps(h.src_text, ensure_ascii=False)}, "reviewer_gt": {json.dumps(h.tgt_text, ensure_ascii=False)}, '
        f'"context_after": {json.dumps(h.ctx_after[:60], ensure_ascii=False)}}}'
        for k, h in pending)
    user = (prompt_tmpl.replace("{{RULES}}", rb_text)
            .replace("{{LANG}}", row["lang"]).replace("{{COMMENT}}", row["reviewer_comment"] or "(none)")
            .replace("{{INPUT}}", row["input"]).replace("{{GT}}", row["target_raw"]).replace("{{HUNKS}}", hunks_txt))
    msgs = [{"role": "system", "content": "You are a meticulous QC analyst for medical transcription. Output strict JSON only."},
            {"role": "user", "content": user}]
    return llm.chat_json("gpt", msgs, prompt_version=f"labeler_{pv}", tag=f"label:{row['row']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-llm", action="store_true")
    args = ap.parse_args()
    cfg = yaml.safe_load(open(ROOT / "config.yaml"))
    rulebook = yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))
    rule_ids = {r["id"] for r in rulebook}
    rows = [json.loads(l) for l in open(ROOT / "data/rows.jsonl")]
    pv = cfg["prompt_versions"]["labeler"]
    prompt_tmpl = (ROOT / f"prompts/labeler_{pv}.md").read_text()
    rb_text = rules_brief(rulebook)

    work = []
    for row in rows:
        if row["excluded"]:
            continue
        st, tt, hunks = align(row["input"], row["target_raw"])
        pending = []
        for k, h in enumerate(hunks):
            prev_key = st[h.i1 - 1].key if h.i1 > 0 else ""
            r = heuristic(h, st, prev_key)
            if r:
                h.label, h.rule_id, h.how = r[0], r[1], "heur:" + r[2]
            else:
                pending.append((k, h))
        work.append((row, st, tt, hunks, pending))

    n_pending = sum(len(p) for *_, p in work)
    print(f"hunks total={sum(len(w[3]) for w in work)} heuristic={sum(len(w[3]) for w in work) - n_pending} pending_llm={n_pending}"
          f" rows_needing_llm={sum(1 for w in work if w[4])}")

    if not args.no_llm:
        from engine.llm import LLM
        llm = LLM(cfg)

        def do(w):
            row, st, tt, hunks, pending = w
            if not pending:
                return None
            return llm_label_row(llm, prompt_tmpl, rb_text, row, pending, pv)
        results = llm.map(do, work)
        print("llm stats:", llm.run_stats, "total spend so far:", round(llm.total_spend(), 4))
    else:
        results = [None] * len(work)

    out_h, out_rows, out_c = [], [], []
    for (row, st, tt, hunks, pending), res in zip(work, results):
        js = (res or {}).get("json") or {}
        by_id = {int(x.get("id", -1)): x for x in js.get("hunks", []) if isinstance(x, dict)}
        for k, h in pending:
            x = by_id.get(k)
            if not x:
                h.label, h.rule_id, h.how = "AUDIO", "AUDIO_MISHEARD", "fallback:no_llm"
                continue
            lab = str(x.get("label", "AUDIO")).upper()
            h.label = lab if lab in ("SOP", "AUDIO", "MIXED") else "AUDIO"
            rid = x.get("rule_id") or ""
            h.rule_id = rid if rid in rule_ids else ("AUDIO_MISHEARD" if h.label == "AUDIO" else "BRACKET_NOTATION")
            h.how = "llm"
            h.extra["reason"] = x.get("reason", "")
            if h.label == "MIXED":
                h.sop_text = x.get("sop_text")
                if h.sop_text is None:
                    h.label = "AUDIO"
                else:
                    # derive the SOP rule from the annotator -> sop_text mini-diff
                    mst, _, mh = align(h.src_text, h.sop_text)
                    rr = [heuristic(m, mst, mst[m.i1 - 1].key if m.i1 > 0 else "") for m in mh]
                    rr = [r for r in rr if r and r[0] == "SOP"]
                    if rr:
                        h.rule_id = rr[0][1]
                    elif rid not in rule_ids or rid.startswith("AUDIO"):
                        h.rule_id = "BRACKET_NOTATION" if has_bracket(h.sop_text) else "SENTENCE_BOUNDARY"
                    if h.sop_text.strip() == h.src_text.strip():
                        h.label, h.rule_id = "AUDIO", (rid if rid.startswith("AUDIO") else "AUDIO_MISHEARD")
        for k, h in enumerate(hunks):
            h.category = RULE_CATEGORY.get(h.rule_id, h.rule_id)
        sop_target = apply_hunks(st, tt, hunks)
        row2 = dict(row)
        row2["sop_target"] = sop_target
        row2["sop_target_clean"] = normalize(sop_target, row["lang"], {"only_rules": TARGET_CLEAN_RULES})[0]
        row2["n_hunks"] = len(hunks)
        row2["n_sop"] = sum(h.label in ("SOP", "MIXED") for h in hunks)
        row2["n_audio"] = sum(h.label == "AUDIO" for h in hunks)
        row2["sop_rules"] = sorted({h.rule_id for h in hunks if h.label in ("SOP", "MIXED")})
        out_rows.append(row2)
        for k, h in enumerate(hunks):
            d = h.to_dict(); d.update(row=row["row"], lang=row["lang"], split=row["split"], hunk_id=k)
            out_h.append(d)
        # comments
        entries = split_comment(row["reviewer_comment"])
        llm_c = js.get("comment_entries") or []
        for e in entries:
            if e["class"] == "?" and llm_c:
                # take class/category from the LLM entry whose snippet overlaps most
                best = max(llm_c, key=lambda c: Lev.normalized_similarity(str(c.get("snippet", "")), e["snippet"]))
                e["class"] = str(best.get("class", "?")).upper()
                e["category"] = best.get("category", "?")
                e["how"] = "llm"
            out_c.append({**e, "row": row["row"], "lang": row["lang"], "split": row["split"], "verdict": row["verdict"]})

    d = ROOT / "data/labeled"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "hunks.jsonl", "w") as f:
        for x in out_h:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(d / "rows_labeled.jsonl", "w") as f:
        for x in out_rows:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(d / "comments.jsonl", "w") as f:
        for x in out_c:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    import collections
    print("labels:", collections.Counter(h["label"] for h in out_h))
    print("how:", collections.Counter(h["how"].split(":")[0] for h in out_h))


if __name__ == "__main__":
    main()
