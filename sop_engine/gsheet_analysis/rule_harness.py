"""Test candidate deterministic SOP rules edit-by-edit against the sheet ground truth.

Every rule returns character-span edits on the ORIGINAL transcript. Each single edit is
applied on its own and scored: did the row's word errors vs GT go down (good), up (bad)
or stay the same (neutral)? A rule is only "WER-safe" if it has zero bad edits.

Run: python rule_harness.py   ->  rule_results.json + console table
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
EXCLUDE = {"TE-009", "TE-103", "TE-136", "GU-202"}  # GT copied from another row / truncated (both passes)

GU = "\u0A80-\u0AFF"
TE = "\u0C00-\u0C7F"
FILLERS = "uh|umm|hmm|umhm|uhuh|huh|tch"
BR = re.compile(r"\[[^\[\]]*\]\{[^{}]*\}")


def outside_brackets(text, start):
    for m in BR.finditer(text):
        if m.start() <= start < m.end():
            return False
    return True


def sub_rule(pattern, repl, flags=0, guard=None, in_brackets=False):
    rx = re.compile(pattern, flags)

    def rule(text, lang):
        edits = []
        for m in rx.finditer(text):
            if not in_brackets and not outside_brackets(text, m.start()):
                continue
            if guard and not guard(text, m, lang):
                continue
            new = m.expand(repl) if isinstance(repl, str) else repl(m)
            if new != m.group(0):
                edits.append((m.start(), m.end(), new))
        return edits
    return rule


def inside_rule(pattern, repl):
    """Same as sub_rule but only inside [..] spoken side."""
    rx = re.compile(pattern)

    def rule(text, lang):
        edits = []
        for b in BR.finditer(text):
            spoken_end = text.index("]", b.start())
            for m in rx.finditer(text, b.start(), spoken_end):
                new = m.expand(repl) if isinstance(repl, str) else repl(m)
                if new != m.group(0):
                    edits.append((m.start(), m.end(), new))
        return edits
    return rule


def lang_only(code, rule):
    return lambda text, lang: rule(text, lang) if lang == code else []


SPECIALISTS = ["cardiologist", "neurologist", "neurosurgeon", "anaesthetist", "anesthetist", "psychiatrist",
               "orthopedic surgeon", "spine surgeon", "nephrologist", "urologist", "oncologist",
               "gastroenterologist", "pulmonologist", "dermatologist", "endocrinologist", "physiotherapist",
               "gynaecologist", "gynecologist", "radiologist", "pathologist", "ophthalmologist"]
DRUG_CLASSES = ["antibiotic", "antibiotics", "steroid", "steroids", "homeopathy", "physiotherapy", "ayurveda"]
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"
NUM_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
             10: "ten", 11: "eleven", 12: "twelve", 15: "fifteen", 20: "twenty", 30: "thirty"}


def title_words(m):
    return " ".join(w[:1].upper() + w[1:] for w in m.group(0).split(" "))


def word_list_rule(words, fn):
    pat = r"(?<![\w\[{])(?:" + "|".join(sorted(map(re.escape, words), key=len, reverse=True)) + r")(?![\w\]}])"
    return sub_rule(pat, fn)


RULES = {
    # --- spacing / punctuation mechanics
    "SPACE_AFTER_PUNCT (x.y → x. y, not numbers/brackets)": sub_rule(
        r"(?<=[^\d\s\[{])([.,?])(?=[^\s\d.,?\]}\[{<'\")])", r"\1 "),
    "SPACE_BEFORE_PUNCT removed (x . → x.)": sub_rule(r"(?<=\S) +([.,?])(?=\s|$)", r"\1"),
    "NATIVE+LATIN glued → space (બેtime)": sub_rule(rf"([{GU}{TE}])([A-Za-z])", r"\1 \2"),
    # --- fillers
    "FILLER_LOWERCASE (Umm/Uh/Hmm…)": sub_rule(rf"\b(Uh|Umm|Hmm|Umhm|Uhuh|Huh|Tch)\b", lambda m: m.group(0).lower()),
    "AH/EH → uh (Gujarati)": lang_only("Gujarati", sub_rule(r"\b[Aa]h\b|\b[Ee]h\b", "uh")),
    "AH/EH → uh (Telugu)": lang_only("Telugu", sub_rule(r"\b[Aa]h\b|\b[Ee]h\b", "uh")),
    "EH → uh (all)": sub_rule(r"\b[Ee]h\b", "uh"),
    "'? ah' → '? ఆ' (Telugu)": lang_only("Telugu", sub_rule(r"(?<=\? )[Aa]h\b", "ఆ")),
    "huh (not ?) → હા (Gujarati)": lang_only("Gujarati", sub_rule(r"\bhuh\b(?!\?)", "હા")),
    "FILLER + word → add comma": sub_rule(rf"\b({FILLERS})(?= [^\s.,?<\[])", r"\1,"),
    "', F word' → '. F. Word' standalone filler": sub_rule(rf", ({FILLERS}) (?=[^\s<])", r". \1. "),
    "', F.' → '. F.'": sub_rule(rf", ({FILLERS})\.", r". \1."),
    # --- capitalisation
    "OKAY/OH at sentence start → Okay/Oh": sub_rule(r"(?:(?<=^)|(?<=[.?!] ))(okay|oh)\b", lambda m: m.group(1).capitalize()),
    "', okay.' → '. Okay.'": sub_rule(r"(?<=(\S)), okay\.", ". Okay.", guard=lambda t, m, l: not re.search(
        rf"\b(?:{FILLERS})$", t[:m.start()])),
    "FIRST WORD Latin lowercase → capital (non-filler)": sub_rule(
        rf"^(?!(?:{FILLERS}|ah|eh)\b)([a-z])", lambda m: m.group(1).upper()),
    "AFTER '. ' Latin lowercase → capital (non-filler)": sub_rule(
        rf"(?<=[.?!] )(?!(?:{FILLERS}|ah|eh)\b)([a-z])(?=[a-z])", lambda m: m.group(1).upper()),
    "SPECIALIST titles → Title Case": word_list_rule(SPECIALISTS, title_words),
    "DRUG CLASS/therapy → Capital": word_list_rule(DRUG_CLASSES, title_words),
    "MONTH inside [..] → capital": inside_rule(rf"\b({MONTHS})\b", lambda m: m.group(1).capitalize()),
    "BODY PART capitalised mid-sentence → lower": sub_rule(
        r"(?<=[^.?!] )(Valve|Abdomen|Liver|Kidney|Cornea|Auscultation|Dysuria|Headache|Vertigo)\b",
        lambda m: m.group(1).lower()),
    # --- notation / numbers
    "[X]{X} identical sides → X": sub_rule(r"\[([^\[\]]+)\]\{\1\}", r"\1", in_brackets=True),
    "not → nought inside number [..]": inside_rule(r"\bnot\b", "nought"),
    "nineth/ninty spelling": sub_rule(r"\b(nineth|ninty)\b", lambda m: {"nineth": "ninth", "ninty": "ninety"}[m.group(1)],
                                      in_brackets=True),
    "1–2 digit count + months/days/years → words": sub_rule(
        r"\b(\d{1,2}) (months?|days?|years?|weeks?)\b",
        lambda m: f"{NUM_WORDS.get(int(m.group(1)), m.group(1))} {m.group(2)}"),
    "segment [n]{n} → word": sub_rule(r"(?<=segment )\[(\w+)\]\{\d+\}", r"\1", in_brackets=True),
    # --- Gujarati joins
    "દિવસ + થી/માં join": lang_only("Gujarati", sub_rule(r"દિવસ (થી|માં)", r"દિવસ\1")),
    "Latin word + GU postposition (માં/થી/ની/નો/નું) join": lang_only(
        "Gujarati", sub_rule(r"(?<=[A-Za-z]) (માં|થી|ની|નો|નું)(?=[\s.,?]|$)", r"\1")),
    "'}' + GU postposition join": lang_only("Gujarati", sub_rule(r"(?<=\}) (માં|થી|ની|નો|નું|ના|ને|વાળો|વાળી|વાળું)(?=[\s.,?]|$)", r"\1")),
    "GU word + postposition join (any)": lang_only(
        "Gujarati", sub_rule(rf"(?<=[{GU}]) (માં|થી|ની|નો|નું)(?=[\s.,?]|$)", r"\1")),
}


def word_errors(text, gt):
    return Levenshtein.distance(text.split(), gt.split())


def apply_edits(text, edits):
    for s, e, new in sorted(edits, reverse=True):
        text = text[:s] + new + text[e:]
    return text


def main():
    pairs = [json.loads(l) for l in (HERE / "pairs.jsonl").read_text().splitlines()]
    pairs = [p for p in pairs if p["id"] not in EXCLUDE]
    results = {}
    print(f"rows scored: {len(pairs)} (excluded {sorted(EXCLUDE)})\n")
    print(f"{'rule':62s} fires good bad neut  rows  Δerr  precision")
    for name, rule in RULES.items():
        good = bad = neut = 0
        delta_total = 0
        examples = {"good": [], "bad": [], "neutral": []}
        rows_fired = set()
        for p in pairs:
            src, gt = p["original"], p["ground_truth"]
            base = word_errors(src, gt)
            edits = rule(src, p["lang"])
            for ed in edits:
                d = word_errors(apply_edits(src, [ed]), gt) - base
                key = "good" if d < 0 else "bad" if d > 0 else "neutral"
                good += d < 0
                bad += d > 0
                neut += d == 0
                rows_fired.add(p["id"])
                if len(examples[key]) < 6:
                    s, e, new = ed
                    examples[key].append(f"{p['id']}: «{src[max(0, s-15):e+15]}» → «{new}»")
            if edits:
                delta_total += word_errors(apply_edits(src, edits), gt) - base
        fires = good + bad + neut
        prec = good / (good + bad) if good + bad else None
        results[name] = {"fires": fires, "good": good, "bad": bad, "neutral": neut, "rows": len(rows_fired),
                         "delta_word_errors_all_applied": delta_total, "precision_vs_gt": prec, "examples": examples}
        ps = f"{prec:.2f}" if prec is not None else "  - "
        print(f"{name:62s} {fires:5d} {good:4d} {bad:3d} {neut:4d} {len(rows_fired):5d} {delta_total:5d}  {ps}")
    (HERE / "rule_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))

    # Same rules, scored against a CANONICALISED reference (rule also applied to the GT).
    # This simulates a GT that applies the SOP consistently: a remaining "bad" edit is then a real
    # rule error, not a reviewer who skipped the rule.
    print(f"\nAgainst canonicalised GT (rule applied to GT as well):")
    print(f"{'rule':62s} fires good bad neut  precision")
    for name, rule in RULES.items():
        good = bad = neut = 0
        for p in pairs:
            src, gt = p["original"], p["ground_truth"]
            gt_c = apply_edits(gt, rule(gt, p["lang"]))
            base = word_errors(src, gt_c)
            for ed in rule(src, p["lang"]):
                d = word_errors(apply_edits(src, [ed]), gt_c) - base
                good += d < 0
                bad += d > 0
                neut += d == 0
        prec = good / (good + bad) if good + bad else None
        ps = f"{prec:.2f}" if prec is not None else "  - "
        results[name]["canonical_gt"] = {"good": good, "bad": bad, "neutral": neut, "precision": prec}
        print(f"{name:62s} {good+bad+neut:5d} {good:4d} {bad:3d} {neut:4d}  {ps}")
    (HERE / "rule_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
