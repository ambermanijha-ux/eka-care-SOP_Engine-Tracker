"""LLM tier of the Pulse LLM Check: the ruleset document is the system prompt; the reply is JSON; every LLM fix
passes code guards before it can reach the corrected transcript.

Guards (an LLM fix that fails one is dropped, never applied):
  1. the rule id exists in the document; a Check rule can only be a confirm item;
  2. `before` occurs in the transcript (exactly);
  3. the spoken content is unchanged: after removing case, punctuation, spacing, the { } side, tags and
     filler spelling, and reading numbers by value, before and after must be identical. Exceptions are the
     script rules (W7 / W8: native-script words may become Latin letters) and the spelling rules (S1-S3, S7:
     a Latin word may become a similar Latin word);
  4. the change has the shape of its rule (shape_ok): capitalisation rules only change case in their direction,
     W7/W8 only turn native script into Latin letters, W4 needs an English-letter name, no rule may move
     native-script words into or out of a [ ]{ } pair;
  5. it does not overlap an issue the code tier already reported (the code tier wins).
Confirm items are kept only if their quote is found, and never for native-script spelling variants (doc §7).
"""
from __future__ import annotations

import json
import re

from rapidfuzz import fuzz

from service.pulse_check import lexicon as L
from service.pulse_check import rules as R
from service.pulse_check.numbers import ALL_NUMBER_WORDS, to_digits
from service.pulse_check.ruledoc import doc_hash, doc_text, rules

PROMPT_VERSION_BASE = "pulse_llm_check_v1"
LANG_NAME = {"gu": "Gujarati", "te": "Telugu"}

API_CONTRACT = """

---

## 10. Output for this API (replaces the text format of section 1a)

You are called by software, not by a person. Check the transcript against sections 2–8 exactly as described,
then return ONLY one JSON object:

{"fix": [{"rule": "<rule id, e.g. P1>", "before": "<exact text copied from the transcript>",
          "after": "<the same text with only this fix applied>", "why": "<short reason>"}],
 "confirm": [{"rule": "<rule id>", "quote": "<exact text copied from the transcript>",
              "suggestion": "<the text as it would read if confirmed, or empty>", "why": "<short question>"}]}

- "fix" = Major/Minor items; "confirm" = Check items. Use the rule ids of the tables (C1…C12, P1…P8, S1…S7,
  D1…D18, F1…F5, W1…W8, T1, T2).
- "before" and "quote" must be copied character for character from the transcript, long enough to be unique
  (add a neighbouring word if needed), and as short as possible otherwise. One item per change.
- Never change, add, drop or translate a spoken word, except where a rule says so (W7, W8, F1, spelling rules).
- The code checker has already reported the items listed under "Already reported". Do not repeat them; report
  only what it missed. If nothing is missing, return {"fix": [], "confirm": []}.
"""

_PUNCT = re.compile(r"[.,?!;:\"'“”‘’()\-–—]")


def system_prompt() -> str:
    return doc_text() + API_CONTRACT


def prompt_version() -> str:
    return f"{PROMPT_VERSION_BASE}_{doc_hash()}"


def user_message(text: str, lang: str, code_issues: list[dict]) -> str:
    rep = [f"- [{x['rule_id']}] “{x.get('before_text') or ''}”" + (f" → “{x['after_text']}”" if x.get("after_text") else "")
           for x in code_issues]
    return (f"Language: {LANG_NAME.get(lang, lang)}\nTranscript:\n<<<{text}>>>\n\nAlready reported:\n"
            + ("\n".join(rep) if rep else "- (nothing)"))


# ------------------------------------------------------------------ guards
def _proj(s: str) -> list[str]:
    s = re.sub(r"\{[^{}]*\}", " ", s)
    s = re.sub(r"<[^<>]*>|\(\s*is\s*\)", " ", s, flags=re.I)
    s = s.replace("[", " ").replace("]", " ")
    s = _PUNCT.sub(" ", s)
    toks = [t.casefold() for t in s.split()]
    out: list[str] = []
    i = 0
    while i < len(toks):                                 # numbers by value: "5" == "five"
        j = i
        while j < len(toks) and toks[j] in ALL_NUMBER_WORDS:
            j += 1
        if j > i:
            d = to_digits(toks[i:j])
            out.append(d if d is not None else " ".join(toks[i:j]))
            i = j
            continue
        t = toks[i]
        if t in L.ALL_FILLERS or t in L.NATIVE_FILLERS:
            t = "§"
        out.append(t)
        i += 1
    return out


def spoken_same(before: str, after: str) -> bool:
    a, b = _proj(before), _proj(after)
    return a == b or "".join(a) == "".join(b)            # joins / splits change only spacing


def _script_change_ok(before: str, after: str) -> bool:
    """W7/W8: native-script words written in Latin letters (a transliteration, never a translation): every
    changed block must be native in `before`, Latin (+ the same native suffix) in `after`, and sound the same."""
    from difflib import SequenceMatcher

    from engine.shapes import sounds_same

    a, b = _proj(before), _proj(after)
    ops = [o for o in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if not ops:
        return True
    for tag, i1, i2, j1, j2 in ops:
        x, y = "".join(a[i1:i2]), "".join(b[j1:j2])
        if tag != "replace" or not x or not y or re.search(r"[A-Za-z]", x):
            return False
        m = re.fullmatch(r"([a-z']+)([\u0A80-\u0AFF\u0C00-\u0C7F\u200c\u200d]*)", y)
        if not m:
            return False
        lat, suf = m.groups()
        stem = x[:len(x) - len(suf)] if suf and x.endswith(suf) else (x if not suf else None)
        if stem is None or not sounds_same(stem, lat):
            return False
    return True


def _spelling_change_ok(before: str, after: str) -> bool:
    """S1-S3/S7: a Latin word respelt (similar, at least 4 letters), or split/joined ('atleast' -> 'at least')."""
    a, b = _proj(before), _proj(after)
    if "".join(a) == "".join(b):
        return True
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y:
            continue
        if not re.fullmatch(r"[a-z']{4,}", x) or not re.fullmatch(r"[a-z']{4,}", y) or fuzz.ratio(x, y) < 75:
            return False
    return True


_NATIVE = re.compile(r"[\u0A80-\u0AFF\u0C00-\u0C7F]")
_UPPER_ONLY = {"C1", "C2", "C3", "C4", "C5", "C6", "C11", "C12"}      # capitalise rules
_LOWER_ONLY = {"C8", "C9", "C10", "F2"}                                # lowercase rules


def _in_pairs_native(s: str) -> str:
    return "".join(_NATIVE.findall("".join(re.findall(r"\[[^\[\]]*\]|\{[^{}]*\}", s))))


def shape_ok(rule: str, before: str, after: str) -> str | None:
    """Each rule may only make its own kind of change. Returns the reason for a rejection, or None."""
    if _in_pairs_native(before) != _in_pairs_native(after):
        return "moves native-script words into or out of a [ ]{ } pair"
    if rule in _UPPER_ONLY or rule in _LOWER_ONLY:
        if before.casefold() != after.casefold():
            return "a capitalisation rule may only change letter case"
        changed = [(x, y) for x, y in zip(before, after) if x != y]
        if rule in _UPPER_ONLY and any(y != x.upper() for x, y in changed):
            return f"{rule} only capitalises"
        if rule in _LOWER_ONLY and any(y != x.lower() for x, y in changed):
            return f"{rule} only lowercases"
    if rule in ("W7", "W8") and len(_NATIVE.findall(after)) >= len(_NATIVE.findall(before)):
        return "W7/W8 only rewrite native-script words in English letters"
    if rule == "W4" and not re.search(r"[A-Za-z]\s+(?:" + "|".join(L.GU_HONORIFICS) + r")", before):
        return "W4 joins an English-letter name and an honorific only"
    if rule in ("W3", "W5") and not re.search(r"[A-Za-z}\]]\s*[\u0A80-\u0AFF\u0C00-\u0C7F]", before + after):
        return "W3/W5 concern a suffix after an English word"
    return None


def guard_fix(text: str, item: dict) -> tuple[R.Finding | None, str]:
    rule = str(item.get("rule", "")).strip().upper()
    meta = rules().get(rule)
    if not meta:
        return None, "unknown rule"
    if meta["severity"] == "check":                     # a Check rule is never applied: ask instead
        return guard_confirm(text, {"rule": rule, "quote": item.get("before"), "suggestion": item.get("after"),
                                    "why": item.get("why")})
    before, after = item.get("before"), item.get("after")
    if not isinstance(before, str) or not isinstance(after, str) or not before or before == after:
        return None, "empty or no-op"
    i = text.find(before)
    if i < 0:
        return None, "before not in transcript"
    if rule in ("W7", "W8"):
        ok = spoken_same(before, after) or _script_change_ok(before, after)
    elif rule in ("S1", "S2", "S3", "S7"):
        ok = spoken_same(before, after) or _spelling_change_ok(before, after)
    else:
        ok = spoken_same(before, after)
    if not ok:
        return None, "would change spoken words"
    bad = shape_ok(rule, before, after)
    if bad:
        return None, bad
    # trim to the minimal change
    p = 0
    while p < min(len(before), len(after)) and before[p] == after[p]:
        p += 1
    s = 0
    while s < min(len(before), len(after)) - p and before[-1 - s] == after[-1 - s]:
        s += 1
    kind = "confirm" if meta["severity"] == "check" else "fix"
    return R.Finding(rule, kind, i + p, i + len(before) - s, after[p:len(after) - s], i, i + len(before),
                     str(item.get("why") or meta["title"]).strip()), "ok"


def guard_confirm(text: str, item: dict) -> tuple[R.Finding | None, str]:
    rule = str(item.get("rule", "")).strip().upper()
    if rule not in rules():
        return None, "unknown rule"
    quote = item.get("quote") or item.get("before")
    if not isinstance(quote, str) or not quote.strip():
        return None, "no quote"
    i = text.find(quote)
    if i < 0:
        return None, "quote not in transcript"
    sug = item.get("suggestion") or item.get("after") or ""
    if sug and sug != quote:
        nat_only = lambda s: not re.search(r"[A-Za-z\d\[\]{}<>]", s)      # noqa: E731
        if nat_only(quote) and nat_only(sug) and rule not in ("F1", "F4"):
            return None, "native-script variant (do-not-flag list)"
    rep = sug if sug and sug != quote and isinstance(sug, str) else None
    if rep is not None and rule not in ("W7", "W8", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "F1", "F4") \
            and not spoken_same(quote, rep):
        rep = None                                            # keep the question, drop a replacement that changes words
    return R.Finding(rule, "confirm", i if rep is not None else None, i + len(quote) if rep is not None else None,
                     rep, i, i + len(quote), str(item.get("why") or rules()[rule]["title"]).strip()), "ok"


def run(llm, role: str, text: str, lang: str, code_findings: list[R.Finding], code_issues: list[dict],
        tag: str = "") -> dict:
    """-> {"findings": [...], "rejected": [(item, reason)], "cost": float, "latency_s": float, "error": str|None}"""
    msgs = [{"role": "system", "content": system_prompt()},
            {"role": "user", "content": user_message(text, lang, code_issues)}]
    r = llm.chat_json(role, msgs, prompt_version(), tag=tag, max_tokens=8000)
    out = {"findings": [], "rejected": [], "cost": r.get("cost", 0.0), "latency_s": r.get("latency_s") or 0.0,
           "error": r.get("error"), "cached": r.get("cached", False)}
    js = r.get("json")
    if not isinstance(js, dict):
        out["error"] = out["error"] or "no JSON from the model"
        return out
    code_spans = [(f.start, f.end) if f.start is not None else (f.qs, f.qe) for f in code_findings]

    def clashes(f: R.Finding) -> bool:
        a, b = (f.start, f.end) if f.start is not None else (f.qs, f.qe)
        for s, e in code_spans:
            if s is None:
                continue
            if (a < e and s < b) or a == s or (a == b and s < a < e) or (s == e and a < s < b):
                return True
        return False
    for item in js.get("fix") or []:
        if not isinstance(item, dict):
            continue
        f, why = guard_fix(text, item)
        if f is None or clashes(f):
            out["rejected"].append({"item": item, "reason": why if f is None else "overlaps a code-tier issue"})
            continue
        out["findings"].append(f)
    for item in js.get("confirm") or []:
        if not isinstance(item, dict):
            continue
        f, why = guard_confirm(text, item)
        if f is None or clashes(f):
            out["rejected"].append({"item": item, "reason": why if f is None else "overlaps a code-tier issue"})
            continue
        out["findings"].append(f)
    return out


def dumps_rejected(rej: list[dict]) -> str:
    return json.dumps(rej, ensure_ascii=False)[:2000]
