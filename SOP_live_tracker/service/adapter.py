"""Turn the engine's output into issues anchored on the annotator's ORIGINAL text.

The engine applies its fixes one after another, so its edit positions refer to intermediate texts. The
annotator needs independent issues they can accept or reject one by one. So:

* fixes      = the differences between the original text and the engine's corrected text (token diff,
               trimmed to the smallest change). Applying every fix to the original gives exactly the
               engine's corrected text (checked on every result). Each fix is labelled with the engine
               rule that made it.
* suggestions, listen flags (audio) and drug flags are located in the original text by their `before`
  string, nearest to the engine's position hint. If one can no longer be located (the text around it was
  changed by a fix) it is still shown, but without an automatic replacement.

Issue spans use Python string indices (Unicode code points) on the original text: start/end is the span
the replacement replaces (start == end means an insertion); highlight_start/highlight_end is the
(whole-word) span to underline.
"""
from __future__ import annotations

import hashlib
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache

from service.settings import ENGINE_DIR

if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from engine.categories import RULE_CATEGORY  # noqa: E402
from engine.stages import rulebook  # noqa: E402

TOK = re.compile(r"\s+|[^\s]+")
SEV_SHORT = {"major": "M", "minor": "m", "check": "C"}
KIND_ORDER = {"fix": 0, "suggestion": 1, "listen": 2, "flag": 3}
LLM_STAGES = {"gemini", "gpt", "judge", "judge_reapply"}


@lru_cache(maxsize=1)
def _statements() -> dict[str, str]:
    out = {}
    for r in rulebook():
        s = " ".join(str(r.get("statement", "")).split())
        if len(s) > 240:
            cut = s.rfind(". ", 0, 240)
            s = s[:cut + 1] if cut > 80 else s[:237] + "…"
        out[r["id"]] = s
    return out


@lru_cache(maxsize=1)
def _severity_by_category() -> dict[str, str]:
    import yaml

    d = yaml.safe_load(open(ENGINE_DIR / "rules/severity.yaml"))
    return {k: v.get("severity", "minor") for k, v in d.get("categories", {}).items()}


def category_of(rule_id: str) -> str:
    c = RULE_CATEGORY.get(rule_id or "", "") or "Other"
    return c[:1].upper() + c[1:]


def _is_mark(ch: str) -> bool:
    return unicodedata.category(ch).startswith("M") or ch in "‌‍"


def _safe_cut(s: str, k: int) -> bool:
    """A cut at index k does not split a grapheme (no combining mark / joiner on either side)."""
    return not ((k < len(s) and _is_mark(s[k])) or (0 < k <= len(s) and _is_mark(s[k - 1])))


def _trim(o: str, n: str) -> tuple[int, int]:
    """Length of the common prefix and suffix of o and n, never splitting a grapheme."""
    p = 0
    while p < len(o) and p < len(n) and o[p] == n[p]:
        p += 1
    while p > 0 and not (_safe_cut(o, p) and _safe_cut(n, p)):
        p -= 1
    s = 0
    while s < len(o) - p and s < len(n) - p and o[len(o) - 1 - s] == n[len(n) - 1 - s]:
        s += 1
    while s > 0 and not (_safe_cut(o, len(o) - s) and _safe_cut(n, len(n) - s)):
        s -= 1
    return p, s


def diff_hunks(orig: str, final: str) -> list[dict]:
    """Token-level differences between orig and final, each trimmed to the minimal character change."""
    A = [(m.start(), m.group()) for m in TOK.finditer(orig)]
    B = [(m.start(), m.group()) for m in TOK.finditer(final)]
    sm = SequenceMatcher(None, [t for _, t in A], [t for _, t in B], autojunk=False)

    def span(toks, i1, i2, text):
        if i1 < i2:
            return toks[i1][0], toks[i2 - 1][0] + len(toks[i2 - 1][1])
        pos = toks[i1][0] if i1 < len(toks) else len(text)
        return pos, pos

    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        ha, hb = span(A, i1, i2, orig)
        fa, fb = span(B, j1, j2, final)
        o, n = orig[ha:hb], final[fa:fb]
        p, s = _trim(o, n)
        out.append({"start": ha + p, "end": hb - s, "replacement": n[p:len(n) - s],
                    "highlight_start": ha, "highlight_end": hb, "f_start": fa, "f_end": fb,
                    "orig_seg": o, "final_seg": n})
    return out


def _pos_mapper(hunks: list[dict], orig_len: int, final_len: int):
    """final-text index -> original-text index (inside a changed hunk: its start or end)."""
    def m(fpos: int, end: bool = False) -> int:
        shift = 0
        for h in hunks:
            if fpos < h["f_start"] or (fpos == h["f_start"] and not end):
                break
            if fpos <= h["f_end"]:
                return h["highlight_end"] if end else h["highlight_start"]
            shift = h["highlight_end"] - h["f_end"]
        return max(0, min(orig_len, fpos + shift))
    return m


def _word_bounded(text: str, i: int, n: int) -> bool:
    before_ok = i == 0 or not (text[i - 1].isalnum() or _is_mark(text[i - 1])) or not (text[i].isalnum())
    j = i + n
    after_ok = j >= len(text) or not (text[j].isalnum() or _is_mark(text[j])) or not (text[j - 1].isalnum() or _is_mark(text[j - 1]))
    return before_ok and after_ok


def find_near(hay: str, needle: str, pos: int | None) -> int | None:
    if not needle:
        return None
    hits, i = [], hay.find(needle)
    while i != -1:
        hits.append(i)
        i = hay.find(needle, i + 1)
    if not hits:
        return None
    bounded = [h for h in hits if _word_bounded(hay, h, len(needle))] or hits
    p = pos if isinstance(pos, int) else 0
    return min(bounded, key=lambda h: (abs(h - p), h))


def _core(before: str, after: str) -> tuple[str, str]:
    p, s = _trim(before, after)
    return before[p:len(before) - s], after[p:len(after) - s]


def _attribute(h: dict, orig: str, final: str, edits: list[dict]) -> dict | None:
    """Which engine edit produced this hunk? Best content match around the hunk."""
    ocx = orig[max(0, h["highlight_start"] - 40):h["highlight_end"] + 40]
    fcx = final[max(0, h["f_start"] - 40):h["f_end"] + 40]
    hb, ha = h["orig_seg"][h["start"] - h["highlight_start"]:len(h["orig_seg"]) - (h["highlight_end"] - h["end"])], h["replacement"]
    best, best_score = None, 0
    for i, e in enumerate(edits):
        b, a = e.get("before") or "", e.get("after") or ""
        if b == a:
            continue
        cb, ca = _core(b, a)
        score = 0
        if a and a in fcx:
            score += 2
        if b and b in ocx:
            score += 2
        if (ca == ha and cb == hb):
            score += 4
        elif (ca and ca in h["final_seg"]) or (ha and ha in a) or (cb and cb in h["orig_seg"]) or (hb and hb in b):
            score += 2
        if a and a in fcx and (ha in a or ca in h["final_seg"]):
            score += 1
        i_b = find_near(orig, b, h["highlight_start"]) if b else None   # the edit's own span covers this hunk
        if i_b is not None and i_b <= h["start"] and i_b + len(b) >= h["end"]:
            score += 3
        i_a = find_near(final, a, h["f_start"]) if a else None
        if i_a is not None and i_a <= h["f_start"] + (h["start"] - h["highlight_start"]) and i_a + len(a) >= h["f_end"] - (h["highlight_end"] - h["end"]):
            score += 3
        if score > best_score or (score == best_score and score and i > (best or (-1, None))[0]):
            best, best_score = (i, e), score
    return best[1] if best and best_score >= 3 else None


def _fallback_rule(o: str, n: str) -> str:
    if o.strip() == n.strip() or "".join(o.split()) == "".join(n.split()):
        return "WS_DOUBLE_SPACE" if len(o) > len(n) else "WS_SPACE_AFTER_PUNCT"
    if o.casefold() == n.casefold():
        return "SENT_START_CAP"
    return ""


def _iid(kind: str, rule: str, a: int, b: int, r: str | None) -> str:
    return hashlib.sha1(f"{kind}|{rule}|{a}|{b}|{r}".encode()).hexdigest()[:12]


def _source(e: dict) -> str:
    st = str(e.get("stage") or "")
    return "llm" if st in LLM_STAGES or "judge" in str(e.get("reason") or "") else "code"


def apply_decisions(text: str, issues: list[dict], accepted: set[str]) -> tuple[str, list[str], list[str]]:
    """Apply the accepted issues to the ORIGINAL text. Right to left; an accepted issue that overlaps one
    already applied is skipped (same rule as the reference UI). Returns (final_text, applied_ids, skipped_ids)."""
    acc = [x for x in issues if x["id"] in accepted and x.get("replacement") is not None and x.get("start") is not None]
    acc.sort(key=lambda x: (-x["start"], -x["end"]))
    out, lo, applied, skipped = text, float("inf"), [], []
    for x in acc:
        if (x["end"] > lo and x["start"] != x["end"]) or x["start"] > lo:
            skipped.append(x["id"])
            continue
        out = out[:x["start"]] + x["replacement"] + out[x["end"]:]
        lo = x["start"]
        applied.append(x["id"])
    return out, applied, skipped


def build_issues(orig: str, eng: dict) -> tuple[list[dict], bool]:
    """eng = engine.pipeline.process(...) output. Returns (issues, consistent)."""
    final = eng.get("text", orig)
    sev_cat = _severity_by_category()
    stm = _statements()
    edits = list(eng.get("edits") or [])
    hunks = diff_hunks(orig, final)
    issues: list[dict] = []
    seen = set()

    def add(kind, rule, a, b, r, ha, hb, message, severity, source, reason=None, before_text=None, after_text=None):
        key = (a, b, r) if r is not None else (kind, rule, ha, hb)
        if key in seen:
            return
        seen.add(key)
        issues.append({"id": _iid(kind, rule, a if a is not None else ha, b if b is not None else hb, r),
                       "kind": kind, "severity": severity, "sv": SEV_SHORT[severity],
                       "category": category_of(rule), "rule_id": rule or None, "message": message,
                       "start": a, "end": b, "replacement": r,
                       "original": orig[a:b] if a is not None else None,
                       "highlight_start": ha, "highlight_end": hb, "source": source,
                       # whole-word view of the change, for display ("motion" -> "Motion")
                       "before_text": before_text if before_text is not None else (orig[ha:hb] if ha is not None and hb is not None else None),
                       "after_text": after_text if after_text is not None else (
                           orig[ha:a] + r + orig[b:hb] if r is not None and ha is not None and hb is not None and ha <= a <= b <= hb else None),
                       "rule_text": stm.get(rule) if rule else None,
                       **({"reason": reason} if reason else {})})

    # 1. fixes: everything the engine changed
    for h in hunks:
        e = _attribute(h, orig, final, edits)
        rule = (e or {}).get("rule_id") or _fallback_rule(h["orig_seg"], h["final_seg"])
        sev = sev_cat.get(RULE_CATEGORY.get(rule, ""), "minor")
        sev = sev if sev in ("major", "minor") else "minor"
        reason = (e or {}).get("reason")
        reason = reason if reason and reason != "deterministic" else None
        add("fix", rule, h["start"], h["end"], h["replacement"], h["highlight_start"], h["highlight_end"],
            reason or stm.get(rule, "Formatting fix required by the SOP."), sev, _source(e or {}), reason,
            before_text=h["orig_seg"], after_text=h["final_seg"])
    consistent = apply_decisions(orig, issues, {x["id"] for x in issues})[0] == final
    fmap = _pos_mapper(hunks, len(orig), len(final))

    def locate(e: dict):
        """-> (start, end, replacement, hl_start, hl_end) on orig; replacement None if not applicable."""
        b, a, pos = e.get("before") or "", e.get("after"), e.get("char_start")
        i = find_near(orig, b, pos)
        if i is not None:
            if a is None or a == b:
                return i, i + len(b), None, i, i + len(b)
            p, s = _trim(b, a)
            return i + p, i + len(b) - s, a[p:len(a) - s], i, i + len(b)
        j = find_near(final, b, pos)
        if j is not None:
            hs, he = fmap(j), fmap(j + len(b), end=True)
            if a is not None and a != b:
                # the change itself may sit in text no fix touched: then it maps back exactly
                p, s = _trim(b, a)
                cs, ce = j + p, j + len(b) - s
                if all(ce <= h["f_start"] or cs >= h["f_end"] for h in hunks):
                    oa, ob = exact(cs), exact(ce)
                    if oa is not None and ob is not None and orig[oa:ob] == final[cs:ce]:
                        return oa, ob, a[p:len(a) - s], hs, max(hs, he)
            return None, None, None, hs, max(hs, he)
        return None, None, None, None, None

    def exact(fpos: int) -> int | None:
        """final index -> original index, or None if it falls strictly inside a changed hunk."""
        shift = 0
        for h in hunks:
            if fpos <= h["f_start"]:
                break
            if fpos < h["f_end"]:
                return None
            shift = h["highlight_end"] - h["f_end"]
        return fpos + shift

    # 2. suggestions (detected, not applied)
    for e in eng.get("suggestion_edits") or []:
        if (e.get("before") or "") == (e.get("after") or ""):
            continue
        rule = e.get("rule_id", "")
        a, b, r, hs, he = locate(e)
        msg = e.get("reason") or stm.get(rule, "")
        if r is None and e.get("after"):
            msg = f"{msg} (suggested: “{e.get('before')}” → “{e.get('after')}”)"
        sev = e.get("severity") if e.get("severity") in ("major", "minor") else "minor"
        add("suggestion", rule, a, b, r, hs, he, msg, sev, _source(e))

    # 3. listen flags: the fix depends on the audio
    for e in eng.get("audio_flags") or []:
        rule = e.get("rule_id", "")
        a, b, r, hs, he = locate(e)
        msg = "Listen: " + (e.get("reason") or stm.get(rule, "check against the audio"))
        if r is None and e.get("after") and e.get("after") != e.get("before"):
            msg += f" (suggested: “{e.get('before')}” → “{e.get('after')}”)"
        add("listen", rule, a, b, r, hs, he, msg, "check", _source(e))

    # 4. drug-name flags: verify the spelling
    for f in eng.get("flags") or []:
        d = f.get("drug") or f.get("span") or ""
        if not d:
            continue
        i = find_near(orig, d, None)
        msg = f"Check the spelling of “{d}” on 1mg / Apollo / Netmeds" + (f" – {f['reason']}" if f.get("reason") else "")
        add("flag", "DRUG_SPELLING", None, None, None, i, None if i is None else i + len(d), msg, "check", "llm")

    issues.sort(key=lambda x: (x["highlight_start"] if x["highlight_start"] is not None else 10**9,
                               KIND_ORDER[x["kind"]], x["id"]))
    return issues, consistent
