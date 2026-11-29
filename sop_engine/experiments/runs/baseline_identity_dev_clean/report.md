# Run baseline_identity_dev_clean
Baseline: identity on dev (target=sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 40 | 39 | 79 |
| SOP_RER | 0.000 | 0.000 | 0.000 |
| edit_P | 1.000 | 1.000 | 1.000 |
| edit_R | 0.000 | 0.000 | 0.000 |
| edit_F1 | 0.000 | 0.000 | 0.000 |
| identity_rate | 1.000 | 1.000 | 1.000 |
| identity_rate_lenient | 1.000 | 1.000 | 1.000 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 0.000 | 0.000 | 0.000 |
| plain_WER | 0.021 | 0.022 | 0.021 |
| mWER | 0.193 | 0.160 | 0.173 |
| PER | 0.034 | 0.077 | 0.055 |
| lint_remaining | 28 | 31 | 59 |
| verdict_acc_sop | 0.625 | 0.410 | 0.519 |
| verdict_macroF1_sop | 0.256 | 0.291 | 0.228 |
| verdict_acc_reviewer | 0.525 | 0.308 | 0.418 |
| cost_per_row | 0.000 | 0.000 | 0.000 |
| latency_per_row | 0.000 | 0.000 | 0.000 |
| plain_WER (input) | 0.021 | 0.022 | 0.021 |
| mWER (input) | 0.193 | 0.160 | 0.173 |
| PER (input) | 0.034 | 0.077 | 0.055 |
| lint_remaining (input) | 28 | 31 | 59 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 0 | 0 | 23 | - | 0.000 |
| Caps | 0 | 0 | 15 | - | 0.000 |
| combined word | 0 | 0 | 9 | - | 0.000 |
| Extra space | 0 | 0 | 8 | - | 0.000 |
| Punctuation | 0 | 0 | 8 | - | 0.000 |
| Double Representation | 0 | 0 | 3 | - | 0.000 |
| Comma missed | 0 | 0 | 2 | - | 0.000 |
| Spell error | 0 | 0 | 2 | - | 0.000 |
| Spacing | 0 | 0 | 1 | - | 0.000 |
| code switch | 0 | 0 | 1 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=1.000 R=0.000 F1=0.000
| category | tp | fp | fn |
|---|---|---|---|
| caps | 0 | 0 | 5 |
| double_rep | 0 | 0 | 2 |
| filler | 0 | 0 | 13 |
| punct | 0 | 0 | 9 |
| spacing | 0 | 0 | 4 |
| spell | 0 | 0 | 2 |

## 15 worst rows
### row 51 (gu, minor) ed_in=7 ed_out=7 fp=0 fn=4 verdict gold/eng=major/correct
- **input**: એ તારું ઊંઘ depression, anxiety એ બધું psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP} ના doctor [B P]{BP} મપાવે છે ઘરે?
- **output**: એ તારું ઊંઘ depression, anxiety એ બધું psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP} ના doctor [B P]{BP} મપાવે છે ઘરે?
- **sop_target**: એ તારું ઊંઘ, Depression, Anxiety એ બધું Psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP}ના doctor, [B P]{BP} મપાવે છે ઘરે?
- **edits**: []
- **judge**: ""

### row 43 (gu, major) ed_in=6 ed_out=6 fp=0 fn=4 verdict gold/eng=major/correct
- **input**: You are a pregnant. So, ah, અત્યારે હું એક દવા ચાલુ કરું છુ Dolo [six fifty]{650} દિવસ માં બે વાર લેવાની. હું test કરી રહ્યો છું અત્યારે [C B C]{CBC}, [S G P T]{SGPT}, Urine [R M]{R/M} અને ah.
- **output**: You are a pregnant. So, ah, અત્યારે હું એક દવા ચાલુ કરું છુ Dolo [six fifty]{650} દિવસ માં બે વાર લેવાની. હું test કરી રહ્યો છું અત્યારે [C B C]{CBC}, [S G P T]{SGPT}, Urine [R M]{R/M} અને ah.
- **sop_target**: You are a pregnant. So, uh, અત્યારે હું એક દવા ચાલુ કરું છુ Dolo [six fifty]{650} દિવસમાં બે વાર લેવાની. હું test કરી રહ્યો છું અત્યારે [C B C ]{CBC}, [S G P T]{SGPT}, [Urine R M]{Urine R/M} અને uh.
- **edits**: []
- **judge**: ""

### row 48 (gu, minor) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: કેટલાક દિવસ થી માસિક નથી આવતા? અચ્છા, બે દિવસ થી માસિક નથી આવતા અને uh, બહુ time થી બહુ વધારે માસિક આવતા હતા. બે દિવસ થી બંધ થયા છે. uh, લોહી ઘટી ગયું છે, નબળાઈ આવે છે, બહુ જ પેઢુંમાં બહુ જ દુખાવો થઈ સફેદ પાણી પડે છે.
- **output**: કેટલાક દિવસ થી માસિક નથી આવતા? અચ્છા, બે દિવસ થી માસિક નથી આવતા અને uh, બહુ time થી બહુ વધારે માસિક આવતા હતા. બે દિવસ થી બંધ થયા છે. uh, લોહી ઘટી ગયું છે, નબળાઈ આવે છે, બહુ જ પેઢુંમાં બહુ જ દુખાવો થઈ સફેદ પાણી પડે છે.
- **sop_target**: કેટલાક દિવસથી માસિક નથી આવતા? અચ્છા, બે દિવસથી માસિક નથી આવતા અને uh, બહુ time થી બહુ વધારે માસિક આવતા હતા. બે દિવસથી બંધ થયા છે. uh, લોહી ઘટી ગયું છે, નબળાઈ આવે છે, બહુ જ પેઢુંમાં બહુ જ દુખાવો થઈ સફેદ પાણી પડે છે.
- **edits**: []
- **judge**: ""

### row 61 (gu, minor) ed_in=5 ed_out=5 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના ના. ઊંઘ કેવી છે હવે? દવા લો છો એ જ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવે જ છે.
- **output**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના ના. ઊંઘ કેવી છે હવે? દવા લો છો એ જ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવે જ છે.
- **sop_target**: Okay. Okay. પછી પેશાપમાં કોઈ તકલીફ છે? ના, ના. ઊંઘ કેવી છે હવે? દવા લો છો એજ? ઊંઘ તો બહુ આવે છે. ઊંઘ તો આવેજ છે.
- **edits**: []
- **judge**: ""

### row 333 (te, minor) ed_in=5 ed_out=5 fp=0 fn=5 verdict gold/eng=minor/correct
- **input**: ah అంటే ఈ bone విరిగింది కదా ఇక్కడ umm ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో umm అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **output**: ah అంటే ఈ bone విరిగింది కదా ఇక్కడ umm ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో umm అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **sop_target**: ఆ అంటే ఈ bone విరిగింది కదా ఇక్కడ. umm. ఇది ఇట్లా అతుక్కుని ఉంది అనుకో umm. ఇప్పుడు నువ్వు ఇట్లా తిప్పితే ఆ ఇప్పుడు umm బావుంది అనిపిస్తుంది. ఇటు తిప్పితే బావుంది అనిపిస్తుంది అంటే ఇటు చేస్తే బావుంది అనిపిస్తుంది. అదే మళ్ళీ నువ్వు ఇటు తిప్పావు అనుకో. umm. అరే tightగా ఉంది మళ్ళీ ఇటు తిప్పాలి. tch మళ్ళీ నాకు ఈ muscle కూడా ఇది ఇటు వచ్చి ఇక్కడ నన్ను తట్టుకుంటుంది.
- **edits**: []
- **judge**: ""

### row 163 (gu, minor) ed_in=4 ed_out=4 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **output**: દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **sop_target**: દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **edits**: []
- **judge**: ""

### row 220 (te, minor) ed_in=4 ed_out=4 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. Umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? Umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.
- **output**: అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. Umm. So, ah, ah, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? Umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.
- **sop_target**: అలాగే ఇటు నుంచి వచ్చే problem కూడా ఉంది, ఉంది. ఉంది. umm. So, uh, uh, అది ఉంది అంటే, మళ్ళీ same అలాగే injection మళ్ళీ ఇక్కడ కూడా చేయించుకోవాలి, మళ్ళీ repeat చేయాల్సి ఉంటుంది. ఇప్పుడు, అంటే sir ఇట్లా ఇప్పుడు ఇది లేదు గదా? umm. దీని వరకు వస్తుంది కదా? దీని వరకు చూడాలంటే మళ్ళీ ఇదే Ultrasound లో check చేసుకొని, umm, ఏముందో చూడాలి. అది కాదు నాకు ఇదే ఎక్కువ problem ఉందంటే, first ఇది చేయించుకొని. ప్రస్తుతానికి ఇది చేయిండి sir. ఇది. Slow గా అది తర్వాత చూసుకోవాలి. ఇదేమైతుందంటే.
- **edits**: []
- **judge**: ""

### row 305 (te, minor) ed_in=4 ed_out=4 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: Hello Usha, ah ah లేదు, ఎంత డో?  లేదు madam. ah అదే వాడుతున్నాను madam dose ఎం తగ్గించలేదు. ఈసారీ Triglycerides కొంచం పెరిగాయి మీకు last time [ninety]{90} ఉండే అనుకుంటాను, ఇపుడు [one sixty nine]{169} ఉంది, ఏమన్నా fried foodఉ  అవేమన్నా తీస్కుంటున్నారా?
- **output**: Hello Usha, ah ah లేదు, ఎంత డో?  లేదు madam. ah అదే వాడుతున్నాను madam dose ఎం తగ్గించలేదు. ఈసారీ Triglycerides కొంచం పెరిగాయి మీకు last time [ninety]{90} ఉండే అనుకుంటాను, ఇపుడు [one sixty nine]{169} ఉంది, ఏమన్నా fried foodఉ  అవేమన్నా తీస్కుంటున్నారా?
- **sop_target**: Hello Usha, ఆ ఆ లేదు, ఎంత డో?  లేదు madam. ah అదే వాడుతున్నాను madam dose ఎం తగ్గించలేదు. ఈసారీ Triglycerides కొంచం పెరిగాయి మీకు last time [ninety]{90} ఉండే అనుకుంటాను, ఇపుడు [one sixty nine]{169} ఉంది, ఏమన్నా fried foodఉ  అవేమన్నా తీస్కుంటున్నారా?
- **edits**: []
- **judge**: ""

### row 118 (gu, correct) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: ah, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બેtime જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **output**: ah, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બેtime જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **sop_target**: ah, tablet છે ને Ceftum છે ને [પાનસો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બે time જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **edits**: []
- **judge**: ""

### row 239 (te, correct) ed_in=3 ed_out=3 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: Multiple tiny Centrilobular Nodular Opacities showing Tree-in-bud Appearance in left lower lobe, right middle lobe.
- **output**: Multiple tiny Centrilobular Nodular Opacities showing Tree-in-bud Appearance in left lower lobe, right middle lobe.
- **sop_target**: Multiple tiny Centrilobular Nodular Opacities showing Tree in Bud Appearance in left lower lobe, right middle lobe.
- **edits**: []
- **judge**: ""

### row 321 (te, minor) ed_in=3 ed_out=3 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: But ah nothing to worry about and Ultrasound చేశారు అన్నీ normal ఉంది అన్నారు liverఉ, liverలో Fatty Liver ఉంది అనని చెప్పారు. Post Void Cannula Iron Mandrin కూడా [thirty]{30} [percent]{%} అన్నారు. [Grade one]{Grade 1} రాశారు. ah, Post Void. Post Voidఉ [thirty]{30} [c c]{cc}. umhm, ah, Post Void Residue చ్.
- **output**: But ah nothing to worry about and Ultrasound చేశారు అన్నీ normal ఉంది అన్నారు liverఉ, liverలో Fatty Liver ఉంది అనని చెప్పారు. Post Void Cannula Iron Mandrin కూడా [thirty]{30} [percent]{%} అన్నారు. [Grade one]{Grade 1} రాశారు. ah, Post Void. Post Voidఉ [thirty]{30} [c c]{cc}. umhm, ah, Post Void Residue చ్.
- **sop_target**: But uh nothing to worry about and Ultrasound చేశారు అన్నీ normal ఉంది అన్నారు liverఉ, liverలో Fatty Liver ఉంది అనని చెప్పారు. Post Void Cannula Iron Mandrin కూడా [thirty]{30} [percent]{%} అన్నారు. [Grade one]{Grade 1} రాశారు. uh, Post Void. Post Voidఉ [thirty]{30} [c c]{cc}. umhm, uh, Post Void Residue చ్.
- **edits**: []
- **judge**: ""

### row 338 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: నేనే చెప్పిన కదా మీకు Elastase సంగతి.  ఈ  Lipase ఇచ్చిండ్రు, మీకు Elastase చేయించిండ్రా అంటే చేయించలేదన్నారు. చేయించలేదు. Correct, correct. నాకు గుర్తు వచ్చి నేను enquiry చేస్తుండే ఇవ్విగొండి different labsఉ. ah.
- **output**: నేనే చెప్పిన కదా మీకు Elastase సంగతి.  ఈ  Lipase ఇచ్చిండ్రు, మీకు Elastase చేయించిండ్రా అంటే చేయించలేదన్నారు. చేయించలేదు. Correct, correct. నాకు గుర్తు వచ్చి నేను enquiry చేస్తుండే ఇవ్విగొండి different labsఉ. ah.
- **sop_target**: నేనే చెప్పిన కదా మీకు Elastase సంగతి. ఈ Lipase ఇచ్చిండ్రు, మీకు Elastase చేయించిండ్రా అంటే చేయించలేదన్నారు. చేయించలేదు. Correct, correct. నాకు గుర్తు వచ్చి నేను enquiry చేస్తుండే ఇవ్విగొండి different labsఉ. ఆ.
- **edits**: []
- **judge**: ""

### row 347 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా, umhm. ah Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **output**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా, umhm. ah Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **sop_target**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా. umhm. ఆ. Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **edits**: []
- **judge**: ""

### row 383 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ah శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh  okay.
- **output**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ah శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh  okay.
- **sop_target**: And Disperzyme [C D]{CD} morning, evening five daysఉ. ఆ, శనగపిండి గాని, పెసరపప్పు, మినపప్పు వస్తువులు బంద్ చెసేయండి కన్ ఖచ్చితంగా rinse చెయ్యాలి, uh okay.
- **edits**: []
- **judge**: ""

### row 389 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount amount పట్టుకోలేదు. వేరే చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **output**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount amount పట్టుకోలేదు. వేరే చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **sop_target**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount. Amount పట్టుకోలేదు. వేరే, చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **edits**: []
- **judge**: ""
