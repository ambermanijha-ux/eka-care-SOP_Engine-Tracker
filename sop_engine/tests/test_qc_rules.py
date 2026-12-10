"""Unit tests for the QC-approved CODE RULES and AUDIO FLAGS (decision sheet 29 Nov 2026).
Run: python tests/test_qc_rules.py   (or pytest). Code-only: no model calls. Inputs are hand-written."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.llm import load_config  # noqa: E402
from engine.pipeline import process  # noqa: E402

CFG = load_config()


def run(text, lang):
    return process(text, lang, None, CFG, {"llm_stages": False})


def fix(text, lang):
    return run(text, lang)["text"]


# A1 filler spelling map, A2 lowercase fillers
def test_filler_map_and_case():
    assert fix("Umm. Okay.", "gu") == "umm. Okay."
    assert fix("hm ઠીક છે.", "gu") == "hmm ઠીક છે."
    assert fix("uhh సరే.", "te") == "uh సరే."
    assert fix("um ok. mhm.", "te") == "umm ok. umhm."
    assert fix("It is 5 mm stone.", "gu") == "It is 5 mm stone."          # unit, not a filler


# A3 danda
def test_danda():
    assert fix("ठीक है। ઠીક છે॥", "gu") == "ठीक है. ઠીક છે."


# A5 English + suffix, A6 bracket + suffix
def test_english_and_bracket_suffix():
    assert fix("આ medical માં આવે.", "gu") == "આ medicalમાં આવે."
    assert fix("Ultrasound లో చూశాం.", "te") == "Ultrasoundలో చూశాం."
    assert fix("[B P]{BP} ના report.", "gu") == "[B P]{BP}ના report."
    assert fix("[C T scan]{CT scan} માં દેખાયું.", "gu") == "[C T scan]{CT scan}માં દેખાયું."
    assert fix("umm માં નહીં.", "gu") == "umm માં નહીં."                     # filler is not a word + suffix
    assert fix("Stamina ના રહે.", "gu") == "Stamina ના રહે."               # ના = "not" before a verb
    assert fix("okay ને?", "gu") == "okay ને?"                             # tag question


# A7 exceptions + A8 dialect
def test_split_exceptions_and_dialect():
    assert fix("Sufiyan ભાઈ આવ્યા.", "gu") == "Sufiyan ભાઈ આવ્યા."
    assert fix("બે time લેવી.", "gu") == "બે time લેવી."
    assert fix("Dineshભાઈ આવ્યા.", "gu") == "Dinesh ભાઈ આવ્યા."
    assert fix("બેtime લેવી.", "gu") == "બે time લેવી."
    assert fix("[P C O D]{PCOD} ના. તો", "gu") == "[P C O D]{PCOD}ના. તો"
    assert fix("[B P]{BP} ના?", "gu") == "[B P]{BP} ના?"                    # tag "no?"
    assert fix("Doctor સાબ એ કીધું.", "gu") == "Doctor સાબ એ કીધું."         # dialect kept
    assert fix("Doctor સાહેબ એ કીધું.", "gu") == "Doctor સાહેબ એ કીધું."


# B Gujarati noun + postposition (the 6 always-glued) and ને / ના not glued after a native word
def test_gu_postpositions():
    for p in ("થી", "માં", "નો", "ની", "નું", "નાં"):
        assert fix(f"દિવસ {p} આવે.", "gu") == f"દિવસ{p} આવે.", p
    assert fix("વર્ષ થી છે.", "gu") == "વર્ષથી છે."
    assert fix("છે ને, ત્યાં.", "gu") == "છે ને, ત્યાં."                     # tag "right?"
    assert fix("દિવસ માં ના સૂવું.", "gu") == "દિવસમાં ના સૂવું."            # ના = "don't"
    assert fix("એ જ દિવસ માટે.", "gu") == "એ જ દિવસ માટે."                  # undecided: never auto-glued


# B Gujarati ah/eh untouched; C Telugu ah/eh never stays
def test_ah_eh():
    assert fix("અને ah પછી eh આવે.", "gu") == "અને ah પછી eh આવે."
    assert fix("నడుము ah నొప్పి.", "te") == "నడుము uh నొప్పి."
    assert fix("ఇది eh అది.", "te") == "ఇది uh అది."
    o = run("ah, సరే.", "te")                                     # reply position, judge off -> unsure: kept + flagged
    assert o["text"] == "ah, సరే." and any(f["rule_id"] == "FILLER_AH_EH" and f["before"] == "ah" for f in o["audio_flags"])
    from engine.qc_rules import te_ah_resolve, te_ah_split
    t = "బాగుందా? ah, బాగుంది. ah, అది."
    cand = te_ah_split(t)[1]
    labs = iter(["yes", "unsure"])
    eds, fl = te_ah_resolve(t, cand, lambda e: (next(labs), "test"))
    assert [e["after"] for e in eds] == ["ఆ"] and eds[0]["char_start"] == 9 and fl[0]["char_start"] == t.rindex("ah")


# C Telugu ఉ: glue a typed one, never insert
def test_telugu_u():
    assert fix("ఆ foodఉ తినాలి.", "te") == "ఆ foodఉ తినాలి."
    assert fix("ఆ food తినాలి.", "te") == "ఆ food తినాలి."
    assert fix("ఆ food ఉ తినాలి.", "te") == "ఆ foodఉ తినాలి."
    assert fix("ఆఆఆ అనండి.", "te") == "ఆ అనండి."                            # ఆ is an exam sound, not a bad filler
    assert not any("ఆ" in (e.get("before") or "") and e["rule_id"].startswith("FILLER")
                   for e in run("ఆ అనండి.", "te")["suggestion_edits"])


# A4 lists: only between dictionary medical terms; clause commas never inserted
def test_list_commas():
    assert fix("Diabetes Hypertension છે.", "gu") == "Diabetes, Hypertension છે."
    assert fix("Tenofovir Alafenamide లేదా.", "te") == "Tenofovir Alafenamide లేదా."   # one drug name
    assert fix("તાવ આવે છે ઉધરસ આવે છે.", "gu") == "તાવ આવે છે ઉધરસ આવે છે."           # clauses: never


# D audio flags: a flag and no edit
def test_audio_flags():
    o = run("umm కానీ అది.", "te")
    assert o["text"] == "umm కానీ అది." and o["audio_flags"]
    assert o["audio_flags"][0]["severity"] == "minor" and o["audio_flags"][0]["after"] == "umm, కానీ"
    o = run("అది ఉంటుంది, hmm ఇలా.", "te")
    assert o["text"] == "અది ఉంటుంది, hmm ఇలా.".replace("અ", "అ") and "QC D2" in o["audio_flags"][0]["reason"]
    o = run("బాగుంది umm", "te")                                            # Telugu end filler: flag only
    assert o["text"] == "బాగుంది umm" and any("D3" in f["reason"] for f in o["audio_flags"])
    assert fix("સારું છે umm", "gu") == "સારું છે umm."                      # Gujarati end filler: code full stop


# Mansi: safe spacing
def test_boundary_flag():
    o = run("చేస్తాము, okay. తర్వాత, okay? సరే.", "te")
    assert o["text"] == "చేస్తాము, okay. తర్వాత, okay? సరే."
    fl = [f for f in o["audio_flags"] if f["rule_id"] == "SENTENCE_BOUNDARY"]
    assert len(fl) == 1 and fl[0]["after"] == ". Okay"


def test_rt_format_rules_in_code():
    # DATE_SPOKEN_CASE: only the month name capitalised on the spoken side of a date
    assert fix("on [Three June Twenty Five]{03/06/2025} બરાબર.", "gu") == "on [three June twenty five]{03/06/2025} બરાબર."
    assert fix("[twentieth may]{20 May} ఆ.", "te") == "[twentieth May]{20 May} ఆ."
    assert fix("[ત્રણ છ]{03/06} હા.", "gu") == "[ત્રણ છ]{03/06} હા."                      # Indic spoken side untouched
    assert fix("[ninety four]{94} ఉంది.", "te") == "[ninety four]{94} ఉంది."              # not a date
    # NUM_UNDER3_WORDS: duration between English words -> words; never after a dose word, never Indic context
    assert fix("Almost 10 months అయిపోయింది.", "te") == "Almost ten months అయిపోయింది."
    assert fix("Tablet 10 days ఇవ్వండి.", "te") == "Tablet 10 days ఇవ్వండి."
    assert fix("ఇప్పుడు 10 months.", "te") == "ఇప్పుడు 10 months."
    assert fix("last 25 years.", "te") == "last twenty five years."
    # BRACKET_PAIR_SPACING: Latin word glued before [ -> space; glued after } -> suggestion only
    o = run("Glycemic[two fifty]{250}unit tablet.", "te")
    assert o["text"] == "Glycemic [two fifty]{250}unit tablet."
    assert any(e["after"] == "[two fifty]{250} unit" for e in o["suggestion_edits"])
    assert fix("[B P]{BP}ના.", "gu") == "[B P]{BP}ના."                                    # Indic suffix stays joined


def test_spacing():
    assert fix("જોડે?  હા.Diclocause", "gu") == "જોડે? હા. Diclocause"
    assert fix("ગયું.[B P]{BP},Diabetes", "gu") == "ગયું. [B P]{BP}, Diabetes"


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn(); print("ok  ", name)
            except AssertionError as ex:
                fails += 1; print("FAIL", name, ex)
    sys.exit(1 if fails else 0)
