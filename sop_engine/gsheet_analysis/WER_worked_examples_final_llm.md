# WER worked examples: final versions and LLM versions

The same 7 chunks as in `WER_worked_examples.md`, now scored against the **final GT**, with the LLM (Tier B) edits added.

## The versions compared

| Version | What it is |
|---|---|
| **2une** | The ASR transcript as delivered. |
| **Final 2une** | 2une after the Tier A SOP formatting rules (the current engine output). |
| **LLM 2une** | Final 2une plus the LLM edits that **both** Gemini and GPT agreed on and that passed the guards (the edits that would be implemented). |
| **Sheet GT** | The annotators' GT as delivered in the QC sheet. |
| **Final GT** | The sheet GT after the verified SOP corrections and the human-review fixes (the SOP-corrected GT, review applied). **This is the reference in every score below unless stated.** |
| **LLM GT** | The sheet GT after Tier A rules plus the agreed LLM edits. Used only for the "LLM on both" score. |

**Scores shown:**

1. **2une vs Final GT:** no formatting on 2une.
2. **Final 2une vs Final GT:** rules on 2une. This is the main result.
3. **LLM 2une vs Final GT:** rules + LLM on 2une.
4. **LLM 2une vs LLM GT:** rules + LLM on both sides, with the sheet GT as the starting point (as in section 5 of the report).

WER = (S + D + I) / N × 100. N is the number of reference words. **S** = a word written differently, **D** = a reference word missing from 2une, **I** = an extra word in 2une. **Raw** compares words exactly; **lenient** lowercases and removes punctuation first. `<is>` is the SOP tag for speech that could not be made out.

*The LLM edits come from the 30 November run. Tier B is not part of the current engine; these versions show what would happen if its edits were implemented.*

---

## 1. One wrong word: TE-089 (Telugu)

| Version | Text |
|---|---|
| **2une** | `Okay, అలాగజెప్.` |
| **Final 2une** | `Okay, అలాగజెప్.` |
| **LLM 2une** | `Okay, అలాగజెప్.` |
| **Sheet GT** | `Okay, <is>` |
| **Final GT** | `Okay, <is>.` |
| **LLM GT** | `Okay, <is>.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| Final GT | SOP correction (PUNCT_END) | `<is>` | `<is>.` | transcript ends in '<is>' without end punctuation (ORIGINAL ended with '.') |
| LLM GT | Rule A27_FINAL_STOP | `<is>` | `<is>.` | SOP formatting |

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| 2une vs Final GT | lenient | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| Final 2une vs Final GT | raw | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| Final 2une vs Final GT | lenient | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| LLM 2une vs Final GT | raw | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| LLM 2une vs Final GT | lenient | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| LLM 2une vs LLM GT | raw | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| LLM 2une vs LLM GT | lenient | 2 | 1 | 0 | 0 | 1 | **50.0%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్.` | `<is>.` | different word |

**2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్` | `is` | different word |

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్.` | `<is>.` | different word |

**Final 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్` | `is` | different word |

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్.` | `<is>.` | different word |

**LLM 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్` | `is` | different word |

**LLM 2une vs LLM GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్.` | `<is>.` | different word |

**LLM 2une vs LLM GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్` | `is` | different word |

**What this shows:** Nothing fixes this one. 2une has a word where the GT says `<is>` (speech could not be made out), so it stays 1 substitution in every version. The final GT only adds the closing full stop.

---

## 2. Capitals only: GU-170 (Gujarati)

| Version | Text |
|---|---|
| **2une** | `દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **Final 2une** | `દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **LLM 2une** | `દવા, injection, Steroid, Physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **Sheet GT** | `દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **Final GT** | `દવા, Injection, Steroid, Physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **LLM GT** | `દવા, injection, Steroid, Physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| LLM 2une | LLM (gemini+gpt) | `physiotherapy,` | `Physiotherapy,` | drug_class_therapy |
| LLM 2une | LLM (gemini+gpt) | `steroid,` | `Steroid,` | drug_class_therapy |
| Final GT | SOP correction (REVERT_TO_RT) | `Machine` | `machine` | reviewer capitalised Machine (comment asked for it) against RT's explicit example |
| LLM GT | LLM (gemini+gpt) | `Machine` | `machine` | everyday_word |
| LLM GT | LLM (gemini+gpt) | `Injection,` | `injection,` | everyday_word |

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 11 | 3 | 0 | 0 | 3 | **27.3%** |
| 2une vs Final GT | lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |
| Final 2une vs Final GT | raw | 11 | 3 | 0 | 0 | 3 | **27.3%** |
| Final 2une vs Final GT | lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |
| LLM 2une vs Final GT | raw | 11 | 1 | 0 | 0 | 1 | **9.1%** |
| LLM 2une vs Final GT | lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |
| LLM 2une vs LLM GT | raw | 11 | 0 | 0 | 0 | 0 | **0.0%** |
| LLM 2une vs LLM GT | lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `injection,` | `Injection,` | capitals only |
| 2 | S | `steroid,` | `Steroid,` | capitals only |
| 3 | S | `physiotherapy,` | `Physiotherapy,` | capitals only |

**2une vs Final GT, lenient: error list**

No errors.

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `injection,` | `Injection,` | capitals only |
| 2 | S | `steroid,` | `Steroid,` | capitals only |
| 3 | S | `physiotherapy,` | `Physiotherapy,` | capitals only |

**Final 2une vs Final GT, lenient: error list**

No errors.

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `injection,` | `Injection,` | capitals only |

**LLM 2une vs Final GT, lenient: error list**

No errors.

**LLM 2une vs LLM GT, raw: error list**

No errors.

**LLM 2une vs LLM GT, lenient: error list**

No errors.

**What this shows:** The final GT lowercases `Machine` (RT: everyday words stay lowercase), so raw 2une already drops from 4 to 3 errors. The rules change nothing here. The LLM capitalises `steroid` and `physiotherapy` (drug class/therapy), leaving 1 error (`injection` vs `Injection`). On the GT side the LLM lowercases `Injection` as an everyday word, while the final GT keeps it capital, so the two disagree and need a human decision. With the LLM on both sides it reaches 0. Lenient is 0 throughout: every error here is a capital letter.

---

## 3. Filler sound: TE-044 (Telugu)

| Version | Text |
|---|---|
| **2une** | `<is> ah, ah, ah, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, ah.` |
| **Final 2une** | `<is> ah, ah, ah, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, ah.` |
| **LLM 2une** | `<is> ah, ah, ah, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, ah.` |
| **Sheet GT** | `<is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.` |
| **Final GT** | `<is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.` |
| **LLM GT** | `<is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| — | — | — | — | Nothing changed: all versions equal the originals |

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| 2une vs Final GT | lenient | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| Final 2une vs Final GT | raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| Final 2une vs Final GT | lenient | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| LLM 2une vs Final GT | raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| LLM 2une vs Final GT | lenient | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| LLM 2une vs LLM GT | raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| LLM 2une vs LLM GT | lenient | 11 | 4 | 0 | 0 | 4 | **36.4%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `ah.` | `uh.` | different word |

**2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |
| 3 | S | `ah` | `uh` | different word |
| 4 | S | `ah` | `uh` | different word |

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `ah.` | `uh.` | different word |

**Final 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |
| 3 | S | `ah` | `uh` | different word |
| 4 | S | `ah` | `uh` | different word |

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `ah.` | `uh.` | different word |

**LLM 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |
| 3 | S | `ah` | `uh` | different word |
| 4 | S | `ah` | `uh` | different word |

**LLM 2une vs LLM GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `ah.` | `uh.` | different word |

**LLM 2une vs LLM GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |
| 3 | S | `ah` | `uh` | different word |
| 4 | S | `ah` | `uh` | different word |

**What this shows:** No version changes anything. `ah` vs `uh` is a filler-identity question that needs the audio, so it stays at 4 errors everywhere.

---

## 4. All three error types (S, D, I): TE-192 (Telugu)

| Version | Text |
|---|---|
| **2une** | `Bhavani. Bhavani K. ah మీది అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. Sir hmm పంపిస్తాం sir.` |
| **Final 2une** | `Bhavani. Bhavani K. ah మీది అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. Sir hmm పంపిస్తాం sir.` |
| **LLM 2une** | `Bhavani. Bhavani K. ah మీది అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. Sir hmm పంపిస్తాం sir.` |
| **Sheet GT** | `Bhavani. Bhavani K. <is> అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. hmm. Sir పంపిస్తాం అండి.` |
| **Final GT** | `Bhavani. Bhavani K. <is> అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. hmm. Sir పంపిస్తాం అండి.` |
| **LLM GT** | `Bhavani. Bhavani K. <is> అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. hmm. Sir పంపిస్తాం అండి.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| — | — | — | — | Nothing changed: all versions equal the originals |

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 15 | 2 | 1 | 2 | 5 | **33.3%** |
| 2une vs Final GT | lenient | 18 | 2 | 1 | 2 | 5 | **27.8%** |
| Final 2une vs Final GT | raw | 15 | 2 | 1 | 2 | 5 | **33.3%** |
| Final 2une vs Final GT | lenient | 18 | 2 | 1 | 2 | 5 | **27.8%** |
| LLM 2une vs Final GT | raw | 15 | 2 | 1 | 2 | 5 | **33.3%** |
| LLM 2une vs Final GT | lenient | 18 | 2 | 1 | 2 | 5 | **27.8%** |
| LLM 2une vs LLM GT | raw | 15 | 2 | 1 | 2 | 5 | **33.3%** |
| LLM 2une vs LLM GT | lenient | 18 | 2 | 1 | 2 | 5 | **27.8%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `<is>` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm.` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir.` | `అండి.` | different word |

**2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `is` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir` | `అండి` | different word |

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `<is>` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm.` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir.` | `అండి.` | different word |

**Final 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `is` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir` | `అండి` | different word |

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `<is>` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm.` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir.` | `అండి.` | different word |

**LLM 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `is` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir` | `అండి` | different word |

**LLM 2une vs LLM GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `<is>` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm.` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir.` | `అండి.` | different word |

**LLM 2une vs LLM GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `is` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir` | `అండి` | different word |

**What this shows:** All 5 errors are different words or word order (`ah` vs `<is>`, the extra `మీది`, `hmm` in a different position, `sir` vs `అండి`). Neither the rules nor the LLM touch these.

---

## 5. Joined vs split words: GU-004 (Gujarati)

| Version | Text |
|---|---|
| **2une** | `પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય,  hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm.  અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ part માં paralysis થવાનો risk રહેતું હોય છે.` |
| **Final 2une** | `પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય, hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vesselમાંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં paralysis થવાનો risk રહેતું હોય છે.` |
| **LLM 2une** | `પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય, hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vesselમાંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.` |
| **Sheet GT** | `પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય. hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.` |
| **Final GT** | `પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય. hmm. કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vesselમાંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.` |
| **LLM GT** | `પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય. hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vesselમાંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| Final 2une | Rule A01_WS_COLLAPSE | `hmm.␣␣અને` | `hmm. અને` | SOP formatting |
| Final 2une | Rule A01_WS_COLLAPSE | `થાય,␣␣hmm` | `થાય, hmm` | SOP formatting |
| Final 2une | Rule A15_JOIN_LATIN_SUFFIX | `part માં` | `partમાં` | SOP formatting |
| Final 2une | Rule A15_JOIN_LATIN_SUFFIX | `vessel માંથી` | `vesselમાંથી` | SOP formatting |
| Final 2une | Rule A17_JOIN_GU_NATIVE | `ભાગ માં` | `ભાગમાં` | SOP formatting |
| Final 2une | Rule A17_JOIN_GU_NATIVE | `દર્દીઓ માં` | `દર્દીઓમાં` | SOP formatting |
| LLM 2une | LLM (gemini+gpt) | `paralysis` | `Paralysis` | diagnosis |
| Final GT | SOP correction (JOIN) | `દર્દીઓ માં` | `દર્દીઓમાં` | postposition માં after Gujarati noun દર્દીઓ |
| Final GT | SOP correction (COMMENT_FIX) | `hmm કે` | `hmm. કે` | reviewer explicitly wrote 'hmm.' but GT kept 'hmm કે' without the full stop |
| Final GT | SOP correction (JOIN) | `ભાગ માં` | `ભાગમાં` | postposition માં after Gujarati noun ભાગ |
| Final GT | SOP correction (JOIN) | `vessel માંથી` | `vesselમાંથી` | suffix માંથી after English word 'blood vessel' |
| LLM GT | Rule A15_JOIN_LATIN_SUFFIX | `vessel માંથી` | `vesselમાંથી` | SOP formatting |
| LLM GT | Rule A17_JOIN_GU_NATIVE | `ભાગ માં` | `ભાગમાં` | SOP formatting |
| LLM GT | Rule A17_JOIN_GU_NATIVE | `દર્દીઓ માં` | `દર્દીઓમાં` | SOP formatting |

*LLM suggestions from one model only (not applied):* 2une: `operation` → `Operation` (gemini)

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 38 | 7 | 0 | 4 | 11 | **28.9%** |
| 2une vs Final GT | lenient | 38 | 4 | 0 | 4 | 8 | **21.1%** |
| Final 2une vs Final GT | raw | 38 | 3 | 0 | 0 | 3 | **7.9%** |
| Final 2une vs Final GT | lenient | 38 | 0 | 0 | 0 | 0 | **0.0%** |
| LLM 2une vs Final GT | raw | 38 | 2 | 0 | 0 | 2 | **5.3%** |
| LLM 2une vs Final GT | lenient | 38 | 0 | 0 | 0 | 0 | **0.0%** |
| LLM 2une vs LLM GT | raw | 38 | 1 | 0 | 0 | 1 | **2.6%** |
| LLM 2une vs LLM GT | lenient | 38 | 0 | 0 | 0 | 0 | **0.0%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `દર્દીઓ` | `દર્દીઓમાં` | different word |
| 2 | I | `માં` | — | extra word in 2une |
| 3 | S | `થાય,` | `થાય.` | punctuation only |
| 4 | S | `hmm` | `hmm.` | punctuation only |
| 5 | S | `ભાગ` | `ભાગમાં` | different word |
| 6 | I | `માં` | — | extra word in 2une |
| 7 | S | `vessel` | `vesselમાંથી` | different word |
| 8 | I | `માંથી` | — | extra word in 2une |
| 9 | S | `part` | `partમાં` | different word |
| 10 | S | `માં` | `Paralysis` | different word |
| 11 | I | `paralysis` | — | extra word in 2une |

**2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `દર્દીઓ` | `દર્દીઓમાં` | different word |
| 2 | I | `માં` | — | extra word in 2une |
| 3 | S | `ભાગ` | `ભાગમાં` | different word |
| 4 | I | `માં` | — | extra word in 2une |
| 5 | S | `vessel` | `vesselમાંથી` | different word |
| 6 | I | `માંથી` | — | extra word in 2une |
| 7 | S | `part` | `partમાં` | different word |
| 8 | I | `માં` | — | extra word in 2une |

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `થાય,` | `થાય.` | punctuation only |
| 2 | S | `hmm` | `hmm.` | punctuation only |
| 3 | S | `paralysis` | `Paralysis` | capitals only |

**Final 2une vs Final GT, lenient: error list**

No errors.

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `થાય,` | `થાય.` | punctuation only |
| 2 | S | `hmm` | `hmm.` | punctuation only |

**LLM 2une vs Final GT, lenient: error list**

No errors.

**LLM 2une vs LLM GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `થાય,` | `થાય.` | punctuation only |

**LLM 2une vs LLM GT, lenient: error list**

No errors.

**What this shows:** The final GT joins all 4 word + suffix pairs; raw 2une has none joined, so it scores 11 errors against the final GT. The rules join the same 4 on 2une, leaving 3 (`થાય,` vs `થાય.`, `hmm` vs `hmm.`, `paralysis` vs `Paralysis`). The LLM capitalises `Paralysis` (diagnosis), leaving 2. LLM on both gives 1, because the LLM GT does not have the reviewer's `hmm.` fix. Lenient is 0 for every formatted version.

---

## 6. A long chunk: TE-010 (Telugu)

| Version | Text |
|---|---|
| **2une** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. Umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? Umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **Final 2une** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **LLM 2une** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **Sheet GT** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **Final GT** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **LLM GT** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| Final 2une | Rule A12_FILLER_LOWER | `గదా? Umm.` | `గదా? umm.` | SOP formatting |
| Final 2une | Rule A12_FILLER_LOWER | `ఉంది. Umm.` | `ఉంది. umm.` | SOP formatting |
| Final 2une | Rule A15_JOIN_LATIN_SUFFIX | `Slow గా` | `Slowగా` | SOP formatting |
| Final 2une | Rule A15_JOIN_LATIN_SUFFIX | `Ultrasound లో` | `Ultrasoundలో` | SOP formatting |
| Final GT | SOP correction (JOIN) | `Ultrasound లో` | `Ultrasoundలో` | postposition లో separated from the English word Ultrasound |
| Final GT | SOP correction (JOIN) | `Slow గా` | `Slowగా` | adverbial suffix గా separated from the English word Slow (cf. 'averageగా', 'lightగా') |
| LLM GT | Rule A15_JOIN_LATIN_SUFFIX | `Slow గా` | `Slowగా` | SOP formatting |
| LLM GT | Rule A15_JOIN_LATIN_SUFFIX | `Ultrasound లో` | `Ultrasoundలో` | SOP formatting |

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 72 | 6 | 0 | 2 | 8 | **11.1%** |
| 2une vs Final GT | lenient | 72 | 4 | 0 | 2 | 6 | **8.3%** |
| Final 2une vs Final GT | raw | 72 | 2 | 0 | 0 | 2 | **2.8%** |
| Final 2une vs Final GT | lenient | 72 | 2 | 0 | 0 | 2 | **2.8%** |
| LLM 2une vs Final GT | raw | 72 | 2 | 0 | 0 | 2 | **2.8%** |
| LLM 2une vs Final GT | lenient | 72 | 2 | 0 | 0 | 2 | **2.8%** |
| LLM 2une vs LLM GT | raw | 72 | 2 | 0 | 0 | 2 | **2.8%** |
| LLM 2une vs LLM GT | lenient | 72 | 2 | 0 | 0 | 2 | **2.8%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `Umm.` | `umm.` | capitals only |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `Umm.` | `umm.` | capitals only |
| 5 | S | `Ultrasound` | `Ultrasoundలో` | different word |
| 6 | I | `లో` | — | extra word in 2une |
| 7 | S | `Slow` | `Slowగా` | different word |
| 8 | I | `గా` | — | extra word in 2une |

**2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |
| 3 | S | `ultrasound` | `ultrasoundలో` | different word |
| 4 | I | `లో` | — | extra word in 2une |
| 5 | S | `slow` | `slowగా` | different word |
| 6 | I | `గా` | — | extra word in 2une |

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |

**Final 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |

**LLM 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |

**LLM 2une vs LLM GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |

**LLM 2une vs LLM GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |

**What this shows:** The final GT joins `Ultrasoundలో` and `Slowగా`, so raw 2une gets 8 errors. The rules make the same joins and lowercase `Umm`, leaving only the 2 `ah` vs `uh` fillers. The LLM made no edits in this chunk.

---

## 7. Messy bracket notation: TE-085 (Telugu)

| Version | Text |
|---|---|
| **2une** | `Glycemic[two fifty]{250}unit tablet ఉంటది అదిమాత్రం. Left tumor.` |
| **Final 2une** | `Glycemic [two fifty]{250}unit tablet ఉంటది అదిమాత్రం. Left tumor.` |
| **LLM 2une** | `Glycemic [two fifty]{250}unit tablet ఉంటది అదిమాత్రం. Left Tumor.` |
| **Sheet GT** | `Glycomet [two fifty]{250} [m g]{mg} Tablet ఉంటది అదిమాత్రం. Left tumor.` |
| **Final GT** | `Glycomet [two fifty]{250} [m g]{mg} Tablet ఉంటది అదిమాత్రం. Left Tumor.` |
| **LLM GT** | `Glycomet [two fifty]{250} [m g]{mg} tablet ఉంటది అదిమాత్రం. Left Tumor.` |

**What changed in each version**

| Version | Changed by | Before | After | Reason |
|---|---|---|---|---|
| Final 2une | Rule A06_PAIR_SEPARATION | `Glycemic[two` | `Glycemic [two` | SOP formatting |
| LLM 2une | LLM (gemini+gpt) | `tumor.` | `Tumor.` | diagnosis |
| Final GT | SOP correction (CASE) | `tumor` | `Tumor` | 'Left tumor' names a diagnosis; 'Left' stays capital as sentence start |
| LLM GT | LLM (gemini+gpt) | `tumor.` | `Tumor.` | diagnosis |
| LLM GT | LLM (gemini+gpt) | `Tablet` | `tablet` | everyday_word |

| Comparison | Scoring | N | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|---|
| 2une vs Final GT | raw | 10 | 4 | 3 | 0 | 7 | **70.0%** |
| 2une vs Final GT | lenient | 12 | 2 | 2 | 0 | 4 | **33.3%** |
| Final 2une vs Final GT | raw | 10 | 4 | 2 | 0 | 6 | **60.0%** |
| Final 2une vs Final GT | lenient | 12 | 2 | 2 | 0 | 4 | **33.3%** |
| LLM 2une vs Final GT | raw | 10 | 3 | 2 | 0 | 5 | **50.0%** |
| LLM 2une vs Final GT | lenient | 12 | 2 | 2 | 0 | 4 | **33.3%** |
| LLM 2une vs LLM GT | raw | 10 | 2 | 2 | 0 | 4 | **40.0%** |
| LLM 2une vs LLM GT | lenient | 12 | 2 | 2 | 0 | 4 | **33.3%** |

**2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | D | — | `Glycomet` | GT word missing in 2une |
| 2 | D | — | `[two` | GT word missing in 2une |
| 3 | D | — | `fifty]{250}` | GT word missing in 2une |
| 4 | S | `Glycemic[two` | `[m` | different word |
| 5 | S | `fifty]{250}unit` | `g]{mg}` | different word |
| 6 | S | `tablet` | `Tablet` | capitals only |
| 7 | S | `tumor.` | `Tumor.` | capitals only |

**2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `glycemic` | `glycomet` | different word |
| 2 | D | — | `m` | GT word missing in 2une |
| 3 | D | — | `g` | GT word missing in 2une |
| 4 | S | `unit` | `mg` | different word |

**Final 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `Glycemic` | `Glycomet` | different word |
| 2 | D | — | `fifty]{250}` | GT word missing in 2une |
| 3 | D | — | `[m` | GT word missing in 2une |
| 4 | S | `fifty]{250}unit` | `g]{mg}` | different word |
| 5 | S | `tablet` | `Tablet` | capitals only |
| 6 | S | `tumor.` | `Tumor.` | capitals only |

**Final 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `glycemic` | `glycomet` | different word |
| 2 | D | — | `m` | GT word missing in 2une |
| 3 | D | — | `g` | GT word missing in 2une |
| 4 | S | `unit` | `mg` | different word |

**LLM 2une vs Final GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `Glycemic` | `Glycomet` | different word |
| 2 | D | — | `fifty]{250}` | GT word missing in 2une |
| 3 | D | — | `[m` | GT word missing in 2une |
| 4 | S | `fifty]{250}unit` | `g]{mg}` | different word |
| 5 | S | `tablet` | `Tablet` | capitals only |

**LLM 2une vs Final GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `glycemic` | `glycomet` | different word |
| 2 | D | — | `m` | GT word missing in 2une |
| 3 | D | — | `g` | GT word missing in 2une |
| 4 | S | `unit` | `mg` | different word |

**LLM 2une vs LLM GT, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `Glycemic` | `Glycomet` | different word |
| 2 | D | — | `fifty]{250}` | GT word missing in 2une |
| 3 | D | — | `[m` | GT word missing in 2une |
| 4 | S | `fifty]{250}unit` | `g]{mg}` | different word |

**LLM 2une vs LLM GT, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `glycemic` | `glycomet` | different word |
| 2 | D | — | `m` | GT word missing in 2une |
| 3 | D | — | `g` | GT word missing in 2une |
| 4 | S | `unit` | `mg` | different word |

**What this shows:** The final GT capitalises `Tumor` (diagnosis), which adds 1 error to raw 2une (7). The rules separate `Glycemic [two`, giving 6. The LLM also capitalises `Tumor`, giving 5. LLM on both gives 4, because the LLM also lowercases `Tablet` in the GT so it matches 2une's `tablet`, while the final GT keeps `Tablet`. The 4 lenient errors are real: the misheard drug name (`Glycemic` vs `Glycomet`) and the dose unit (`unit` vs `[m g]{mg}`).

---

## Summary: raw WER

| Chunk | 2une vs Final GT | Final 2une vs Final GT | LLM 2une vs Final GT | LLM 2une vs LLM GT |
|---|---|---|---|---|
| TE-089 | 1/2 = 50.0% | 1/2 = 50.0% | 1/2 = 50.0% | 1/2 = 50.0% |
| GU-170 | 3/11 = 27.3% | 3/11 = 27.3% | 1/11 = 9.1% | 0/11 = 0.0% |
| TE-044 | 4/11 = 36.4% | 4/11 = 36.4% | 4/11 = 36.4% | 4/11 = 36.4% |
| TE-192 | 5/15 = 33.3% | 5/15 = 33.3% | 5/15 = 33.3% | 5/15 = 33.3% |
| GU-004 | 11/38 = 28.9% | 3/38 = 7.9% | 2/38 = 5.3% | 1/38 = 2.6% |
| TE-010 | 8/72 = 11.1% | 2/72 = 2.8% | 2/72 = 2.8% | 2/72 = 2.8% |
| TE-085 | 7/10 = 70.0% | 6/10 = 60.0% | 5/10 = 50.0% | 4/10 = 40.0% |

## Summary: lenient WER

| Chunk | 2une vs Final GT | Final 2une vs Final GT | LLM 2une vs Final GT | LLM 2une vs LLM GT |
|---|---|---|---|---|
| TE-089 | 1/2 = 50.0% | 1/2 = 50.0% | 1/2 = 50.0% | 1/2 = 50.0% |
| GU-170 | 0/11 = 0.0% | 0/11 = 0.0% | 0/11 = 0.0% | 0/11 = 0.0% |
| TE-044 | 4/11 = 36.4% | 4/11 = 36.4% | 4/11 = 36.4% | 4/11 = 36.4% |
| TE-192 | 5/18 = 27.8% | 5/18 = 27.8% | 5/18 = 27.8% | 5/18 = 27.8% |
| GU-004 | 8/38 = 21.1% | 0/38 = 0.0% | 0/38 = 0.0% | 0/38 = 0.0% |
| TE-010 | 6/72 = 8.3% | 2/72 = 2.8% | 2/72 = 2.8% | 2/72 = 2.8% |
| TE-085 | 4/12 = 33.3% | 4/12 = 33.3% | 4/12 = 33.3% | 4/12 = 33.3% |

**Totals over these 7 chunks (errors):**

| | 2une vs Final GT | Final 2une vs Final GT | LLM 2une vs Final GT | LLM 2une vs LLM GT |
|---|---|---|---|---|
| Raw | 39 | 24 | 20 | 17 |
| Lenient | 28 | 16 | 16 | 16 |

- **The rules do most of the work** (39 → 24 raw, 28 → 16 lenient), mainly by joining word + suffix the same way the final GT does.
- **The LLM only changes capital letters**, so it lowers raw WER (24 → 20) but never lenient WER (16 stays 16).
- **The LLM sometimes disagrees with the final GT** (`Injection`, `Tablet`): it lowercases terms that the final GT keeps capitalised. That is why "LLM on both" looks best but is not scored against the agreed reference.
- **The 16 errors left in lenient are real word differences** (`ah`/`uh`, `<is>`, misheard words, word order). Only the audio can settle them.
