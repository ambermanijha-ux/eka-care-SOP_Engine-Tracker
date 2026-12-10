"""Pulse LLM Check ruleset (Pulse_LLM_Check.md): the document's 39 worked examples, guards, output format.
No network: the LLM tier is exercised with a fake client."""
import collections
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME), str(HOME / "sop_engine")]

import pytest  # noqa: E402

from service.pulse_check import code_check, full_check  # noqa: E402
from service.pulse_check.examples import examples  # noqa: E402
from service.pulse_check.llm_check import guard_confirm, guard_fix  # noqa: E402
from service.pulse_check.ruledoc import DOC_PATH, rules  # noqa: E402

EXAMPLES = examples()
NEEDS_LLM = {35: "a person's name in native script (રમેશ → Ramesh) needs the LLM tier"}


def _lang(t):
    return "te" if any("ఀ" <= c <= "౿" for c in t) else "gu"


def test_document_parsed():
    assert len(EXAMPLES) == 39
    assert len(rules()) >= 60 and rules()["P1"]["severity"] == "minor" and rules()["D1"]["severity"] == "major"
    src = HOME / "example_shot_learning_examples" / "Pulse LLM Check.md"
    if src.exists():   # the packaged copy must be the client's current document
        assert src.read_text(encoding="utf-8") == DOC_PATH.read_text(encoding="utf-8")


@pytest.mark.parametrize("ex", EXAMPLES, ids=[f"ex{e['n']}" for e in EXAMPLES])
def test_worked_example(ex):
    if ex["n"] in NEEDS_LLM:
        pytest.skip(NEEDS_LLM[ex["n"]])
    r = code_check(ex["input"], _lang(ex["input"]))
    fixes = [x for x in r["issues"] if x["kind"] == "fix"]
    checks = [x for x in r["issues"] if x["kind"] != "fix"]
    assert r["text"] == ex["corrected"]
    assert len(fixes) == len(ex["fixes"]) and len(checks) == len(ex["checks"])
    assert collections.Counter(x["severity"] for x in fixes) == collections.Counter(x["severity"].lower() for x in ex["fixes"])
    assert collections.Counter(x["category"] for x in fixes) == collections.Counter(x["category"] for x in ex["fixes"])
    if ex["no_issues"]:
        assert r["review_text"] == "✅ No issues found."


@pytest.mark.parametrize("ex", EXAMPLES, ids=[f"ex{e['n']}" for e in EXAMPLES])
def test_idempotent(ex):
    """The corrected transcript must not trigger new fixes."""
    r = code_check(ex["input"], _lang(ex["input"]))
    again = code_check(r["text"], _lang(ex["input"]))
    assert [x for x in again["issues"] if x["kind"] == "fix"] == []


def test_report_format():
    r = code_check("Okay. uh running વધારે કરતો હતો.", "gu")
    assert r["review_text"].splitlines()[:2] == ["Fix (1):", "1. [Minor · Filler punctuation] “uh running” → “uh, running” – "
                                                 "a filler with no punctuation gets a comma."]
    assert r["review_text"].endswith("Corrected transcript:\nOkay. uh, running વધારે કરતો હતો.")
    r = code_check("હા, okay. તમે sir મારું examination કરો છો", "gu")
    assert r["review_text"].startswith("Please confirm (1):") and "Corrected transcript" not in r["review_text"]


def test_do_not_flag_list():
    for t, lang in [("તમારો mobile number nine eight two four eight double five four three three છે.", "gu"),
                    ("hmm. બરાબર છે, uh, બે દિવસથી દુખે છે.", "gu"),
                    ("Rameshભાઈ ને Shobhnaબેન આવ્યા. બે થી ત્રણ દિવસ.", "gu"),
                    ("[B P]{BP} [one forty by ninety]{140/90} છે.", "gu"),
                    ("ఆ రోజు నన్ను రమ్మన్నారు, అవి ఒస్తాయి అన్నారు.", "te"),
                    ("H. pylori છે. <is> lakh થયા.", "gu")]:
        r = code_check(t, lang)
        assert [x for x in r["issues"] if x["kind"] == "fix"] == [], (t, r["issues"])


GUARD_TEXT = "અમે મુંબઈથી આવ્યા છીએ, રમેશભાઈ સાથે. job medicaton નંબરની"


@pytest.mark.parametrize("rule,before,after,ok", [
    ("W8", "રમેશભાઈ", "Rameshભાઈ", True),          # transliteration
    ("W8", "આવ્યા", "came", False),                # translation: never
    ("C1", "સાથે", "સાથ", False),                  # spoken word changed
    ("S3", "job", "jab", False),                   # short respelling
    ("S3", "medicaton", "medication", True),
    ("W7", "નંબરની", "numberની", True),
    ("XX", "job", "Job", False),                   # unknown rule
    ("C1", "not in text", "Not in text", False),
])
def test_llm_guard(rule, before, after, ok):
    f, why = guard_fix(GUARD_TEXT, {"rule": rule, "before": before, "after": after})
    assert (f is not None) == ok, why


def test_llm_confirm_drops_native_variants():
    f, why = guard_confirm("ఆ రోజు అవి ఒస్తాయి", {"rule": "S5", "quote": "ఒస్తాయి", "suggestion": "వస్తాయి"})
    assert f is None


class FakeLLM:
    def __init__(self, reply):
        self.reply = reply

    def chat_json(self, role, msgs, pv, tag="", max_tokens=0):
        assert "Pulse" in msgs[0]["content"] and "Already reported" in msgs[1]["content"]
        return {"json": self.reply, "cost": 0.0, "latency_s": 0.0}


def test_full_check_merges_guarded_llm_items():
    text = "અમે મુંબઈથી આવ્યા છીએ, રમેશભાઈ સાથે."
    reply = {"fix": [{"rule": "W8", "before": "રમેશભાઈ", "after": "Rameshભાઈ", "why": "person names in English letters"},
                     {"rule": "W8", "before": "મુંબઈથી", "after": "Mumbaiથી"},         # already reported by code
                     {"rule": "W8", "before": "આવ્યા", "after": "came"}],              # translation: rejected
             "confirm": [{"rule": "P8", "quote": "આવ્યા છીએ", "suggestion": "", "why": "run-on?"}]}
    r = full_check(text, "gu", FakeLLM(reply))
    assert r["text"] == "અમે Mumbaiથી આવ્યા છીએ, Rameshભાઈ સાથે."
    assert len(r["llm"]["rejected"]) == 2 and r["llm"]["added"] == 2
    assert [x["source"] for x in r["issues"] if x["kind"] == "fix"] == ["code", "llm"]


def test_full_check_survives_llm_failure():
    class Down:
        def chat_json(self, *a, **k):
            return {"json": None, "cost": 0.0, "error": "APIConnectionError"}
    r = full_check("Okay. uh running વધારે કરતો હતો.", "gu", Down())
    assert r["llm"]["error"] and r["text"] == "Okay. uh, running વધારે કરતો હતો."
