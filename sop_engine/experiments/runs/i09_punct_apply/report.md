# Run i09_punct_apply
Engine on dev (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 40 | 39 | 79 |
| SOP_RER | 0.250 | -0.040 | 0.102 |
| edit_P | 0.514 | 0.400 | 0.467 |
| edit_R | 0.581 | 0.244 | 0.389 |
| edit_F1 | 0.545 | 0.303 | 0.424 |
| identity_rate | 0.722 | 0.800 | 0.750 |
| identity_rate_lenient | 0.778 | 0.800 | 0.786 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 2.500 | 43.590 | 22.785 |
| plain_WER | 0.014 | 0.021 | 0.017 |
| mWER | 0.124 | 0.119 | 0.121 |
| PER | 0.038 | 0.110 | 0.073 |
| lint_remaining | 7 | 22 | 29 |
| verdict_acc_sop | 0.650 | 0.641 | 0.646 |
| verdict_macroF1_sop | 0.681 | 0.431 | 0.647 |
| verdict_acc_reviewer | 0.625 | 0.462 | 0.544 |
| cost_per_row | 0.022 | 0.023 | 0.022 |
| latency_per_row | 10.503 | 10.295 | 10.401 |
| plain_WER (input) | 0.021 | 0.022 | 0.021 |
| mWER (input) | 0.193 | 0.160 | 0.173 |
| PER (input) | 0.034 | 0.077 | 0.055 |
| lint_remaining (input) | 29 | 32 | 61 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| Punctuation | 1 | 17 | 7 | 0.056 | 0.125 |
| filler error | 5 | 2 | 18 | 0.714 | 0.217 |
| Caps | 5 | 5 | 10 | 0.500 | 0.333 |
| combined word | 6 | 6 | 3 | 0.500 | 0.667 |
| Extra space | 7 | 0 | 1 | 1.000 | 0.875 |
| Double Representation | 2 | 1 | 1 | 0.667 | 0.667 |
| Comma missed | 0 | 0 | 2 | - | 0.000 |
| Spell error | 1 | 0 | 1 | 1.000 | 0.500 |
| OTHER | 0 | 1 | 0 | 0.000 | - |
| Spacing | 1 | 0 | 0 | 1.000 | 1.000 |
| code switch | 0 | 0 | 1 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.340 R=0.457 F1=0.390
| category | tp | fp | fn |
|---|---|---|---|
| caps | 3 | 5 | 2 |
| double_rep | 2 | 1 | 0 |
| filler | 3 | 2 | 10 |
| punct | 3 | 9 | 6 |
| spacing | 4 | 11 | 0 |
| spell | 1 | 3 | 1 |

## 15 worst rows
### row 333 (te, minor) ed_in=5 ed_out=7 fp=4 fn=5 verdict gold/eng=minor/minor
- **input**: ah అంటే ఈ bone విరిగింది కదా ఇక్కడ umm ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో umm అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **output**: ah అంటే ఈ bone విరిగింది కదా ఇక్కడ umm, ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm, బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో umm, అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch, మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **sop_target**: ఆ అంటే ఈ bone విరిగింది కదా ఇక్కడ. umm. ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో. umm. అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **edits**: [["FILLER_PUNCT", "umm ఇది", "umm, ఇది"], ["FILLER_PUNCT", "umm బావుంది", "umm, బావుంది"], ["FILLER_PUNCT", "umm అరే", "umm, అరే"], ["FILLER_PUNCT", "tch మళ్ళీ", "tch, మళ్ళీ"]]
- **judge**: []

### row 222 (te, major) ed_in=1 ed_out=5 fp=4 fn=1 verdict gold/eng=minor/minor
- **input**: దీనికోసం మందులు ఇంతవరకు ఏం వడలేదు కదా? hmm వడ్లేదండి. Otherwise general condition బానే ఉంటుంది. hmm. కదా? Okay, and uh this patient has got young fellow around twenty three yearsఉ వి having sounds in the, in the head and uh no vomitings, no fits uh and no drilling sensation.
- **output**: దీనికోసం మందులు ఇంతవరకు ఏం వడలేదు కదా? hmm, వడ్లేదండి. Otherwise general condition బానే ఉంటుంది. hmm. కదా? Okay, and uh, this patient has got young fellow around twenty three yearsఉ వి having sounds in the, in the head and uh, no vomitings, no fits uh, and no drilling sensation.
- **sop_target**: దీనికోసం మందులు ఇంతవరకు ఏం వడలేదు కదా? hmm వడ్లేదండి. Otherwise general condition బానే ఉంటుంది. hmm. కదా? Okay, and uh this patient has got young fellow around twenty three yearsఉ we having sounds in the, in the head and uh no vomitings, no fits uh and no drilling sensation.
- **edits**: [["FILLER_PUNCT", "hmm వడ్లేదండి", "hmm, వడ్లేదండి"], ["FILLER_PUNCT", "uh this", "uh, this"], ["FILLER_PUNCT", "uh no", "uh, no"], ["FILLER_PUNCT", "uh and", "uh, and"]]
- **judge**: []

### row 118 (gu, correct) ed_in=3 ed_out=4 fp=3 fn=1 verdict gold/eng=minor/minor
- **input**: ah, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બેtime જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **output**: uh, tablet છે ને Ceftum છે ને [પાન સો]{500}વાળી [B D]{BD} બે time જમ્યા પછી. Tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બે time જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **sop_target**: ah, tablet છે ને Ceftum છે ને [પાનસો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બે time જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **edits**: [["FILLER_AH_EH", "ah", "uh"], ["SENT_START_CAP", ". tablet", ". Tablet"], ["SUFFIX_JOIN_BRACKET", "[પાન સો]{500} વાળી", "[પાન સો]{500}વાળી"], ["SPLIT_EXCEPTIONS", "બેtime", "બે time"]]
- **judge**: []

### row 383 (te, minor) ed_in=3 ed_out=5 fp=2 fn=2 verdict gold/eng=minor/major
- **input**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ah శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh  okay.
- **output**: And [Disperzyme C D]{Disperzyme CD} morning, evening five daysఉ. ah శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh, okay.
- **sop_target**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ఆ, శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh okay.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["DOUBLE_REP_DRUG_LETTERS", "Disperzyme [C D]{CD}", "[Disperzyme C D]{Disperzyme CD}"], ["FILLER_PUNCT", "uh okay", "uh, okay"]]
- **judge**: []

### row 198 (gu, major) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: એ [બે હજાર બાવીસ]{2022}નો જયોને હમણા બતાવ્યો એ, એ તો [C T scan]{CT scan} છે. [M R I]{MRI} નથી. [M R I]{MRI} નથી. [M R I]{MRI} કરાવેલો નથી. [C T scan]{CT scan} માં ગાંઠ ના દેખાય. [C T scan]{CT scan} માં ખાલી દેખાય કે operation થયેલું છે. ગાંઠ ના દેખાય.
- **output**: એ [બે હજાર બાવીસ]{2022}નો જયોને હમણા બતાવ્યો એ, એ તો [C T scan]{CT scan} છે. [M R I]{MRI} નથી. [M R I]{MRI} નથી. [M R I]{MRI} કરાવેલો નથી. [C T scan]{CT scan}માં ગાંઠ ના દેખાય. [C T scan]{CT scan}માં ખાલી દેખાય કે operation થયેલું છે. ગાંઠ ના દેખાય.
- **sop_target**: એ [બે હજાર બાવીસ]{2022}નો જયોને હમણા બતાવ્યો એ, એ તો [C T scan]{CT scan} છે. [M R I]{MRI} નથી. [M R I]{MRI} નથી. [M R I]{MRI} કરાવેલો નથી. [C T scan]{CT scan} માં ગાંઠ ના દેખાય. [C T scan]{CT scan} માં ખાલી દેખાય કે operation થયેલું છે. ગાંઠ ના દેખાય.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[C T scan]{CT scan} માં", "[C T scan]{CT scan}માં"], ["SUFFIX_JOIN_BRACKET", "[C T scan]{CT scan} માં", "[C T scan]{CT scan}માં"]]
- **judge**: []

### row 61 (gu, minor) ed_in=5 ed_out=5 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના ના. ઊંઘ કેવી છે હવે? દવા લો છો એ જ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવે જ છે.
- **output**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના ના. ઊંઘ કેવી છે હવે? દવા લો છો એ જ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવે જ છે.
- **sop_target**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના, ના. ઊંઘ કેવી છે હવે? દવા લો છો એજ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવેજ છે.
- **edits**: []
- **judge**: []

### row 215 (te, minor) ed_in=1 ed_out=3 fp=2 fn=1 verdict gold/eng=minor/minor
- **input**: Okay hmm. And next ఇక్కడ entry and verify ఉంటది. Entryలో ఏముందంటే మనకీ ఒకటి manualగ patient entry జెస్కోవచ్చు, manualగా uh assistantలు ఉంటారు గదా? వాళ్ళు hmm readings అన్నీ చే ఇప్పు ah రాసుకోవచ్చు. లేదు మీరు machine integration direct చేసుకుంటారంటే machine integrationతో కూడా values ఒచ్చేస్టది directగ.
- **output**: Okay hmm. And next ఇక్కడ entry and verify ఉంటది. Entryలో ఏముందంటే మనకీ ఒకటి manualగ patient entry జెస్కోవచ్చు, manualగా uh, assistantలు ఉంటారు గదా? వాళ్ళు hmm, readings అన్నీ చే ఇప్పు ah రాసుకోవచ్చు. లేదు మీరు machine integration direct చేసుకుంటారంటే machine integrationతో కూడా values ఒచ్చేస్టది directగ.
- **sop_target**: Okay hmm. And next ఇక్కడ entry and verify ఉంటది. Entryలో ఏముందంటే మనకీ ఒకటి manualగ patient entry జెస్కోవచ్చు, manualగా uh assistantలు ఉంటారు గదా? వాళ్ళు hmm readings అన్నీ చే ఇప్పు uh రాసుకోవచ్చు. లేదు మీరు machine integration direct చేసుకుంటారంటే machine integrationతో కూడా values ఒచ్చేస్టది directగ.
- **edits**: [["FILLER_PUNCT", "uh assistantలు", "uh, assistantలు"], ["FILLER_PUNCT", "hmm readings", "hmm, readings"]]
- **judge**: []

### row 389 (te, minor) ed_in=3 ed_out=4 fp=1 fn=2 verdict gold/eng=minor/minor
- **input**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount amount పట్టుకోలేదు. వేరే చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **output**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh, scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount amount పట్టుకోలేదు. వేరే చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **sop_target**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount. Amount పట్టుకోలేదు. వేరే, చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **edits**: [["FILLER_PUNCT", "uh scan", "uh, scan"]]
- **judge**: []

### row 51 (gu, minor) ed_in=7 ed_out=2 fp=2 fn=2 verdict gold/eng=major/minor
- **input**: એ તારું ઊંઘ depression, anxiety એ બધું psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP} ના doctor [B P]{BP} મપાવે છે ઘરે?
- **output**: એ તારું ઊંઘ Depression, Anxiety એ બધું Psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP}ના doctor [B P]{BP} મપાવે છે ઘરે?
- **sop_target**: એ તારું ઊંઘ, Depression, Anxiety એ બધું Psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP}ના doctor, [B P]{BP} મપાવે છે ઘરે?
- **edits**: [["CAPS_MEDICAL", "depression", "Depression"], ["CAPS_MEDICAL", "anxiety", "Anxiety"], ["CAPS_MEDICAL", "psychiatrist", "Psychiatrist"], ["SUFFIX_JOIN_BRACKET", "[B P]{BP} ના", "[B P]{BP}ના"]]
- **judge**: []

### row 11 (gu, minor) ed_in=1 ed_out=2 fp=1 fn=0 verdict gold/eng=minor/minor
- **input**: Correct. પણ બે ત્રણ વર્ષ થી આવું situation ચાલુ છે? હા, ચાલુ જ છે. Overall તમને એમ લાગે છે થોડું, થોડું worse જેવું, like stiffness જેવું વધારે જેવું લાગે છે? hmm. over the last થોડા months? અને મને શું [T V]{TV} કરતા આમાં બધી બે એક બે serial ને બધું પછી મને એમ થાય મેં આ mobile પકડ્યો હશે, એનાથી પછી stand લઈ આવી ને એના પર મૂકીને કરું.
- **output**: Correct. પણ બે ત્રણ વર્ષથી આવું situation ચાલુ છે? હા, ચાલુ જ છે. Overall તમને એમ લાગે છે થોડું, થોડું worse જેવું, like stiffness જેવું વધારે જેવું લાગે છે? hmm. Over the last થોડા months? અને મને શું [T V]{TV} કરતા આમાં બધી બે એક બે serial ને બધું પછી મને એમ થાય મેં આ mobile પકડ્યો હશે, એનાથી પછી stand લઈ આવી ને એના પર મૂકીને કરું.
- **sop_target**: Correct. પણ બે ત્રણ વર્ષ થી આવું situation ચાલુ છે? હા, ચાલુ જ છે. Overall તમને એમ લાગે છે થોડું, થોડું worse જેવું, like stiffness જેવું વધારે જેવું લાગે છે? hmm. Over the last થોડા months? અને મને શું [T V]{TV} કરતા આમાં બધી બે એક બે serial ને બધું પછી મને એમ થાય મેં આ mobile પકડ્યો હશે, એનાથી પછી stand લઈ આવી ને એના પર મૂકીને કરું.
- **edits**: [["SENT_START_CAP", ". over", ". Over"], ["SUFFIX_JOIN_NATIVE", "વર્ષ થી", "વર્ષથી"]]
- **judge**: []

### row 27 (gu, major) ed_in=2 ed_out=2 fp=1 fn=0 verdict gold/eng=major/major
- **input**: ત્રણ ગોળી લખી આપી. એક Gablion [N T]{NT} હા. [ચારસો]{400} [milligrams]{mg}, [દસ]{10} [milligrams]{mg} વાળી રાત્રે એક, Ambitron Plus after lunch અને Juviana Plus after breakfast અને after dinner. હાં. એટલે કે મેં ત્રણ ગોળી લખી તી, વીસ દિવસ માટે. હા.
- **output**: ત્રણ ગોળી લખી આપી. એક [Gablion N T]{Gablion NT} હા. [ચારસો]{400} [milligrams]{mg}, [દસ]{10} [milligrams]{mg}વાળી રાત્રે એક, Ambitron Plus after lunch અને Juviana Plus after breakfast અને after dinner. હાં. એટલે કે મેં ત્રણ ગોળી લખી તી, વીસ દિવસ માટે. હા.
- **sop_target**: ત્રણ ગોળી લખી આપી. એક [Gablion N T]{Gablion NT} હા. [ચારસો]{400} [milligrams]{mg}, [દસ]{10} [milligrams]{mg} વાળી રાત્રે એક, Ambitron Plus after lunch અને Juviana Plus after breakfast અને after dinner. હાં. એટલે કે મેં ત્રણ ગોળી લખી તી, વીસ દિવસ માટે. હા.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[milligrams]{mg} વાળી", "[milligrams]{mg}વાળી"], ["DOUBLE_REP_DRUG_LETTERS", "Gablion [N T]{NT}", "[Gablion N T]{Gablion NT}"]]
- **judge**: []

### row 163 (gu, minor) ed_in=4 ed_out=3 fp=0 fn=3 verdict gold/eng=minor/minor
- **input**: દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **output**: દવા, injection, Steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **sop_target**: દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **edits**: [["CAPS_MEDICAL", "steroid", "Steroid"]]
- **judge**: []

### row 239 (te, correct) ed_in=3 ed_out=3 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: Multiple tiny Centrilobular Nodular Opacities showing Tree-in-bud Appearance in left lower lobe, right middle lobe.
- **output**: Multiple tiny Centrilobular Nodular Opacities showing Tree-in-bud Appearance in left lower lobe, right middle lobe.
- **sop_target**: Multiple tiny Centrilobular Nodular Opacities showing Tree in Bud Appearance in left lower lobe, right middle lobe.
- **edits**: []
- **judge**: []

### row 321 (te, minor) ed_in=3 ed_out=3 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: But ah nothing to worry about and Ultrasound చేశారు అన్నీ normal ఉంది అన్నారు liverఉ, liverలో Fatty Liver ఉంది అనని చెప్పారు. Post Void Cannula Iron Mandrin కూడా [thirty]{30} [percent]{%} అన్నారు. [Grade one]{Grade 1} రాశారు. ah, Post Void. Post Voidఉ [thirty]{30} [c c]{cc}. umhm, ah, Post Void Residue చ్.
- **output**: But ah nothing to worry about and Ultrasound చేశారు అన్నీ normal ఉంది అన్నారు liverఉ, liverలో Fatty Liver ఉంది అనని చెప్పారు. Post Void Cannula Iron Mandrin కూడా [thirty]{30} [percent]{%} అన్నారు. [Grade one]{Grade 1} రాశారు. ah, Post Void. Post Voidఉ [thirty]{30} [c c]{cc}. umhm, ah, Post Void Residue చ్.
- **sop_target**: But uh nothing to worry about and Ultrasound చేశారు అన్నీ normal ఉంది అన్నారు liverఉ, liverలో Fatty Liver ఉంది అనని చెప్పారు. Post Void Cannula Iron Mandrin కూడా [thirty]{30} [percent]{%} అన్నారు. [Grade one]{Grade 1} రాశారు. uh, Post Void. Post Voidఉ [thirty]{30} [c c]{cc}. umhm, uh, Post Void Residue చ్.
- **edits**: []
- **judge**: []

### row 347 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా, umhm. ah Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **output**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా, umhm. ah Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **sop_target**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా. umhm. ఆ. Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **edits**: []
- **judge**: []


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 40 | 39 | 79 |
| SOP_RER | 0.170 | -0.217 | -0.022 |
| edit_P | 0.457 | 0.240 | 0.367 |
| edit_R | 0.533 | 0.162 | 0.328 |
| edit_F1 | 0.492 | 0.194 | 0.346 |
| identity_rate | 0.722 | 0.800 | 0.750 |
| identity_rate_lenient | 0.778 | 0.800 | 0.786 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 2.500 | 43.590 | 22.785 |
| plain_WER | 0.014 | 0.021 | 0.017 |
| mWER | 0.143 | 0.131 | 0.136 |
| PER | 0.041 | 0.110 | 0.074 |
| lint_remaining | 7 | 22 | 29 |
| verdict_acc_sop | 0.650 | 0.641 | 0.646 |
| verdict_macroF1_sop | 0.681 | 0.431 | 0.647 |
| verdict_acc_reviewer | 0.625 | 0.462 | 0.544 |
| cost_per_row | 0.022 | 0.023 | 0.022 |
| latency_per_row | 10.503 | 10.295 | 10.401 |
| plain_WER (input) | 0.021 | 0.022 | 0.021 |
| mWER (input) | 0.184 | 0.140 | 0.158 |
| PER (input) | 0.038 | 0.077 | 0.057 |
| lint_remaining (input) | 29 | 32 | 61 |

## Run info
- rows 79, wall 2s, new spend $0.000, opts {"punctuation_modes": {"filler_comma": "apply"}}
- prompt versions {"gemini": "v002", "gpt": "v003", "judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"shape:filler_punct_without_filler": 10, "lowercases_sentence_start": 3, "before_not_in_text": 3, "shape:filler_map_violated": 1, "empty_or_noop": 1}