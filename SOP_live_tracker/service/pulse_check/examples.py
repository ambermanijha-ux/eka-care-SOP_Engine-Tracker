"""The worked examples of the ruleset document (section 9), parsed into test cases."""
from __future__ import annotations

import re

from service.pulse_check.ruledoc import doc_text

ITEM = re.compile(r"^\d+\. \[(Major|Minor|Check) · ([^\]]+)\] (.*)$")


def examples() -> list[dict]:
    t = doc_text()
    sec = t[t.index("## 9. Worked examples"):]
    out = []
    for m in re.finditer(r"\*\*Example (\d+) – ([^\n]+?)\*\*\nInput: `([^\n]*)`[^\n]*\n```\n(.*?)\n```", sec, re.S):
        n, title, inp, body = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        inp = inp.replace("␣", " ")
        fixes, checks, corrected, mode = [], [], None, None
        lines = body.split("\n")
        for i, ln in enumerate(lines):
            if ln.startswith("Fix ("):
                mode = "fix"
            elif ln.startswith("Please confirm ("):
                mode = "check"
            elif ln.startswith("Corrected transcript:"):
                corrected = lines[i + 1].replace("␣", " ")
                break
            else:
                it = ITEM.match(ln)
                if it:
                    sev, cat, rest = it.groups()
                    q = re.match(r"\"(.*?)\"(?: \(second\))? (?:→ \"(.*?)\"|→ remove)?", rest)
                    item = {"severity": sev, "category": cat, "before": q.group(1).replace("␣", " ") if q else None,
                            "after": (q.group(2) or "").replace("␣", " ") if q else None}
                    (fixes if mode == "fix" else checks).append(item)
        out.append({"n": n, "title": title.strip(), "input": inp, "fixes": fixes, "checks": checks,
                    "corrected": corrected if fixes else inp, "no_issues": "No issues found" in body})
    return out
