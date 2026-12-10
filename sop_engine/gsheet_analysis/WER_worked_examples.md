# WER worked examples

**Data:** real chunks from the batch-1 QC sheet. The GT used is the sheet GT with the human-review fixes applied.

## How WER is calculated

$$\text{WER} = \frac{S + D + I}{N} \times 100$$

| Symbol | Meaning |
|---|---|
| **N** | Number of words in the **reference** (GT). A word is anything between spaces. |
| **S** (substitution) | A GT word that 2une wrote differently |
| **D** (deletion) | A GT word that 2une is missing |
| **I** (insertion) | An extra word in 2une that the GT does not have |

1. **Split** both texts into words at spaces.
2. **Align** the two word lists with the fewest possible changes (word-level edit distance). Each change is one S, D or I.
3. **Add up across all chunks**, then divide: total errors ÷ total GT words. For the baseline on the 240 usable chunks this is 792 / 8,082 = **9.80%**. It is not an average of per-chunk WERs, so a 2-word chunk counts far less than a 70-word one.

| Scoring | What is compared |
|---|---|
| **Raw** | Words exactly as written: `ah,` ≠ `ah`, `doctor` ≠ `Doctor`. |
| **Lenient** | Both sides lowercased and punctuation replaced by spaces first. Only the words count. N can grow (`[B P]{BP}` → `b p bp`). |
| **Baseline** | 2une vs GT, nothing changed on either side. |
| **Rules on both** | The Tier A SOP formatting rules are run on 2une **and** the GT first, then scored the same way. |

**Filler rule used in this document:** the filler `ah` is always written `uh` (rule `AH_TO_UH`, both languages, any position, on both sides). This extends the engine's Gujarati-only, mid-sentence `ah` → `uh` rule.

In the tables, `<is>` is the SOP tag for speech the annotator could not make out.

---

## 1. One wrong word: TE-089 (Telugu)

| Text | |
|---|---|
| **2une** | `Okay, అలాగజెప్.` |
| **GT** | `Okay, <is>` |
| **2une after rules** | `Okay, అలాగజెప్.` |
| **GT after rules** | `Okay, <is>.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| GT | A27_FINAL_STOP | `<is>` | `<is>.` |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| Baseline, lenient | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| Rules on both, raw | 2 | 1 | 0 | 0 | 1 | **50.0%** |
| Rules on both, lenient | 2 | 1 | 0 | 0 | 1 | **50.0%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్.` | `<is>` | different word |

**Baseline, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్` | `is` | different word |

**Rules on both, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్.` | `<is>.` | different word |

**Rules on both, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `అలాగజెప్` | `is` | different word |

**What this shows:** The only difference is a word the annotator could not make out (`<is>`). A 2-word chunk gives an extreme WER, but it adds only 2 words to the corpus total, so its effect on the overall number is tiny.

---

## 2. Capitals only: GU-170 (Gujarati)

| Text | |
|---|---|
| **2une** | `દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **GT** | `દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **2une after rules** | `દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |
| **GT after rules** | `દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| both | — | no rule fired | — |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| Baseline, lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |
| Rules on both, raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| Rules on both, lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `injection,` | `Injection,` | capitals only |
| 2 | S | `steroid,` | `Steroid,` | capitals only |
| 3 | S | `physiotherapy,` | `Physiotherapy,` | capitals only |
| 4 | S | `machine` | `Machine` | capitals only |

**Baseline, lenient: error list**

No errors.

**Rules on both, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `injection,` | `Injection,` | capitals only |
| 2 | S | `steroid,` | `Steroid,` | capitals only |
| 3 | S | `physiotherapy,` | `Physiotherapy,` | capitals only |
| 4 | S | `machine` | `Machine` | capitals only |

**Rules on both, lenient: error list**

No errors.

**What this shows:** Every error is a capital letter on a medical term. Raw WER counts them; lenient WER (lowercased) does not, so it is 0%. No Tier A rule decides medical-term capitals, so rules on both sides do not change anything here.

---

## 3. Filler sound: TE-044 (Telugu)

| Text | |
|---|---|
| **2une** | `<is> ah, ah, ah, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, ah.` |
| **GT** | `<is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.` |
| **2une after rules** | `<is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.` |
| **GT after rules** | `<is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| 2une | AH_TO_UH | `ah,` | `uh,` |
| 2une | AH_TO_UH | `ah,` | `uh,` |
| 2une | AH_TO_UH | `ah,` | `uh,` |
| 2une | AH_TO_UH | `ah.` | `uh.` |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| Baseline, lenient | 11 | 4 | 0 | 0 | 4 | **36.4%** |
| Rules on both, raw | 11 | 0 | 0 | 0 | 0 | **0.0%** |
| Rules on both, lenient | 11 | 0 | 0 | 0 | 0 | **0.0%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah,` | `uh,` | different word |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `ah.` | `uh.` | different word |

**Baseline, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |
| 3 | S | `ah` | `uh` | different word |
| 4 | S | `ah` | `uh` | different word |

**Rules on both, raw: error list**

No errors.

**Rules on both, lenient: error list**

No errors.

**What this shows:** In the baseline, `ah` vs `uh` are different words, so all 4 count in raw and lenient. The filler rule turns every `ah` into `uh` on both sides, so the 2une fillers now match the GT and WER drops from 36.4% to 0%.

---

## 4. All three error types (S, D, I): TE-192 (Telugu)

| Text | |
|---|---|
| **2une** | `Bhavani. Bhavani K. ah మీది అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. Sir hmm పంపిస్తాం sir.` |
| **GT** | `Bhavani. Bhavani K. <is> అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. hmm. Sir పంపిస్తాం అండి.` |
| **2une after rules** | `Bhavani. Bhavani K. uh మీది అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. Sir hmm పంపిస్తాం sir.` |
| **GT after rules** | `Bhavani. Bhavani K. <is> అయిపోయింది. [B P]{BP} [one ten by sixty]{110/60}. hmm. Sir పంపిస్తాం అండి.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| 2une | AH_TO_UH | `ah` | `uh` |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 15 | 2 | 1 | 2 | 5 | **33.3%** |
| Baseline, lenient | 18 | 2 | 1 | 2 | 5 | **27.8%** |
| Rules on both, raw | 15 | 2 | 1 | 2 | 5 | **33.3%** |
| Rules on both, lenient | 18 | 2 | 1 | 2 | 5 | **27.8%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `<is>` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm.` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir.` | `అండి.` | different word |

**Baseline, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `is` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir` | `అండి` | different word |

**Rules on both, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `uh` | `<is>` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm.` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir.` | `అండి.` | different word |

**Rules on both, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `uh` | `is` | different word |
| 2 | I | `మీది` | — | extra word in 2une |
| 3 | D | — | `hmm` | GT word missing in 2une |
| 4 | I | `hmm` | — | extra word in 2une |
| 5 | S | `sir` | `అండి` | different word |

**What this shows:** `hmm` sits in a different place (before `Sir` in the GT, after it in 2une), which costs 2 errors: one D and one I. The filler rule turns 2une's `ah` into `uh`, but the GT has `<is>` there, so it is still 1 substitution. Lenient N is larger because `[B P]{BP}` and `[one ten by sixty]{110/60}` split into more words once punctuation is removed.

---

## 5. Joined vs split words, and what the rules fix: GU-004 (Gujarati)

| Text | |
|---|---|
| **2une** | `પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય,  hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm.  અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ part માં paralysis થવાનો risk રહેતું હોય છે.` |
| **GT** | `પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય. hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.` |
| **2une after rules** | `પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય, hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vesselમાંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં paralysis થવાનો risk રહેતું હોય છે.` |
| **GT after rules** | `પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય. hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vesselમાંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| 2une | A01_WS_COLLAPSE | `hmm.␣␣અને` | `hmm. અને` |
| 2une | A01_WS_COLLAPSE | `થાય,␣␣hmm` | `થાય, hmm` |
| 2une | A15_JOIN_LATIN_SUFFIX | `part માં` | `partમાં` |
| 2une | A15_JOIN_LATIN_SUFFIX | `vessel માંથી` | `vesselમાંથી` |
| 2une | A17_JOIN_GU_NATIVE | `ભાગ માં` | `ભાગમાં` |
| 2une | A17_JOIN_GU_NATIVE | `દર્દીઓ માં` | `દર્દીઓમાં` |
| GT | A15_JOIN_LATIN_SUFFIX | `vessel માંથી` | `vesselમાંથી` |
| GT | A17_JOIN_GU_NATIVE | `ભાગ માં` | `ભાગમાં` |
| GT | A17_JOIN_GU_NATIVE | `દર્દીઓ માં` | `દર્દીઓમાં` |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 41 | 3 | 0 | 1 | 4 | **9.8%** |
| Baseline, lenient | 41 | 1 | 0 | 1 | 2 | **4.9%** |
| Rules on both, raw | 38 | 2 | 0 | 0 | 2 | **5.3%** |
| Rules on both, lenient | 38 | 0 | 0 | 0 | 0 | **0.0%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `થાય,` | `થાય.` | punctuation only |
| 2 | S | `part` | `partમાં` | different word |
| 3 | S | `માં` | `Paralysis` | different word |
| 4 | I | `paralysis` | — | extra word in 2une |

**Baseline, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `part` | `partમાં` | different word |
| 2 | I | `માં` | — | extra word in 2une |

**Rules on both, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `થાય,` | `થાય.` | punctuation only |
| 2 | S | `paralysis` | `Paralysis` | capitals only |

**Rules on both, lenient: error list**

No errors.

**What this shows:** The GT joined `partમાં` but 2une wrote `part માં`. That one join difference costs 3 errors (2 S + 1 I) because the alignment shifts. The rules join every word + suffix on **both** sides (`દર્દીઓમાં`, `ભાગમાં`, `vesselમાંથી`, `partમાં`). The GT itself had 3 of those split, against the SOP, so N drops from 41 to 38. What is left is one comma vs full stop and one capital, so lenient WER becomes 0%.

---

## 6. A long chunk: TE-010 (Telugu)

| Text | |
|---|---|
| **2une** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. Umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? Umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **GT** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **2une after rules** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |
| **GT after rules** | `అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| 2une | A12_FILLER_LOWER | `గదా? Umm.` | `గదా? umm.` |
| 2une | A12_FILLER_LOWER | `ఉంది. Umm.` | `ఉంది. umm.` |
| 2une | A15_JOIN_LATIN_SUFFIX | `Slow గా` | `Slowగా` |
| 2une | A15_JOIN_LATIN_SUFFIX | `Ultrasound లో` | `Ultrasoundలో` |
| 2une | AH_TO_UH | `ah,` | `uh,` |
| 2une | AH_TO_UH | `ah,` | `uh,` |
| GT | A15_JOIN_LATIN_SUFFIX | `Slow గా` | `Slowగా` |
| GT | A15_JOIN_LATIN_SUFFIX | `Ultrasound లో` | `Ultrasoundలో` |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 74 | 4 | 0 | 0 | 4 | **5.4%** |
| Baseline, lenient | 74 | 2 | 0 | 0 | 2 | **2.7%** |
| Rules on both, raw | 72 | 0 | 0 | 0 | 0 | **0.0%** |
| Rules on both, lenient | 72 | 0 | 0 | 0 | 0 | **0.0%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `Umm.` | `umm.` | capitals only |
| 2 | S | `ah,` | `uh,` | different word |
| 3 | S | `ah,` | `uh,` | different word |
| 4 | S | `Umm.` | `umm.` | capitals only |

**Baseline, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `ah` | `uh` | different word |
| 2 | S | `ah` | `uh` | different word |

**Rules on both, raw: error list**

No errors.

**Rules on both, lenient: error list**

No errors.

**What this shows:** The rules lowercase fillers on both sides, which removes the 2 `Umm.` vs `umm.` errors. They also join `Ultrasound లో` and `Slow గా` on both sides, so N drops from 74 to 72. The filler rule turns the 2 `ah` into `uh`, which removes the last 2 errors, so WER reaches 0%.

---

## 7. Messy bracket notation: TE-085 (Telugu)

| Text | |
|---|---|
| **2une** | `Glycemic[two fifty]{250}unit tablet ఉంటది అదిమాత్రం. Left tumor.` |
| **GT** | `Glycomet [two fifty]{250} [m g]{mg} Tablet ఉంటది అదిమాత్రం. Left tumor.` |
| **2une after rules** | `Glycemic [two fifty]{250}unit tablet ఉంటది అదిమాత్రం. Left tumor.` |
| **GT after rules** | `Glycomet [two fifty]{250} [m g]{mg} Tablet ఉంటది అదిమాత్రం. Left tumor.` |

**What the rules changed**

| Side | Rule | Before | After |
|---|---|---|---|
| 2une | A06_PAIR_SEPARATION | `Glycemic[two` | `Glycemic [two` |

| Scoring | N (GT words) | S | D | I | Errors | WER |
|---|---|---|---|---|---|---|
| Baseline, raw | 10 | 3 | 3 | 0 | 6 | **60.0%** |
| Baseline, lenient | 12 | 2 | 2 | 0 | 4 | **33.3%** |
| Rules on both, raw | 10 | 3 | 2 | 0 | 5 | **50.0%** |
| Rules on both, lenient | 12 | 2 | 2 | 0 | 4 | **33.3%** |

**Baseline, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | D | — | `Glycomet` | GT word missing in 2une |
| 2 | D | — | `[two` | GT word missing in 2une |
| 3 | D | — | `fifty]{250}` | GT word missing in 2une |
| 4 | S | `Glycemic[two` | `[m` | different word |
| 5 | S | `fifty]{250}unit` | `g]{mg}` | different word |
| 6 | S | `tablet` | `Tablet` | capitals only |

**Baseline, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `glycemic` | `glycomet` | different word |
| 2 | D | — | `m` | GT word missing in 2une |
| 3 | D | — | `g` | GT word missing in 2une |
| 4 | S | `unit` | `mg` | different word |

**Rules on both, raw: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `Glycemic` | `Glycomet` | different word |
| 2 | D | — | `fifty]{250}` | GT word missing in 2une |
| 3 | D | — | `[m` | GT word missing in 2une |
| 4 | S | `fifty]{250}unit` | `g]{mg}` | different word |
| 5 | S | `tablet` | `Tablet` | capitals only |

**Rules on both, lenient: error list**

| # | Type | 2une word | GT word | Why it counts |
|---|---|---|---|---|
| 1 | S | `glycemic` | `glycomet` | different word |
| 2 | D | — | `m` | GT word missing in 2une |
| 3 | D | — | `g` | GT word missing in 2une |
| 4 | S | `unit` | `mg` | different word |

**What this shows:** 2une glued words onto the brackets (`Glycemic[two`, `fifty]{250}unit`), so almost nothing lines up in raw. The rules separate `Glycemic [two`, which removes 1 error. Lenient shows the real differences: `glycemic` vs `glycomet` (a misheard drug name) and `unit` vs `mg`.

---

## Summary of all examples

| Chunk | Baseline raw | Baseline lenient | Rules on both, raw | Rules on both, lenient |
|---|---|---|---|---|
| TE-089 | 1/2 = 50.0% | 1/2 = 50.0% | 1/2 = 50.0% | 1/2 = 50.0% |
| GU-170 | 4/11 = 36.4% | 0/11 = 0.0% | 4/11 = 36.4% | 0/11 = 0.0% |
| TE-044 | 4/11 = 36.4% | 4/11 = 36.4% | 0/11 = 0.0% | 0/11 = 0.0% |
| TE-192 | 5/15 = 33.3% | 5/18 = 27.8% | 5/15 = 33.3% | 5/18 = 27.8% |
| GU-004 | 4/41 = 9.8% | 2/41 = 4.9% | 2/38 = 5.3% | 0/38 = 0.0% |
| TE-010 | 4/74 = 5.4% | 2/74 = 2.7% | 0/72 = 0.0% | 0/72 = 0.0% |
| TE-085 | 6/10 = 60.0% | 4/12 = 33.3% | 5/10 = 50.0% | 4/12 = 33.3% |

## What counts as an error

| Situation | Raw | Lenient |
|---|---|---|
| Different word (`ah` → `uh`, `Glycemic` → `Glycomet`) | 1 error | 1 error |
| Capitals only (`doctor` → `Doctor`) | 1 error | 0 |
| Punctuation only (`થાય,` → `થાય.`) | 1 error | 0 |
| Joined vs split (`part માં` vs `partમાં`) | 2 or more errors | 2 or more errors, until the rules join both sides |
| Same word in a different position | 2 errors (1 D + 1 I) | 2 errors |
| Missing or extra word | 1 error | 1 error |
