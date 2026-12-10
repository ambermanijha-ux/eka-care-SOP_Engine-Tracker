# Run i12_clause
Engine on dev (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 40 | 39 | 79 |
| SOP_coverage | 0.750 | 0.853 | 0.810 |
| SOP_fix_rate | 0.625 | 0.500 | 0.552 |
| SOP_RER | 0.042 | 0.220 | 0.133 |
| edit_P | 0.469 | 0.630 | 0.542 |
| edit_R | 0.625 | 0.500 | 0.552 |
| edit_F1 | 0.536 | 0.557 | 0.547 |
| identity_rate | 0.556 | 0.900 | 0.679 |
| identity_rate_lenient | 0.611 | 1.000 | 0.750 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 10.000 | 15.385 | 12.658 |
| plain_WER | 0.025 | 0.019 | 0.022 |
| mWER | 0.179 | 0.096 | 0.129 |
| PER | 0.031 | 0.055 | 0.043 |
| lint_remaining | 8 | 5 | 13 |
| verdict_acc_sop | 0.600 | 0.667 | 0.633 |
| verdict_macroF1_sop | 0.636 | 0.448 | 0.634 |
| verdict_acc_reviewer | 0.450 | 0.538 | 0.494 |
| cost_per_row | 0.027 | 0.026 | 0.027 |
| latency_per_row | 15.013 | 14.556 | 14.788 |
| plain_WER (input) | 0.021 | 0.022 | 0.021 |
| mWER (input) | 0.193 | 0.160 | 0.173 |
| PER (input) | 0.034 | 0.077 | 0.055 |
| lint_remaining (input) | 24 | 32 | 56 |

## Coverage (QC buckets): an SOP error counts as covered if fixed, or suggested/flagged at its place
| lang | bucket | n | fixed | suggested/flagged | missed | fix rate | coverage |
|---|---|---|---|---|---|---|---|
| gu | code | 19 | 13 | 2 | 4 | 0.684 | 0.789 |
| gu | llm | 5 | 2 | 1 | 2 | 0.400 | 0.600 |
| gu | audio_flag | 0 | 0 | 0 | 0 | - | - |
| gu | sop | 24 | 15 | 3 | 6 | 0.625 | 0.750 |
| gu | suggestions: at an SOP error | 18 | 5 | | | | 0.278 |
| gu | flags: at an SOP error | 28 | 0 | | | | 0.000 |
| te | code | 20 | 15 | 3 | 2 | 0.750 | 0.900 |
| te | llm | 14 | 2 | 9 | 3 | 0.143 | 0.786 |
| te | audio_flag | 7 | 0 | 7 | 0 | 0.000 | 1.000 |
| te | sop | 34 | 17 | 12 | 5 | 0.500 | 0.853 |
| te | suggestions: at an SOP error | 18 | 12 | | | | 0.667 |
| te | flags: at an SOP error | 57 | 22 | | | | 0.386 |
| all | code | 39 | 28 | 5 | 6 | 0.718 | 0.846 |
| all | llm | 19 | 4 | 10 | 5 | 0.211 | 0.737 |
| all | audio_flag | 7 | 0 | 7 | 0 | 0.000 | 1.000 |
| all | sop | 58 | 32 | 15 | 11 | 0.552 | 0.810 |
| all | suggestions: at an SOP error | 36 | 17 | | | | 0.472 |
| all | flags: at an SOP error | 85 | 22 | | | | 0.259 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 9 | 7 | 10 | 0.562 | 0.474 |
| Caps | 5 | 5 | 10 | 0.500 | 0.333 |
| combined word | 6 | 13 | 0 | 0.316 | 1.000 |
| Extra space | 8 | 0 | 0 | 1.000 | 1.000 |
| Double Representation | 2 | 1 | 1 | 0.667 | 0.667 |
| Comma missed | 0 | 0 | 2 | - | 0.000 |
| Spell error | 1 | 0 | 1 | 1.000 | 0.500 |
| OTHER | 0 | 1 | 0 | 0.000 | - |
| Punctuation | 0 | 0 | 1 | - | 0.000 |
| Spacing | 1 | 0 | 0 | 1.000 | 1.000 |
| code switch | 0 | 0 | 1 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.372 R=0.457 F1=0.410
| category | tp | fp | fn |
|---|---|---|---|
| caps | 3 | 5 | 2 |
| double_rep | 2 | 1 | 0 |
| filler | 6 | 3 | 7 |
| punct | 0 | 0 | 9 |
| spacing | 4 | 14 | 0 |
| spell | 1 | 4 | 1 |

## 15 worst rows
### row 51 (gu, minor) ed_in=7 ed_out=4 fp=3 fn=2 verdict gold/eng=major/minor
- **input**: એ તારું ઊંઘ depression, anxiety એ બધું psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP} ના doctor [B P]{BP} મપાવે છે ઘરે?
- **output**: એ તારું ઊંઘ Depression, Anxiety એ બધું Psychiatrist can handle. Blood pressureની દેવા તારે [B P]{BP}ના doctor [B P]{BP} મપાવે છે ઘરે?
- **sop_target**: એ તારું ઊંઘ, Depression, Anxiety એ બધું Psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP}ના doctor, [B P]{BP} મપાવે છે ઘરે?
- **edits**: [["CAPS_MEDICAL", "depression", "Depression"], ["CAPS_MEDICAL", "anxiety", "Anxiety"], ["CAPS_MEDICAL", "psychiatrist", "Psychiatrist"], ["SUFFIX_JOIN_BRACKET", "[B P]{BP} ના", "[B P]{BP}ના"], ["SUFFIX_JOIN_ENGLISH", "pressure ની", "pressureની"]]
- **judge**: []

### row 11 (gu, minor) ed_in=1 ed_out=4 fp=2 fn=0 verdict gold/eng=minor/minor
- **input**: Correct. પણ બે ત્રણ વર્ષ થી આવું situation ચાલુ છે? હા, ચાલુ જ છે. Overall તમને એમ લાગે છે થોડું, થોડું worse જેવું, like stiffness જેવું વધારે જેવું લાગે છે? hmm. over the last થોડા months? અને મને શું [T V]{TV} કરતા આમાં બધી બે એક બે serial ને બધું પછી મને એમ થાય મેં આ mobile પકડ્યો હશે, એનાથી પછી stand લઈ આવી ને એના પર મૂકીને કરું.
- **output**: Correct. પણ બે ત્રણ વર્ષથી આવું situation ચાલુ છે? હા, ચાલુ જ છે. Overall તમને એમ લાગે છે થોડું, થોડું worse જેવું, like stiffness જેવું વધારે જેવું લાગે છે? hmm. Over the last થોડા months? અને મને શું [T V]{TV} કરતા આમાં બધી બે એક બે serialને બધું પછી મને એમ થાય મેં આ mobile પકડ્યો હશે, એનાથી પછી stand લઈ આવી ને એના પર મૂકીને કરું.
- **sop_target**: Correct. પણ બે ત્રણ વર્ષ થી આવું situation ચાલુ છે? હા, ચાલુ જ છે. Overall તમને એમ લાગે છે થોડું, થોડું worse જેવું, like stiffness જેવું વધારે જેવું લાગે છે? hmm. Over the last થોડા months? અને મને શું [T V]{TV} કરતા આમાં બધી બે એક બે serial ને બધું પછી મને એમ થાય મેં આ mobile પકડ્યો હશે, એનાથી પછી stand લઈ આવી ને એના પર મૂકીને કરું.
- **edits**: [["SENT_START_CAP", ". over", ". Over"], ["SUFFIX_JOIN_ENGLISH", "serial ને", "serialને"], ["SUFFIX_JOIN_NATIVE", "વર્ષ થી", "વર્ષથી"]]
- **judge**: []

### row 125 (gu, correct) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: અને એક જ light ચાલુ નહી થતી, તો possible છે, bulb ઉડી ગયો હોય, તો એના માટે આપણે technician ને તો બોલાવીએ નહી. So, આ બધું step by step, step by step જતું હોય. Same વસ્તુ medical માં હોય.
- **output**: અને એક જ light ચાલુ નહી થતી, તો possible છે, bulb ઉડી ગયો હોય, તો એના માટે આપણે technicianને તો બોલાવીએ નહી. So, આ બધું step by step, step by step જતું હોય. Same વસ્તુ medicalમાં હોય.
- **sop_target**: અને એક જ light ચાલુ નહી થતી, તો possible છે, bulb ઉડી ગયો હોય, તો એના માટે આપણે technician ને તો બોલાવીએ નહી. So, આ બધું step by step, step by step જતું હોય. Same વસ્તુ medical માં હોય.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "medical માં", "medicalમાં"], ["SUFFIX_JOIN_ENGLISH", "technician ને", "technicianને"]]
- **judge**: []

### row 198 (gu, major) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: એ [બે હજાર બાવીસ]{2022}નો જયોને હમણા બતાવ્યો એ, એ તો [C T scan]{CT scan} છે. [M R I]{MRI} નથી. [M R I]{MRI} નથી. [M R I]{MRI} કરાવેલો નથી. [C T scan]{CT scan} માં ગાંઠ ના દેખાય. [C T scan]{CT scan} માં ખાલી દેખાય કે operation થયેલું છે. ગાંઠ ના દેખાય.
- **output**: એ [બે હજાર બાવીસ]{2022}નો જયોને હમણા બતાવ્યો એ, એ તો [C T scan]{CT scan} છે. [M R I]{MRI} નથી. [M R I]{MRI} નથી. [M R I]{MRI} કરાવેલો નથી. [C T scan]{CT scan}માં ગાંઠ ના દેખાય. [C T scan]{CT scan}માં ખાલી દેખાય કે operation થયેલું છે. ગાંઠ ના દેખાય.
- **sop_target**: એ [બે હજાર બાવીસ]{2022}નો જયોને હમણા બતાવ્યો એ, એ તો [C T scan]{CT scan} છે. [M R I]{MRI} નથી. [M R I]{MRI} નથી. [M R I]{MRI} કરાવેલો નથી. [C T scan]{CT scan} માં ગાંઠ ના દેખાય. [C T scan]{CT scan} માં ખાલી દેખાય કે operation થયેલું છે. ગાંઠ ના દેખાય.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[C T scan]{CT scan} માં", "[C T scan]{CT scan}માં"], ["SUFFIX_JOIN_BRACKET", "[C T scan]{CT scan} માં", "[C T scan]{CT scan}માં"]]
- **judge**: []

### row 220 (te, minor) ed_in=4 ed_out=4 fp=2 fn=0 verdict gold/eng=minor/minor
- **input**: అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. Umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? Umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.
- **output**: అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasoundలో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slowగా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.
- **sop_target**: అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.
- **edits**: [["FILLER_LOWERCASE", "Umm", "umm"], ["FILLER_LOWERCASE", "Umm", "umm"], ["SUFFIX_JOIN_ENGLISH", "Slow గా", "Slowగా"], ["SUFFIX_JOIN_ENGLISH", "Ultrasound లో", "Ultrasoundలో"], ["FILLER_AH_EH", "ah", "uh"], ["FILLER_AH_EH", "ah", "uh"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound is preceded by 'So,' and followed by another 'ah' and 'అది ఉంది అంటే', indicating the speaker is pausing to think while continuing their sentence."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The marked sound is preceded by 'So, ah' and followed by 'అది ఉంది అంటే', indicating the speaker is hesitating and searching for words rather than answering a question."]]

### row 333 (te, minor) ed_in=5 ed_out=5 fp=1 fn=1 verdict gold/eng=minor/minor
- **input**: ah అంటే ఈ bone విరిగింది కదా ఇక్కడ umm ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో umm అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **output**: uh అంటే ఈ bone విరిగింది కదా ఇక్కడ umm ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో umm అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **sop_target**: ఆ అంటే ఈ bone విరిగింది కదా ఇక్కడ. umm. ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో. umm. అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **edits**: [["FILLER_AH_EH", "ah", "uh"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The marked sound 'ah' is used at the very beginning of the explanation before 'అంటే' (meaning/I mean) as a filler while starting the sentence."]]

### row 383 (te, minor) ed_in=3 ed_out=4 fp=2 fn=1 verdict gold/eng=minor/major
- **input**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ah శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh  okay.
- **output**: And [Disperzyme C D]{Disperzyme CD} morning, evening five daysఉ. uh శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh okay.
- **sop_target**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ఆ, శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh okay.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["FILLER_AH_EH", "ah", "uh"], ["DOUBLE_REP_DRUG_LETTERS", "Disperzyme [C D]{CD}", "[Disperzyme C D]{Disperzyme CD}"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound ⟦ah⟧ occurs as a filler/hesitation as the doctor transitions from explaining the medication timing to listing dietary restrictions."]]

### row 61 (gu, minor) ed_in=5 ed_out=5 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના ના. ઊંઘ કેવી છે હવે? દવા લો છો એ જ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવે જ છે.
- **output**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના ના. ઊંઘ કેવી છે હવે? દવા લો છો એ જ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવે જ છે.
- **sop_target**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના, ના. ઊંઘ કેવી છે હવે? દવા લો છો એજ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવેજ છે.
- **edits**: []
- **judge**: []

### row 305 (te, minor) ed_in=4 ed_out=3 fp=2 fn=1 verdict gold/eng=minor/minor
- **input**: Hello Usha, ah ah లేదు, ఎంత డో?  లేదు madam. ah అదే వాడుతున్నాను madam dose ఎం తగ్గించలేదు. ఈసారీ Triglycerides కొంచం పెరిగాయి మీకు last time [ninety]{90} ఉండే అనుకుంటాను, ఇపుడు [one sixty nine]{169} ఉంది, ఏమన్నా fried foodఉ  అవేమన్నా తీస్కుంటున్నారా?
- **output**: Hello Usha, uh uh లేదు, ఎంత డో? లేదు madam. ఆ అదే వాడుతున్నాను madam dose ఎం తగ్గించలేదు. ఈసారీ Triglycerides కొంచం పెరిగాయి మీకు last time [ninety]{90} ఉండే అనుకుంటాను, ఇపుడు [one sixty nine]{169} ఉంది, ఏమన్నా fried foodఉ అవేమన్నా తీస్కుంటున్నారా?
- **sop_target**: Hello Usha, ఆ ఆ లేదు, ఎంత డో?  లేదు madam. ah అదే వాడుతున్నాను madam dose ఎం తగ్గించలేదు. ఈసారీ Triglycerides కొంచం పెరిగాయి మీకు last time [ninety]{90} ఉండే అనుకుంటాను, ఇపుడు [one sixty nine]{169} ఉంది, ఏమన్నా fried foodఉ  అవేమన్నా తీస్కుంటున్నారా?
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"], ["FILLER_AH_EH", "ah", "uh"], ["FILLER_AH_EH", "ah", "uh"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound ⟦ah⟧ occurs right after a greeting 'Hello Usha' and before 'ah లేదు', serving as a hesitation or filler sound as the speaker pauses to formulate their response."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound ⟦ah⟧ is followed by 'అదే వాడుతున్నాను madam' (yes, I am using the same, madam), indicating it is an affirmation meaning 'yes'."]]

### row 327 (te, minor) ed_in=2 ed_out=2 fp=2 fn=2 verdict gold/eng=minor/minor
- **input**: You are either right or wrong, good or bad. No difference in differences షెగ్. Grey అన్నది ah vacabulalyలో ah vocabularyలో లేదు.
- **output**: You are either right or wrong, good or bad. No difference in differences షెగ్. Grey అన్నది uh vacabulalyలో uh vocabularyలో లేదు.
- **sop_target**: You are either right or wrong, good or bad. No difference in differences షెగ్. Grey అన్నది ఆ vacabulalyలో ఆ vocabularyలో లేదు.
- **edits**: [["FILLER_AH_EH", "ah", "uh"], ["FILLER_AH_EH", "ah", "uh"]]
- **judge**: []

### row 48 (gu, minor) ed_in=6 ed_out=2 fp=1 fn=0 verdict gold/eng=minor/minor
- **input**: કેટલાક દિવસ થી માસિક નથી આવતા? અચ્છા, બે દિવસ થી માસિક નથી આવતા અને uh, બહુ time થી બહુ વધારે માસિક આવતા હતા. બે દિવસ થી બંધ થયા છે. uh, લોહી ઘટી ગયું છે, નબળાઈ આવે છે, બહુ જ પેઢુંમાં બહુ જ દુખાવો થઈ સફેદ પાણી પડે છે.
- **output**: કેટલાક દિવસથી માસિક નથી આવતા? અચ્છા, બે દિવસથી માસિક નથી આવતા અને uh, બહુ timeથી બહુ વધારે માસિક આવતા હતા. બે દિવસથી બંધ થયા છે. uh, લોહી ઘટી ગયું છે, નબળાઈ આવે છે, બહુ જ પેઢુંમાં બહુ જ દુખાવો થઈ સફેદ પાણી પડે છે.
- **sop_target**: કેટલાક દિવસથી માસિક નથી આવતા? અચ્છા, બે દિવસથી માસિક નથી આવતા અને uh, બહુ time થી બહુ વધારે માસિક આવતા હતા. બે દિવસથી બંધ થયા છે. uh, લોહી ઘટી ગયું છે, નબળાઈ આવે છે, બહુ જ પેઢુંમાં બહુ જ દુખાવો થઈ સફેદ પાણી પડે છે.
- **edits**: [["SUFFIX_JOIN_NATIVE", "દિવસ થી", "દિવસથી"], ["SUFFIX_JOIN_ENGLISH", "time થી", "timeથી"], ["SUFFIX_JOIN_NATIVE", "દિવસ થી", "દિવસથી"], ["SUFFIX_JOIN_NATIVE", "દિવસ થી", "દિવસથી"]]
- **judge**: []

### row 118 (gu, correct) ed_in=3 ed_out=2 fp=1 fn=1 verdict gold/eng=minor/minor
- **input**: ah, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બેtime જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **output**: ah, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. Tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બે time જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **sop_target**: ah, tablet છે ને Ceftum છે ને [પાનસો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બે time જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **edits**: [["SENT_START_CAP", ". tablet", ". Tablet"], ["SPLIT_EXCEPTIONS", "બેtime", "બે time"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "હા", "reject", "The word 'ah' in this context functions as a hesitation or filler sound before starting the sentence, rather than a clear 'yes' or acknowledgement."]]

### row 126 (gu, correct) ed_in=0 ed_out=2 fp=1 fn=0 verdict gold/eng=correct/minor
- **input**: અત્યારે તમારું જે stage છે, તમે [stage three]{Stage 3} તરફ જઈ રહ્યા છો, એટલે તમારું આગળથી જે angles છે, બંને deep થઈ રહ્યા છે અને વચ્ચેથી માથાના central, crown portionમાંથી પણ વાળ ઓછા થઈ રહ્યા છે. Right? એટલે દવાથી આપણે આને stop કરી શકીએ અને થોડું reversal પણ આપણે કરી શકીએ. જો માનો તમે દવા નથી કરતા, તો આ વસ્તુ આગળ progress થશે અને આખી ટાલ ભવિષ્યના અંદર આવતા સાત થી દસ વર્ષના અંદર પડી જશે. એટલે અમુક.
- **output**: અત્યારે તમારું જે stage છે, તમે [stage three]{Stage 3} તરફ જઈ રહ્યા છો, એટલે તમારું આગળથી જે angles છે, બંને deep થઈ રહ્યા છે અને વચ્ચેથી માથાના central, crown portionમાંથી પણ વાળ ઓછા થઈ રહ્યા છે. Right? એટલે દવાથી આપણે આને stop કરી શકીએ અને થોડું reversal પણ આપણે કરી શકીએ. જો માનો તમે દવા નથી કરતા, તો આ વસ્તુ આગળ progress થશે અને આખી ટાલ ભવિષ્યના અંદર આવતા સાતથી દસ વર્ષના અંદર પડી જશે. એટલે અમુક.
- **sop_target**: અત્યારે તમારું જે stage છે, તમે [stage three]{Stage 3} તરફ જઈ રહ્યા છો, એટલે તમારું આગળથી જે angles છે, બંને deep થઈ રહ્યા છે અને વચ્ચેથી માથાના central, crown portionમાંથી પણ વાળ ઓછા થઈ રહ્યા છે. Right? એટલે દવાથી આપણે આને stop કરી શકીએ અને થોડું reversal પણ આપણે કરી શકીએ. જો માનો તમે દવા નથી કરતા, તો આ વસ્તુ આગળ progress થશે અને આખી ટાલ ભવિષ્યના અંદર આવતા સાત થી દસ વર્ષના અંદર પડી જશે. એટલે અમુક.
- **edits**: [["SUFFIX_JOIN_NATIVE", "સાત થી", "સાતથી"]]
- **judge**: []

### row 163 (gu, minor) ed_in=4 ed_out=3 fp=0 fn=3 verdict gold/eng=minor/minor
- **input**: દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **output**: દવા, injection, Steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **sop_target**: દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **edits**: [["CAPS_MEDICAL", "steroid", "Steroid"]]
- **judge**: []

### row 173 (gu, correct) ed_in=0 ed_out=2 fp=1 fn=0 verdict gold/eng=correct/minor
- **input**: જો હવે બંને આંખમાં આજ સવારથી જ જાંખુ દેખાયું. બે ત્રણ possibility હોય. એક તો આંખનું pressure અચાનક વધી જાય તો. પણ આંખનું pressure એકદમ normal છે. બંને આંખમાં [બાર]{12} અને [તેર]{13} એવી રીતે pressure, જમણી આંખ right eyeમાં [બાર]{12} છે, left eye માં [તેર]{13} છે. બીજી વસ્તુ કે.
- **output**: જો હવે બંને આંખમાં આજ સવારથી જ જાંખુ દેખાયું. બે ત્રણ possibility હોય. એક તો આંખનું pressure અચાનક વધી જાય તો. પણ આંખનું pressure એકદમ normal છે. બંને આંખમાં [બાર]{12} અને [તેર]{13} એવી રીતે pressure, જમણી આંખ right eyeમાં [બાર]{12} છે, left eyeમાં [તેર]{13} છે. બીજી વસ્તુ કે.
- **sop_target**: જો હવે બંને આંખમાં આજ સવારથી જ જાંખુ દેખાયું. બે ત્રણ possibility હોય. એક તો આંખનું pressure અચાનક વધી જાય તો. પણ આંખનું pressure એકદમ normal છે. બંને આંખમાં [બાર]{12} અને [તેર]{13} એવી રીતે pressure, જમણી આંખ right eyeમાં [બાર]{12} છે, left eye માં [તેર]{13} છે. બીજી વસ્તુ કે.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "eye માં", "eyeમાં"]]
- **judge**: []


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 40 | 39 | 79 |
| SOP_coverage | 0.696 | 0.833 | 0.774 |
| SOP_fix_rate | 0.565 | 0.433 | 0.491 |
| SOP_RER | -0.043 | 0.065 | 0.011 |
| edit_P | 0.406 | 0.481 | 0.441 |
| edit_R | 0.565 | 0.433 | 0.491 |
| edit_F1 | 0.473 | 0.456 | 0.464 |
| identity_rate | 0.556 | 0.900 | 0.679 |
| identity_rate_lenient | 0.611 | 1.000 | 0.750 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 10.000 | 15.385 | 12.658 |
| plain_WER | 0.025 | 0.019 | 0.022 |
| mWER | 0.197 | 0.109 | 0.144 |
| PER | 0.034 | 0.055 | 0.044 |
| lint_remaining | 8 | 5 | 13 |
| verdict_acc_sop | 0.600 | 0.667 | 0.633 |
| verdict_macroF1_sop | 0.636 | 0.448 | 0.634 |
| verdict_acc_reviewer | 0.450 | 0.538 | 0.494 |
| cost_per_row | 0.027 | 0.026 | 0.027 |
| latency_per_row | 15.013 | 14.556 | 14.788 |
| plain_WER (input) | 0.021 | 0.022 | 0.021 |
| mWER (input) | 0.184 | 0.140 | 0.158 |
| PER (input) | 0.038 | 0.077 | 0.057 |
| lint_remaining (input) | 24 | 32 | 56 |

## Run info
- rows 79, wall 89s, new spend $1.105, opts {}
- prompt versions {"gemini": "v003", "gpt": "v005", "judge": "v001", "ah_judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"lowercases_sentence_start": 4, "before_not_in_text": 2, "shape:script_rule_changed_suffix": 2, "ambiguous_before": 1, "rule_not_owned_by_stage": 1}