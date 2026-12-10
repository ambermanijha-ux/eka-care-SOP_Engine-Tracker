"""Metrics vs sop_target, per language and overall (see README §Metrics).

outputs: {row_id: {"text": str, "edits": [...], "review": [str], "verdict": str,
                   "guard_reverts": int, "cost_usd": float, "latency_s": float}}
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from engine.categories import RULE_CATEGORY, classify_comment_head
from engine.guards import content_ok
from engine.linter import lint
from engine.normalizer import normalize
from engine.tokens import FILLERS, NONSOP_FILLERS, has_indic, plain_words
from engine.verdict import verdict_from_rules
from eval.align import align, edit_distance
from eval.label_diffs import heuristic

ROOT = Path(__file__).resolve().parents[1]

CANON = {  # canonical review categories for comment P/R/F1
    "Caps": "caps", "filler error": "filler", "filler case": "filler", "Punctuation": "punct", "Comma missed": "punct",
    "Question mark": "punct", "combined word": "spacing", "Spacing": "spacing", "Extra space": "spacing",
    "code switch": "spacing", "Double Representation": "double_rep", "Number format": "double_rep",
    "SOP not followed": "double_rep", "Spell error": "spell", "flag": "spell",
}


def load_labeled():
    rows = {r["row"]: r for r in map(json.loads, open(ROOT / "data/labeled/rows_labeled.jsonl"))}
    hunks = defaultdict(list)
    for h in map(json.loads, open(ROOT / "data/labeled/hunks.jsonl")):
        hunks[h["row"]].append(h)
    comments = defaultdict(list)
    for c in map(json.loads, open(ROOT / "data/labeled/comments.jsonl")):
        comments[c["row"]].append(c)
    return rows, hunks, comments


def _hkey(h):
    return (h.i1, h.i2, tuple(h.tgt))


def _rule_for(h, st):
    r = heuristic(h, st, st[h.i1 - 1].key if h.i1 > 0 else "")
    return r[1] if r else "OTHER"


MARK = re.compile(r"[\[\]{}␣⁀⏎^]|\d")


def _markup(keys):
    out = []
    for k in keys:
        s = k.lstrip("^␣⏎⁀")
        if MARK.search(k) or s.casefold() in FILLERS | NONSOP_FILLERS or re.search(r"[A-Z]", s) or (
                re.search(r"[A-Za-z]", s) and has_indic(s)):
            out.append(k)
    return out


def _punct_seq(toks):
    seq, prev = [], ""
    for t in toks:
        if t.kind == "punct":
            seq.append(prev.casefold() + "|" + t.key)
        elif t.kind in ("word", "pair", "tag"):
            prev = t.text
    return seq


# ── QC buckets (decision sheet 29 Nov 2026) ──
def _owner():
    import yaml
    return {r["id"]: r["owner"] for r in yaml.safe_load(open(ROOT / "rules/rulebook.yaml"))}


_OWN = None


def bucket(rule_id: str, lang: str) -> str:
    """code | llm | audio_flag | not_error. Dictionary casing and the always-glued postpositions are code."""
    global _OWN
    _OWN = _OWN or _owner()
    if rule_id == "FILLER_AH_EH" and lang == "gu":
        return "not_error"          # QC: Gujarati ah/eh may stay
    own = _OWN.get(rule_id, "")
    if own == "audio" or rule_id == "FILLER_PUNCT":
        return "audio_flag"
    if own == "code" or rule_id in ("CAPS_MEDICAL", "SUFFIX_JOIN_NATIVE"):
        return "code"
    return "llm"


_HON = re.compile(r"[A-Za-z](?:ભાઈ|બેન|બહેન|ભાભી|સાહેબ|સાબ|साहब|గారు|అన్న|అక్క)")


def _qc_not_error(h) -> bool:
    """Reviewer changes the QC answers rule out or leave undecided: gluing a name to an honorific (QC A7);
    Gujarati એ જ -> એજ / X માટે -> Xમાટે (undecided, not on the approved list)."""
    if _HON.search(h.tgt_text) and not _HON.search(h.src_text):
        return True
    src = h.src_text.split()
    return len(src) >= 2 and src[-1] in ("જ", "માટે") and h.tgt_text.replace(" ", "") == h.src_text.replace(" ", "")


def _overlap(a1, a2, b1, b2):
    return a1 <= b2 and b1 <= a2


def _apply_one(text: str, e: dict):
    b, a = e.get("before", ""), e.get("after", "")
    if not b or b not in text:
        return None
    hint = e.get("char_start", 0) or 0
    pos = min((m.start() for m in re.finditer(re.escape(b), text)), key=lambda p: abs(p - hint))
    return text[:pos] + a + text[pos + len(b):]


def _side_hunks(inp, out, eng_keys, edits):
    """Hunks (vs input) introduced by each suggestion/flag applied on its own to the engine output."""
    hs = []
    for e in edits:
        t2 = _apply_one(out, e)
        if t2 is None or t2 == out:
            continue
        _, _, hh = align(inp, t2)
        hs += [h for h in hh if _hkey(h) not in eng_keys]
    return hs


def f1(p, r):
    return 2 * p * r / (p + r) if p + r else 0.0


def score(row_ids, outputs, rows=None, hunks=None, comments=None, target: str = "sop_target") -> dict:
    if rows is None:
        rows, hunks, comments = load_labeled()
    acc = defaultdict(lambda: defaultdict(float))
    CV = defaultdict(lambda: defaultdict(Counter))  # coverage counters per (group, bucket)
    cat_tp, cat_fp, cat_fn = Counter(), Counter(), Counter()
    rev_tp, rev_fp, rev_fn = Counter(), Counter(), Counter()
    per_row = {}
    verdict_pairs = defaultdict(list)
    for rid in row_ids:
        r = rows[rid]
        o = outputs[rid]
        out, inp, tgt = o["text"], r["input"], r[target]
        for g in (r["lang"], "all"):
            A = acc[g]
            sti, tti, gold = align(inp, tgt)
            sto, tto, eng = align(inp, out)
            ed_in = edit_distance([t.key for t in sti], [t.key for t in tti])
            ed_out = edit_distance([t.key for t in tto], [t.key for t in tti])
            A["rows"] += 1
            A["ed_in"] += ed_in
            A["ed_out"] += ed_out
            A["tgt_tokens"] += len(tti)
            # edit P/R
            lab = [h for h in hunks.get(rid, []) if h["label"] in ("SOP", "MIXED")]

            def gold_rule(h):
                for x in lab:
                    if x["i1"] < max(h.i2, h.i1 + 1) and h.i1 < max(x["i2"], x["i1"] + 1):
                        return x["rule_id"]
                return _rule_for(h, sti)
            gb = {_hkey(h): ("not_error" if _qc_not_error(h) else bucket(gold_rule(h), r["lang"])) for h in gold}
            gk = {_hkey(h): h for h in gold if gb[_hkey(h)] in ("code", "llm")}   # audio flags / not-errors excluded
            excl = {k for k, b in gb.items() if b not in ("code", "llm")}
            ek = {_hkey(h): h for h in eng if _hkey(h) not in excl}
            tp = set(gk) & set(ek)
            # coverage: every SOP error fixed, or suggested / flagged at its place
            # a suggestion/flag counts by the hunks it adds on top of the engine output; gold keys are NOT excluded
            # (an audio flag that proposes exactly the reviewer's change must count as covering it)
            eng_all = {_hkey(h) for h in eng}
            sug_h = _side_hunks(inp, out, eng_all, o.get("suggestion_edits", []))
            flg_h = _side_hunks(inp, out, eng_all, o.get("audio_flags", []))
            for h in gold:
                k, b = _hkey(h), gb[_hkey(h)]
                if b == "not_error":
                    continue
                C = CV[g][b]
                C["n"] += 1
                if k in tp or (b == "audio_flag" and k in eng_all):
                    C["fixed"] += 1
                elif any(_overlap(h.i1, h.i2, x.i1, x.i2) for x in sug_h) or any(
                        _overlap(h.i1 - 1, h.i2 + 1, x.i1, x.i2) for x in flg_h):  # a flag is on the filler token
                    C["flagged"] += 1
            for kind, hs in (("sug", sug_h), ("flag", flg_h)):
                for x in hs:
                    A[kind + "_n"] += 1
                    w = 1 if kind == "flag" else 0
                    A[kind + "_hit"] += any(_overlap(h.i1 - w, h.i2 + w, x.i1, x.i2) for h in gold)
            A["tp"] += len(tp); A["fp"] += len(set(ek) - tp); A["fn"] += len(set(gk) - tp)
            if g == "all":
                def gold_cat(h):
                    for x in lab:
                        if x["i1"] < max(h.i2, h.i1 + 1) and h.i1 < max(x["i2"], x["i1"] + 1):
                            return RULE_CATEGORY.get(x["rule_id"], x["rule_id"])
                    return RULE_CATEGORY.get(_rule_for(h, sti), "OTHER")
                for k in tp:
                    cat_tp[gold_cat(gk[k])] += 1
                for k in set(gk) - tp:
                    cat_fn[gold_cat(gk[k])] += 1
                for k in set(ek) - tp:
                    cat_fp[RULE_CATEGORY.get(_rule_for(ek[k], sto), "OTHER")] += 1
            # identity
            if r["identity_set"]:
                A["id_n"] += 1
                A["id_ok"] += int(out == inp)
                A["id_ok_lenient"] += int(normalize(out, r["lang"])[0] == normalize(inp, r["lang"])[0])
            # hallucination: surviving native-content change not present in target
            ok, _ = content_ok(inp, out)
            ok_t, _ = content_ok(inp, tgt)
            if not ok and (ok_t or True):
                okk, _ = content_ok(tgt, out)
                if not okk:
                    A["content_changes"] += 1
            A["guard_reverts"] += o.get("guard_reverts", 0)
            # Pulse rates
            pw_o, pw_t = plain_words(out), plain_words(tgt)
            A["plain_ed"] += edit_distance(pw_o, pw_t); A["plain_n"] += len(pw_t)
            pw_i = plain_words(inp)
            A["plain_ed_in"] += edit_distance(pw_i, pw_t)
            mo, mt, mi = _markup([t.key for t in tto]), _markup([t.key for t in tti]), _markup([t.key for t in sti])
            A["m_ed"] += edit_distance(mo, mt); A["m_n"] += len(mt); A["m_ed_in"] += edit_distance(mi, mt)
            po, pt, pi = _punct_seq(tto), _punct_seq(tti), _punct_seq(sti)
            A["p_ed"] += edit_distance(po, pt); A["p_n"] += len(pt); A["p_ed_in"] += edit_distance(pi, pt)
            A["lint"] += len(lint(out, r["lang"]))
            A["lint_in"] += len(lint(inp, r["lang"]))
            A["cost"] += o.get("cost_usd", 0.0); A["latency"] += o.get("latency_s", 0.0)
            # verdict
            # QC: Gujarati ah/eh is not an error, so it cannot make the reference verdict minor
            gold_v = verdict_from_rules([h["rule_id"] for h in lab
                                         if bucket(h["rule_id"], r["lang"]) != "not_error"])
            verdict_pairs[g].append((gold_v, o.get("verdict", "correct"), r["verdict"]))
            if g == "all":
                # review comments: canonical category sets
                gold_c = {CANON.get(c["category"], None) for c in comments.get(rid, []) if c["class"] == "SOP"} - {None}
                eng_c = set()
                for line in o.get("review", []):
                    cat = line.split(" - ", 1)[0]
                    c2 = CANON.get(cat) or (CANON.get(classify_comment_head(line)[0]) if classify_comment_head(line) else None)
                    if c2:
                        eng_c.add(c2)
                for c in gold_c & eng_c:
                    rev_tp[c] += 1
                for c in eng_c - gold_c:
                    rev_fp[c] += 1
                for c in gold_c - eng_c:
                    rev_fn[c] += 1
                per_row[rid] = {"ed_in": ed_in, "ed_out": ed_out, "tp": len(tp), "fp": len(set(ek) - tp),
                                "fn": len(set(gk) - tp), "gold_v": gold_v, "eng_v": o.get("verdict")}

    res = {}
    for g, A in acc.items():
        P = A["tp"] / (A["tp"] + A["fp"]) if A["tp"] + A["fp"] else 1.0
        R = A["tp"] / (A["tp"] + A["fn"]) if A["tp"] + A["fn"] else 1.0
        vp = verdict_pairs[g]
        res[g] = {
            "rows": int(A["rows"]),
            "SOP_RER": 1 - A["ed_out"] / A["ed_in"] if A["ed_in"] else 0.0,
            "tokWER_in": A["ed_in"] / max(1, A["tgt_tokens"]), "tokWER_out": A["ed_out"] / max(1, A["tgt_tokens"]),
            "edit_P": P, "edit_R": R, "edit_F1": f1(P, R),
            "tp": int(A["tp"]), "fp": int(A["fp"]), "fn": int(A["fn"]),
            "identity_rate": A["id_ok"] / A["id_n"] if A["id_n"] else 1.0,
            "identity_rate_lenient": A["id_ok_lenient"] / A["id_n"] if A["id_n"] else 1.0,
            "identity_n": int(A["id_n"]),
            "guard_reverts_per100": 100 * A["guard_reverts"] / max(1, A["rows"]),
            "content_changes": int(A["content_changes"]),
            "plain_WER": A["plain_ed"] / max(1, A["plain_n"]), "plain_WER_in": A["plain_ed_in"] / max(1, A["plain_n"]),
            "mWER": A["m_ed"] / max(1, A["m_n"]), "mWER_in": A["m_ed_in"] / max(1, A["m_n"]),
            "PER": A["p_ed"] / max(1, A["p_n"]), "PER_in": A["p_ed_in"] / max(1, A["p_n"]),
            "lint_remaining": int(A["lint"]), "lint_in": int(A["lint_in"]),
            "verdict_acc_sop": sum(a == b for a, b, _ in vp) / max(1, len(vp)),
            "verdict_macroF1_sop": _macro_f1([(a, b) for a, b, _ in vp]),
            "verdict_acc_reviewer": sum(c == b for _, b, c in vp) / max(1, len(vp)),
            "verdict_macroF1_reviewer": _macro_f1([(c, b) for _, b, c in vp]),
            "cost_per_row": A["cost"] / max(1, A["rows"]), "latency_per_row": A["latency"] / max(1, A["rows"]),
        }
        cov = {}
        for b in ("code", "llm", "audio_flag"):
            C = CV[g][b]
            n = C["n"]
            cov[b] = {"n": int(n), "fixed": int(C["fixed"]), "flagged": int(C["flagged"]),
                      "missed": int(n - C["fixed"] - C["flagged"]),
                      "fix_rate": C["fixed"] / n if n else None, "coverage": (C["fixed"] + C["flagged"]) / n if n else None}
        n_sop = cov["code"]["n"] + cov["llm"]["n"]
        fx = cov["code"]["fixed"] + cov["llm"]["fixed"]; fl = cov["code"]["flagged"] + cov["llm"]["flagged"]
        cov["sop"] = {"n": n_sop, "fixed": fx, "flagged": fl, "missed": n_sop - fx - fl,
                      "fix_rate": fx / n_sop if n_sop else None, "coverage": (fx + fl) / n_sop if n_sop else None}
        cov["suggestions"] = {"n": int(A["sug_n"]), "at_an_error": int(A["sug_hit"]),
                              "precision": A["sug_hit"] / A["sug_n"] if A["sug_n"] else None}
        cov["flags"] = {"n": int(A["flag_n"]), "at_an_error": int(A["flag_hit"]),
                        "precision": A["flag_hit"] / A["flag_n"] if A["flag_n"] else None}
        res[g]["coverage"] = cov
        res[g]["SOP_coverage"] = cov["sop"]["coverage"] or 0.0
        res[g]["SOP_fix_rate"] = cov["sop"]["fix_rate"] or 0.0
    cats = sorted(set(cat_tp) | set(cat_fp) | set(cat_fn))
    res["per_category"] = {c: {"tp": cat_tp[c], "fp": cat_fp[c], "fn": cat_fn[c],
                               "P": cat_tp[c] / (cat_tp[c] + cat_fp[c]) if cat_tp[c] + cat_fp[c] else None,
                               "R": cat_tp[c] / (cat_tp[c] + cat_fn[c]) if cat_tp[c] + cat_fn[c] else None} for c in cats}
    rc = sorted(set(rev_tp) | set(rev_fp) | set(rev_fn))
    T, FP, FN = sum(rev_tp.values()), sum(rev_fp.values()), sum(rev_fn.values())
    rp, rr = (T / (T + FP) if T + FP else 1.0), (T / (T + FN) if T + FN else 1.0)
    res["review"] = {"P": rp, "R": rr, "F1": f1(rp, rr),
                     "per_category": {c: {"tp": rev_tp[c], "fp": rev_fp[c], "fn": rev_fn[c]} for c in rc}}
    res["per_row"] = per_row
    return res


def _macro_f1(pairs):
    labels = ["correct", "minor", "major"]
    fs = []
    for L in labels:
        tp = sum(1 for g, p in pairs if g == L and p == L)
        fp = sum(1 for g, p in pairs if g != L and p == L)
        fn = sum(1 for g, p in pairs if g == L and p != L)
        if tp + fp + fn == 0:
            continue
        P = tp / (tp + fp) if tp + fp else 0.0
        R = tp / (tp + fn) if tp + fn else 0.0
        fs.append(f1(P, R))
    return sum(fs) / len(fs) if fs else 0.0
