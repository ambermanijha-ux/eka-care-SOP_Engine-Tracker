"""Tier B — LLM suggestions, applied only when they are provably form-only AND both models agree.

Two models (gemini, gpt) independently propose edits in a closed set of categories. Each edit must pass:
  1. `before` occurs exactly once in the current text;
  2. a category-specific shape check (e.g. CASE = letter case only, QUESTION_MARK = '.'→'?' only);
  3. the spoken projection of the whole transcript is unchanged (no word added/removed/changed).
An edit is APPLIED only if the other model proposed an edit with the identical token-level effect.
Valid single-model edits are kept as SUGGESTIONS (not applied). Both models' flags go to Tier C.
"""
from __future__ import annotations

import difflib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
from spoken import spoken_projection  # noqa: E402
from tier_a import FILLERS, GU_SUFFIX_LATIN, TE_SUFFIX, _ctx  # noqa: E402

PROMPT_VERSION = "engine2-tierB-v2"
MODELS = ("gemini", "gpt")
CATEGORIES = {"CASE", "QUESTION_MARK", "LIST_COMMA", "BRACKET_FORMAT", "JOIN_SUFFIX", "SENTENCE_BREAK"}
# CASE: the model only classifies the term; code decides the allowed direction (QC policy 30 Nov)
CAP_TYPES = {"diagnosis", "finding", "drug", "brand", "drug_class_therapy", "test", "procedure",
             "specialist_title", "vital", "month"}
LOWER_TYPES = {"body_part", "laterality", "symptom", "exam_method", "anatomy_in_procedure", "everyday_word"}
FLAG_TYPES = {"POSSIBLE_MISHEARD", "NATIVE_SCRIPT_ENGLISH", "DRUG_SPELLING", "NUMBER_FORMAT",
              "QUESTION_INTONATION", "SENTENCE_BOUNDARY", "MISSING_CONTENT"}

SYSTEM = """You check Project Pulse transcripts of doctor–patient conversations (Gujarati or Telugu mixed with English) against the annotation SOP and the Retraining guide (RT). You may only propose FORMAT corrections that never change which words were spoken. Anything that needs the audio is a FLAG, not an edit.

Notation reminders: fillers are only uh, umm, hmm, umhm, uhuh, huh, tch (always lowercase). Medical terms said as letters/numbers use a pair [spoken]{written}, e.g. [C T scan]{CT scan}. <is> marks unclear speech.

ALLOWED EDIT CATEGORIES (anything else is forbidden):
1. CASE – change letter case only. Case depends ONLY on what the term is, NEVER on where it stands: do not capitalise a word because it starts the transcript or a sentence or follows a full stop, and do not lowercase a word for that reason either. Check every medical term in the transcript. Give each CASE edit a "term_type"; one edit per term (a term that needs one word capitalised and another lowercased = two edits).
   Capitalise EVERY main word of the term (term_type: examples):
     diagnosis: Tumor, Depression, Diabetes, Fatty Liver, Urine Infection, Frozen Shoulder, Corneal Opacity, Chronic Ischemic Cerebrovascular Disease
     finding: Deviated Septum, Tree-in-bud Appearance
     drug: Brilinta, Aspirin, Pantoprazole, Vitamin D
     brand: brand / product names
     drug_class_therapy: Antibiotic, Steroid, Physiotherapy, Homeopathy, Ayurveda
     test: Sleep Study, Pure Tone Audiometry, Ultrasound Abdomen, Colour Doppler, Endoscopy, Hemoglobin, Fasting Blood Sugar, Potassium
     procedure: Hip Replacement, Biopsies, RF Ablation
     specialist_title: Cardiologist, Neurologist, Neurosurgeon, Orthopedic Surgeon, Anaesthetist, Psychiatrist
     vital: Heart Rate, Pulse Rate, Weight, Saturation (when it is the measured vital)
     month: month names
   Keep lowercase (term_type: examples):
     body_part: valve, abdomen, liver, kidney, cornea – unless part of a test/diagnosis name (Ultrasound Abdomen, Fatty Liver)
     laterality: left, right (left Hip Replacement)
     symptom: dysuria, headache, vertigo, pain, swelling, fever, cough
     exam_method: auscultation
     anatomy_in_procedure: antral and body Biopsies
     everyday_word: machine, neurological recovery, hormonal imbalance; doctor / doctors (only "Doctor Bhavesh", "Dr. Aadi" – with a name – is capital); generic words that do not name one specific condition, test, procedure or drug: hospital, surgery, operation, injection, tablet, medicine, test, report, treatment, problem, scan (but Bypass Surgery, Blood Test when they are the name)
   Never touch fillers. Inside [ ] of a date everything except the month is lowercase.
2. QUESTION_MARK – turn a sentence's final '.' into '?' (or add '?') ONLY when the words themselves make it a direct question (a question word such as what/how/when/which, ఎంత/ఎప్పుడు/ఏమి/ఎలా/ఎందుకు, શું/કેટલા/ક્યારે/કેમ/કયું). Not for tags like కదా/ને/ના that may be emphasis — flag those as QUESTION_INTONATION.
3. LIST_COMMA – add commas between items of a spoken list of medical terms/symptoms written without commas (RT: "ઊંઘ depression, anxiety" → "ઊંઘ, Depression, Anxiety").
4. BRACKET_FORMAT – RT double-representation fixes that keep every spoken word in the same order: the whole drug/test/procedure name goes inside one pair (Calvoli [X T]{XT} → [Calvoli X T]{Calvoli XT}; [M R I]{MRI} brain → [M R I Brain]{MRI Brain}; Upper [G I]{GI} Endoscopy → [Upper G I Endoscopy]{Upper GI Endoscopy}); a word glued to a brace ([M R]{MR}angio → [M R Angio]{MR Angio}); drug strength stays a separate pair.
5. JOIN_SUFFIX – remove ONE space before a suffix/postposition: Gujarati ને/ના after a word when it is a case marker (નસ ને → નસને, ગયું ને → ગયુંને), not a question tag, not "no"/negation, not "and"; Telugu suffix after an English word or medical term (pain లో → painలో, Macular Hole కి → Macular Holeకి). Never add ఉ.
6. SENTENCE_BREAK – split an obvious run-on where two complete sentences meet: replace the space/comma with '. ' and do NOT change any letter case ("Daily one after lunch no problem." → "Daily one after lunch. no problem.").

NEVER: add, remove, replace, translate or re-spell any word (even if it looks misheard — FLAG it); touch fillers or the punctuation next to fillers; touch <is>; change digits or anything inside { } except under BRACKET_FORMAT; change text that is already correct. If in doubt, do not edit — flag.

FLAG TYPES (a human will listen to the audio): POSSIBLE_MISHEARD (word looks wrong for the context: odd drug name, nonsense word, wrong number), NATIVE_SCRIPT_ENGLISH (English word typed in Gujarati/Telugu script, e.g. નંબર → number), DRUG_SPELLING, NUMBER_FORMAT (clinical number not as [spoken]{digits}, or small ordinary count not in words), QUESTION_INTONATION (may be a question only by intonation), SENTENCE_BOUNDARY (comma vs full stop depends on pauses), MISSING_CONTENT (text looks cut, garbled or duplicated).

Return ONLY JSON:
{"edits": [{"before": "<exact substring of the transcript, as short as possible but unique>", "after": "<replacement>", "category": "<one of the 6>", "term_type": "<CASE only: one of the term types above>", "why": "<short reason with RT/SOP rule>"}],
 "flags": [{"text": "<exact substring>", "type": "<flag type>", "why": "<short reason>"}]}
Use empty lists when there is nothing to report."""


def messages(text: str, lang: str):
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Language: {lang}\nTranscript:\n<<<{text}>>>"}]


def _strip(s, chars):
    return re.sub(f"[{re.escape(chars)}]", "", s)


def _written_projection(text):
    t = re.sub(r"\[[^\[\]{}]*\]\{([^{}]*)\}", r" \1 ", text)
    return re.sub(r"[^0-9a-z\u0A80-\u0AFF\u0C00-\u0C7F]", "", t.lower())


def _sentence_start(text, pos):
    pre = text[:pos].rstrip()
    return not pre or pre[-1] in ".?!"


def check(text: str, e: dict, lang: str):
    """Return (new_text, start) if the edit passes every guard, else (None, reason)."""
    b, a, cat = e.get("before") or "", e.get("after"), e.get("category")
    if cat not in CATEGORIES:
        return None, f"category {cat!r} not allowed"
    if not b or a is None or a == b:
        return None, "empty or no-op edit"
    n = text.count(b)
    if n == 0 or (n > 1 and cat != "CASE"):
        return None, f"'before' found {n} times"
    pos = text.index(b)
    new = text.replace(b, a) if cat == "CASE" else text[:pos] + a + text[pos + len(b):]  # same term: all occurrences
    if spoken_projection(new) != spoken_projection(text):
        return None, "spoken content would change"
    if cat != "CASE":
        fill = set(FILLERS) | {"ah", "eh"}
        for i1, i2, new_toks in atoms(text, new):
            touched = text.split()[i1:i2] + list(new_toks)
            if any(_strip(w, ".,?!").lower() in fill for w in touched):
                return None, "edit touches a filler or its punctuation (audio decision)"
    if cat == "CASE":
        if a.lower() != b.lower():
            return None, "CASE edit changes more than letter case"
        if "<is>" in b or re.search(r"\{[^{}]*\}", b):
            return None, "CASE edit touches <is> or the written side"
        ups = any(x.islower() and y.isupper() for x, y in zip(b, a))
        downs = any(x.isupper() and y.islower() for x, y in zip(b, a))
        ttype = str(e.get("term_type") or "").strip().lower()
        if ups and downs:
            return None, "CASE edit both capitalises and lowercases (one edit per term)"
        if ups and ttype not in CAP_TYPES:
            return None, f"capitalisation not allowed for term_type {ttype!r}"
        if downs and ttype not in LOWER_TYPES:
            return None, f"lowercasing not allowed for term_type {ttype!r}"
        if ups and re.search(r"(?<![A-Za-z])Doctors?(?![A-Za-z])", a) and not re.search(r"(?<![A-Za-z])Doctors?(?![A-Za-z])", b):
            return None, "doctor stays lowercase (a named 'Doctor X' is left as typed)"
        if re.search(rf"\b(?:{'|'.join(FILLERS)})\b", b, re.I) and a != b:
            fb = re.findall(rf"(?i)\b(?:{'|'.join(FILLERS)})\b", b)
            fa = re.findall(rf"(?i)\b(?:{'|'.join(FILLERS)})\b", a)
            if fb != fa:
                return None, "CASE edit changes a filler"
        for p in [m.start() for m in re.finditer(re.escape(b), text)]:
            for i, (x, y) in enumerate(zip(b, a)):
                if x != y and x.isupper() and _sentence_start(text, p + i) and (i == 0 or not b[i - 1].isalpha()):
                    return None, "would lowercase a sentence start"
    elif cat == "QUESTION_MARK":
        if _strip(a, ".?") != _strip(b, ".?") or a.count("?") <= b.count("?"):
            return None, "QUESTION_MARK edit changes more than the end mark"
    elif cat == "LIST_COMMA":
        if a.replace(",", "") != b.replace(",", "") or a.count(",") <= b.count(","):
            return None, "LIST_COMMA edit does more than insert commas"
    elif cat == "BRACKET_FORMAT":
        if _written_projection(new) != _written_projection(text):
            return None, "written side would change"
        if "[" not in a:
            return None, "BRACKET_FORMAT without a pair"
    elif cat == "JOIN_SUFFIX":
        sufs = GU_SUFFIX_LATIN + ["ને", "ના"] if lang == "Gujarati" else TE_SUFFIX
        k = next((i for i in range(len(b)) if b[:i] + b[i + 1:] == a and b[i] == " "), None)
        if k is None:
            return None, "JOIN_SUFFIX must remove exactly one space"
        if not any(b[k + 1:].startswith(s) and re.match(r"(?:[\s.,?!]|$)", b[k + 1 + len(s):] or "")
                   for s in sufs):
            return None, "JOIN_SUFFIX: not an allowed suffix"
    elif cat == "SENTENCE_BREAK":
        if _strip(a, ".,").replace(" ", "") != _strip(b, ".,").replace(" ", ""):
            return None, "SENTENCE_BREAK changes more than punctuation (letter case must stay)"
        if a.count(".") <= b.count("."):
            return None, "SENTENCE_BREAK adds no full stop"
        if re.search(rf"\b(?:{'|'.join(FILLERS)}|ah)\b", b, re.I):
            return None, "SENTENCE_BREAK next to a filler (audio decision)"
    return new, pos


def atoms(text, new, whole=False):
    """Token-level effect of an edit split into the smallest independent changes.
    A same-length replacement becomes one atom per changed token (so 'heart rate'->'Heart Rate' and
    'heart'->'Heart' share the atom for 'heart'); anything else (a join) stays one atom. With whole=True
    (bracket restructuring) the entire change is one atom."""
    t0, t1 = text.split(), new.split()
    ops = [o for o in difflib.SequenceMatcher(a=t0, b=t1, autojunk=False).get_opcodes() if o[0] != "equal"]
    if whole and ops:
        i1, j1, i2, j2 = ops[0][1], ops[0][3], ops[-1][2], ops[-1][4]
        return [(i1, i2, tuple(t1[j1:j2]))]
    out = []
    for tag, i1, i2, j1, j2 in ops:
        if tag == "replace" and i2 - i1 == j2 - j1:
            out += [(i1 + k, i1 + k + 1, (t1[j1 + k],)) for k in range(i2 - i1) if t0[i1 + k] != t1[j1 + k]]
        else:
            out.append((i1, i2, tuple(t1[j1:j2])))
    return out


def run_tier_b(llm, text: str, lang: str, row_id: str, src: str):
    """Returns (new_text, applied, suggestions, rejected, llm_flags, errors)."""
    outs, errors = {}, []
    for role in MODELS:
        r = llm.chat_json(role, messages(text, lang), PROMPT_VERSION, tag=f"{row_id}:{src}", max_tokens=6000)
        js = r.get("json") if isinstance(r.get("json"), dict) else None
        if js is None:
            errors.append(f"{role}: {r.get('error') or 'no JSON'}")
            js = {}
        outs[role] = js
    toks = text.split()
    single_spaced = " ".join(toks) == text
    found = {m: {} for m in MODELS}  # atom -> (category, why, term_type)
    rejected = []
    for m in MODELS:
        for e in outs[m].get("edits") or []:
            if not isinstance(e, dict) or (e.get("before") or "") == (e.get("after") or ""):
                continue
            new, info = check(text, e, lang)
            rec = {"tier": "B", "model": m, "rule": "B_" + str(e.get("category")), "before": e.get("before"),
                   "after": e.get("after"), "term_type": e.get("term_type", ""), "why": e.get("why", "")}
            if new is None:
                rejected.append({**rec, "blocked_reason": info})
                continue
            for at in atoms(text, new, whole=e.get("category") in ("BRACKET_FORMAT", "JOIN_SUFFIX")):
                found[m].setdefault(at, (str(e.get("category")), e.get("why", ""), e.get("term_type", "")))
    agreed = set(found["gemini"]) & set(found["gpt"])
    if not single_spaced:  # cannot rebuild text from tokens safely: keep everything as suggestions
        agreed = set()

    def rec_of(at, model):
        cat, why, ttype = found[model if model in MODELS else "gemini"][at]
        if model not in MODELS:
            ttype = " | ".join(dict.fromkeys(x for x in (ttype, found["gpt"][at][2]) if x))
        i1, i2, new_toks = at
        return {"tier": "B", "model": model, "rule": "B_" + cat, "before": " ".join(toks[i1:i2]),
                "after": " ".join(new_toks), "term_type": ttype, "why": why, "token_index": i1}

    applied = []
    cur = list(toks)
    last = None
    for at in sorted(agreed, key=lambda a: (-a[0], -a[1])):  # right to left, no overlaps
        i1, i2, new_toks = at
        if last is not None and i2 > last:
            continue
        cand = cur[:i1] + list(new_toks) + cur[i2:]
        before_t, after_t = " ".join(cur), " ".join(cand)
        if spoken_projection(after_t) != spoken_projection(before_t):
            rejected.append({**rec_of(at, "gemini+gpt"), "blocked_reason": "spoken content would change"})
            continue
        a_chr = len(" ".join(cur[:i1])) + (1 if i1 else 0)
        r = rec_of(at, "gemini+gpt")
        r.update({"start": a_chr, "context_before": _ctx(before_t, a_chr, a_chr + len(r["before"])),
                  "context_after": _ctx(after_t, a_chr, a_chr + len(r["after"])),
                  "text_before": before_t, "text_after": after_t,
                  "why": " | ".join(dict.fromkeys([found["gemini"][at][1], found["gpt"][at][1]]))})
        applied.append(r)
        cur, last = cand, i1
    new_text = " ".join(cur) if applied else text
    suggestions = [rec_of(at, m) for m in MODELS for at in found[m] if at not in agreed]
    flags = {}
    for m in MODELS:
        for f in outs[m].get("flags") or []:
            if isinstance(f, dict) and f.get("type") in FLAG_TYPES and f.get("text"):
                k = (f["type"], f["text"].strip())
                if k in flags:
                    flags[k]["source"] = "gemini+gpt"
                else:
                    flags[k] = {"type": f["type"], "text": f["text"].strip(), "why": f.get("why", ""), "source": m}
    return new_text, applied, suggestions, rejected, list(flags.values()), errors
