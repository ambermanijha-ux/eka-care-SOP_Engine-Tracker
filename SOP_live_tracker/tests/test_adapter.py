"""Adapter: engine output -> issues on the original text. No network, no LLM."""
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME), str(HOME / "sop_engine")]

from engine.llm import load_config  # noqa: E402
from engine.pipeline import process  # noqa: E402
from service.adapter import _trim, apply_decisions, build_issues, diff_hunks, find_near  # noqa: E402

CFG = load_config()
SAMPLES = [
    ("gu", "uh patient નો report normal છે . પછી sugar check કરાવ્યું, huh બસ. એ દિવસ થી દુખાવો છે  ને Rameshભાઈ એ  medicine લીધી."),
    ("gu", "આમ, આ અને જો cheque લેવાશે? હા, cheque લેશે ને. huh બસ, તારો હું લઈને આવ્યો છું. Okay, okay. uh"),
    ("te", "ah doctor గారు చెప్పారు . report లో sugar ఎక్కువ ఉంది. hour కు ఒక సారి uh tablet వేసుకోవాలి"),
    ("te", "[two thousand nineteen twenty]{2019-2020}లో, umm. five years అయింది.  Chief complaint ."),
    ("gu", ""),
]


def code(text, lang):
    return process(text, lang, None, CFG, opts={"llm_stages": False})


def test_trim_never_splits_a_grapheme():
    # ક + ા (vowel sign) vs ક + ી : the change must cover the whole cluster boundary, not leave a bare sign
    import unicodedata
    for a, b in (("કાલ", "કીલ"), ("ఉంది", "ఉండి"), ("ક્ષ", "ક્ત")):
        p, s = _trim(a, b)
        o, n = a[p:len(a) - s], b[p:len(b) - s]
        assert o and n
        for x in (o[0], n[0]):
            assert not unicodedata.category(x).startswith("M"), f"change starts with a combining mark: {a}->{b}"


def test_diff_hunks_minimal_insertion():
    h = diff_hunks("huh બસ", "huh, બસ")
    assert len(h) == 1 and h[0]["start"] == h[0]["end"] == 3 and h[0]["replacement"] == ","
    assert (h[0]["highlight_start"], h[0]["highlight_end"]) == (0, 3)


def test_find_near_prefers_closest_word_bounded():
    t = "uh huh uh, uh"
    assert find_near(t, "uh", 9) == 7
    assert find_near(t, "uh", 0) == 0
    assert find_near(t, "zz", 0) is None


def test_all_fixes_reproduce_engine_text():
    for lang, text in SAMPLES:
        eng = code(text, lang)
        issues, ok = build_issues(text, eng)
        assert ok, text
        fixes = {x["id"] for x in issues if x["kind"] == "fix"}
        assert apply_decisions(text, issues, fixes)[0] == eng["text"]
        assert apply_decisions(text, issues, set())[0] == text


def test_issue_shape_and_spans():
    for lang, text in SAMPLES:
        issues, _ = build_issues(text, code(text, lang))
        ids = [x["id"] for x in issues]
        assert len(ids) == len(set(ids))
        for x in issues:
            assert x["kind"] in ("fix", "suggestion", "listen", "flag")
            assert x["severity"] in ("major", "minor", "check") and x["sv"] in ("M", "m", "C")
            if x["start"] is not None:
                assert 0 <= x["start"] <= x["end"] <= len(text)
                assert x["original"] == text[x["start"]:x["end"]]
            if x["kind"] == "fix":
                assert x["rule_id"] and x["replacement"] is not None


def test_expected_fixes_present():
    text = SAMPLES[0][1]
    issues, _ = build_issues(text, code(text, "gu"))
    fx = {(x["before_text"], x["after_text"]) for x in issues if x["kind"] == "fix"}
    assert ("patient નો", "patientનો") in fx          # English word + suffix is glued
    assert ("Rameshભાઈ", "Ramesh ભાઈ") in fx          # name + honorific stays separate
    assert any(x["kind"] == "listen" for x in issues)  # filler punctuation depends on the audio


def test_listen_flag_next_to_a_fix_keeps_its_one_click_fix():
    # the engine reports "uh patientનો" -> "uh, patientનો" on its corrected text; the comma maps back exactly
    text = SAMPLES[0][1]
    issues, _ = build_issues(text, code(text, "gu"))
    lis = [x for x in issues if x["kind"] == "listen" and x["highlight_start"] == 0]
    assert lis and lis[0]["replacement"] == "," and lis[0]["start"] == lis[0]["end"] == 2
    every = {x["id"] for x in issues if x["kind"] == "fix"} | {lis[0]["id"]}
    assert apply_decisions(text, issues, every)[0].startswith("uh, patientનો ")


def test_overlapping_accepts_are_skipped_deterministically():
    text = "abc def"
    issues = [{"id": "x", "start": 0, "end": 3, "replacement": "ABC"},
              {"id": "y", "start": 1, "end": 2, "replacement": "Q"},
              {"id": "z", "start": 3, "end": 3, "replacement": ","}]
    out, applied, skipped = apply_decisions(text, issues, {"x", "y", "z"})
    assert out == "aQc, def" and set(applied) == {"y", "z"} and skipped == ["x"]
