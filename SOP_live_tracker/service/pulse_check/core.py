"""Pulse LLM Check: findings -> tracker issues, corrected transcript and the reviewer-style report (doc §1a)."""
from __future__ import annotations

import hashlib
import time

from service.pulse_check import rules as R
from service.pulse_check.ruledoc import CHECK_KIND, rule_text, rules

SEV_SHORT = {"major": "M", "minor": "m", "check": "C"}
SEV_RANK = {"major": 0, "minor": 1, "check": 2}
KIND_ORDER = {"fix": 0, "suggestion": 1, "listen": 2, "flag": 3}


def severity_of(f: R.Finding) -> str:
    if f.severity:
        return f.severity
    sev = rules().get(f.rule, {}).get("severity", "minor")
    if f.kind == "fix" and sev == "check":
        return "minor"
    return "check" if f.kind == "confirm" else sev


def _overlaps(a: R.Finding, b: R.Finding) -> bool:
    if a.start is None or b.start is None:
        return False
    if a.start == a.end and b.start == b.end:
        return a.start == b.start
    if a.start == a.end:
        return b.start < a.start < b.end
    if b.start == b.end:
        return a.start < b.start < a.end
    return a.start < b.end and b.start < a.end


def resolve(findings: list[R.Finding]) -> tuple[list[R.Finding], list[R.Finding]]:
    """Keep non-overlapping fixes: Major before Minor, then the check's own priority, then text order.
    A confirm item that overlaps a kept fix of the same spot is dropped (the fix already covers it)."""
    fixes = [f for f in findings if f.kind == "fix"]
    fixes.sort(key=lambda f: (SEV_RANK[severity_of(f)], f.prio, f.start, -(f.end - f.start)))
    kept: list[R.Finding] = []
    for f in fixes:
        if any(_overlaps(f, k) for k in kept) or any(f.start == k.start == f.end == k.end for k in kept):
            continue
        if any((k.start == k.end == f.start == f.end) for k in kept):
            continue
        kept.append(f)
    confirms = []
    seen = set()
    for f in findings:
        if f.kind != "confirm":
            continue
        key = (f.rule, f.qs, f.qe)
        if key in seen:
            continue
        if f.start is not None and any(_overlaps(f, k) and f.rule == k.rule for k in kept):
            continue
        seen.add(key)
        confirms.append(f)
    return kept, confirms


def apply(text: str, fixes: list[R.Finding]) -> str:
    out = text
    for f in sorted(fixes, key=lambda f: (f.start, f.end), reverse=True):
        out = out[:f.start] + f.rep + out[f.end:]
    return out


def _iid(kind: str, rule: str, a, b, r) -> str:
    return hashlib.sha1(f"pc|{kind}|{rule}|{a}|{b}|{r}".encode()).hexdigest()[:12]


def to_issue(text: str, f: R.Finding, source: str = "code") -> dict:
    sev = severity_of(f)
    kind = "fix" if f.kind == "fix" else CHECK_KIND.get(f.rule, "suggestion")
    qs = f.qs if f.qs is not None else f.start
    qe = f.qe if f.qe is not None else f.end
    if f.start is not None and qs is not None:
        qs, qe = min(qs, f.start), max(qe, f.end)
    if qs is not None and qe is not None:
        lim = f.end if f.start is not None else qs + 1
        while qe > lim and text[qe - 1] in ".,?!:;":       # quote without trailing punctuation the change does not touch
            qe -= 1
    before = text[qs:qe] if qs is not None else None
    after = None
    if f.rep is not None and f.start is not None and qs is not None:
        after = text[qs:f.start] + f.rep + text[f.end:qe]
    cat = f.extra.get("category") or rules().get(f.rule, {}).get("category", "Other")
    rid = _iid(kind, f.rule, f.start if f.start is not None else qs, f.end if f.end is not None else qe, f.rep)
    return {"id": rid, "kind": kind, "severity": sev, "sv": SEV_SHORT[sev], "category": cat, "rule_id": f.rule,
            "message": f.msg, "start": f.start if f.rep is not None else None,
            "end": f.end if f.rep is not None else None, "replacement": f.rep,
            "original": text[f.start:f.end] if f.start is not None else None,
            "highlight_start": qs, "highlight_end": qe, "source": source,
            "before_text": before, "after_text": after, "rule_text": rule_text(f.rule)}


def build(text: str, findings: list[R.Finding], source_of=None) -> dict:
    fixes, confirms = resolve(findings)
    corrected = apply(text, fixes)
    issues = [to_issue(text, f, (source_of or {}).get(id(f), "code")) for f in fixes + confirms]
    issues.sort(key=lambda x: (x["highlight_start"] if x["highlight_start"] is not None else 10 ** 9,
                               KIND_ORDER[x["kind"]], x["id"]))
    sevs = {x["severity"] for x in issues if x["kind"] == "fix"}
    verdict = "major" if "major" in sevs else "minor" if sevs else "correct"
    return {"text": corrected, "issues": issues, "verdict": verdict, "consistent": True,
            "review_text": render(issues, corrected, text)}


def render(issues: list[dict], corrected: str, original: str) -> str:
    """The reply format of the ruleset document, section 1a."""
    fixes = [x for x in issues if x["kind"] == "fix"]
    checks = [x for x in issues if x["kind"] != "fix"]
    if not fixes and not checks:
        return "✅ No issues found."

    def line(n, x, sev):
        q = f"“{x['before_text']}”" if x.get("before_text") else ""
        if x["kind"] == "fix":
            arrow = f" → “{x['after_text']}”" if x.get("after_text") else (" → remove" if x.get("replacement") == "" else "")
            return f"{n}. [{sev} · {x['category']}] {q}{arrow} – {x['message']}"
        return f"{n}. [Check · {x['category']}] {q}{' – ' if q else ''}{x['message']}"

    parts = []
    if fixes:
        parts.append(f"Fix ({len(fixes)}):")
        parts += [line(i + 1, x, x["severity"].capitalize()) for i, x in enumerate(fixes)]
    if checks:
        if parts:
            parts.append("")
        parts.append(f"Please confirm ({len(checks)}):")
        parts += [line(i + 1, x, "Check") for i, x in enumerate(checks)]
    if fixes:
        parts += ["", "Corrected transcript:", corrected]
    return "\n".join(parts)


def code_check(text: str, lang: str) -> dict:
    t0 = time.time()
    findings = R.run_all(text, lang)
    out = build(text, findings)
    out["code_ms"] = round(1000 * (time.time() - t0), 1)
    return out


def full_check(text: str, lang: str, llm, role: str = "gemini", tag: str = "") -> dict:
    """Code tier + LLM tier (guarded). On an LLM error the code-tier result is returned with the error."""
    from service.pulse_check import llm_check

    t0 = time.time()
    code_findings = R.run_all(text, lang)
    code = build(text, code_findings)
    res = llm_check.run(llm, role, text, lang, code_findings, code["issues"], tag=tag)
    src = {id(f): "llm" for f in res["findings"]}
    out = build(text, code_findings + res["findings"], src)
    out["llm"] = {"cost_usd": round(res["cost"], 5), "latency_s": round(res["latency_s"], 2), "cached": res.get("cached"),
                  "added": len(res["findings"]), "rejected": res["rejected"], "error": res["error"]}
    out["full_s"] = round(time.time() - t0, 2)
    return out
