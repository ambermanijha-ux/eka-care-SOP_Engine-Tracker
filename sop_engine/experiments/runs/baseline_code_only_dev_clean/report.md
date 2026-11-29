# Run baseline_code_only_dev_clean
Baseline: code_only on dev (target=sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 40 | 39 | 79 |
| SOP_RER | 0.104 | 0.180 | 0.143 |
| edit_P | 0.778 | 1.000 | 0.882 |
| edit_R | 0.226 | 0.195 | 0.208 |
| edit_F1 | 0.350 | 0.327 | 0.337 |
| identity_rate | 0.944 | 0.900 | 0.929 |
| identity_rate_lenient | 1.000 | 1.000 | 1.000 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 0.000 | 0.000 | 0.000 |
| plain_WER | 0.019 | 0.022 | 0.020 |
| mWER | 0.159 | 0.119 | 0.135 |
| PER | 0.027 | 0.077 | 0.051 |
| lint_remaining | 14 | 22 | 36 |
| verdict_acc_sop | 0.700 | 0.513 | 0.608 |
| verdict_macroF1_sop | 0.419 | 0.479 | 0.368 |
| verdict_acc_reviewer | 0.550 | 0.410 | 0.481 |
| cost_per_row | 0.000 | 0.000 | 0.000 |
| latency_per_row | 0.000 | 0.000 | 0.000 |
| plain_WER (input) | 0.021 | 0.022 | 0.021 |
| mWER (input) | 0.193 | 0.160 | 0.173 |
| PER (input) | 0.034 | 0.077 | 0.055 |
| lint_remaining (input) | 28 | 31 | 59 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 6 | 1 | 17 | 0.857 | 0.261 |
| Caps | 1 | 1 | 14 | 0.500 | 0.067 |
| combined word | 0 | 0 | 9 | - | 0.000 |
| Extra space | 8 | 0 | 0 | 1.000 | 1.000 |
| Punctuation | 0 | 0 | 8 | - | 0.000 |
| Double Representation | 0 | 0 | 3 | - | 0.000 |
| Comma missed | 0 | 0 | 2 | - | 0.000 |
| Spell error | 0 | 0 | 2 | - | 0.000 |
| Spacing | 0 | 0 | 1 | - | 0.000 |
| code switch | 0 | 0 | 1 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.308 R=0.114 F1=0.167
| category | tp | fp | fn |
|---|---|---|---|
| caps | 1 | 1 | 4 |
| double_rep | 0 | 0 | 2 |
| filler | 3 | 2 | 10 |
| punct | 0 | 0 | 9 |
| spacing | 0 | 6 | 4 |
| spell | 0 | 0 | 2 |

## 15 worst rows
### row 51 (gu, minor) ed_in=7 ed_out=7 fp=0 fn=4 verdict gold/eng=major/correct
- **input**: એ તારું ઊંઘ depression, anxiety એ બધું psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP} ના doctor [B P]{BP} મપાવે છે ઘરે?
- **output**: એ તારું ઊંઘ depression, anxiety એ બધું psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP} ના doctor [B P]{BP} મપાવે છે ઘરે?
- **sop_target**: એ તારું ઊંઘ, Depression, Anxiety એ બધું Psychiatrist can handle. Blood pressure ની દેવા તારે [B P]{BP}ના doctor, [B P]{BP} મપાવે છે ઘરે?
- **edits**: []
- **judge**: ""

### row 118 (gu, correct) ed_in=3 ed_out=5 fp=2 fn=2 verdict gold/eng=minor/minor
- **input**: ah, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બેtime જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **output**: uh, tablet છે ને Ceftum છે ને [પાન સો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. Tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બેtime જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **sop_target**: ah, tablet છે ને Ceftum છે ને [પાનસો]{500} વાળી [B D]{BD} બે time જમ્યા પછી. tablet [Pantodac D S R]{Pantodac DSR} acidity ના થાય ને એટલે બે time જમ્યા પહેલા. અને ખાંસી માટે Corex syrup છે ને બે બે ચમચી ત્રણ time લેજો અને [C T scan]{CT scan} કરાવીને પછી મને બતાવી જજો.
- **edits**: [["FILLER_AH_EH", "ah", "uh"], ["SENT_START_CAP", ". tablet", ". Tablet"]]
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

### row 43 (gu, major) ed_in=6 ed_out=4 fp=0 fn=2 verdict gold/eng=major/minor
- **input**: You are a pregnant. So, ah, અત્યારે હું એક દવા ચાલુ કરું છુ Dolo [six fifty]{650} દિવસ માં બે વાર લેવાની. હું test કરી રહ્યો છું અત્યારે [C B C]{CBC}, [S G P T]{SGPT}, Urine [R M]{R/M} અને ah.
- **output**: You are a pregnant. So, uh, અત્યારે હું એક દવા ચાલુ કરું છુ Dolo [six fifty]{650} દિવસ માં બે વાર લેવાની. હું test કરી રહ્યો છું અત્યારે [C B C]{CBC}, [S G P T]{SGPT}, Urine [R M]{R/M} અને uh.
- **sop_target**: You are a pregnant. So, uh, અત્યારે હું એક દવા ચાલુ કરું છુ Dolo [six fifty]{650} દિવસમાં બે વાર લેવાની. હું test કરી રહ્યો છું અત્યારે [C B C ]{CBC}, [S G P T]{SGPT}, [Urine R M]{Urine R/M} અને uh.
- **edits**: [["FILLER_AH_EH", "ah", "uh"], ["FILLER_AH_EH", "ah", "uh"]]
- **judge**: ""

### row 163 (gu, minor) ed_in=4 ed_out=4 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **output**: દવા, injection, steroid, physiotherapy, machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
- **sop_target**: દવા, Injection, Steroid, Physiotherapy, Machine કે જાદુ, જાદુ શબ્દ વાપરું છું.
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

### row 347 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా, umhm. ah Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **output**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా, umhm. ah Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **sop_target**: Sugarకి ఏం medicines వాడడం అలాంటిదేంలేదు. మరి ఎక్కడికి ఎల్లేదంటన్నావు? అంటే three monthsఉ three monthsఉ test చేయించుకుండేదాన్ని, నాకు Thyroid ఉంది కదా. umhm. ఆ. Thyroid దగ్గరకి ఎళ్ళేసరికి వాళ్లు Sugar test కూడా three months చేసేవాళ్ళు.
- **edits**: []
- **judge**: ""

### row 389 (te, minor) ed_in=3 ed_out=3 fp=0 fn=2 verdict gold/eng=minor/correct
- **input**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount amount పట్టుకోలేదు. వేరే చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **output**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount amount పట్టుకోలేదు. వేరే చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **sop_target**: [twenty three April]{23 April}లో చేసాము. Okay sir. ఒకసారి scan చేసేద్దాం అమ్మ. Sir ఇప్పుడు uh scan medicine కొంచెం రాసి scan రాస్తే మళ్ళా Vizianagaram చేయించి మళ్ళా వస్తారు, అలాగే. అంటే amount, <is> amount. Amount పట్టుకోలేదు. వేరే, చోట ఏదైనా ఒత్తిడి ఉండొచ్చు. So [L V P]{LVP} three template we will put it. Sir. And then also advise.
- **edits**: []
- **judge**: ""

### row 27 (gu, major) ed_in=2 ed_out=2 fp=0 fn=1 verdict gold/eng=major/correct
- **input**: ત્રણ ગોળી લખી આપી. એક Gablion [N T]{NT} હા. [ચારસો]{400} [milligrams]{mg}, [દસ]{10} [milligrams]{mg} વાળી રાત્રે એક, Ambitron Plus after lunch અને Juviana Plus after breakfast અને after dinner. હાં. એટલે કે મેં ત્રણ ગોળી લખી તી, વીસ દિવસ માટે. હા.
- **output**: ત્રણ ગોળી લખી આપી. એક Gablion [N T]{NT} હા. [ચારસો]{400} [milligrams]{mg}, [દસ]{10} [milligrams]{mg} વાળી રાત્રે એક, Ambitron Plus after lunch અને Juviana Plus after breakfast અને after dinner. હાં. એટલે કે મેં ત્રણ ગોળી લખી તી, વીસ દિવસ માટે. હા.
- **sop_target**: ત્રણ ગોળી લખી આપી. એક [Gablion N T]{Gablion NT} હા. [ચારસો]{400} [milligrams]{mg}, [દસ]{10} [milligrams]{mg} વાળી રાત્રે એક, Ambitron Plus after lunch અને Juviana Plus after breakfast અને after dinner. હાં. એટલે કે મેં ત્રણ ગોળી લખી તી, વીસ દિવસ માટે. હા.
- **edits**: []
- **judge**: ""

### row 73 (gu, minor) ed_in=2 ed_out=2 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: Okay. હાં. તમારા પૈસા એના ઉપર bet કરવા, તમારી reputation એના ઉપર bet કરવી. Yes. એ અલગ વસ્તુ છે આખી. બરાબર છે. Okay. હાં sir. તો અમારે બહુ જ precise [M R I]{MRI} કરાવતા હોય, એ harness protocol અમે કરાવીયે.
- **output**: Okay. હાં. તમારા પૈસા એના ઉપર bet કરવા, તમારી reputation એના ઉપર bet કરવી. Yes. એ અલગ વસ્તુ છે આખી. બરાબર છે. Okay. હાં sir. તો અમારે બહુ જ precise [M R I]{MRI} કરાવતા હોય, એ harness protocol અમે કરાવીયે.
- **sop_target**: Okay. હાં. તમારા પૈસા એના ઉપર bet કરવા, તમારી reputation એના ઉપર bet કરવી. Yes. એ અલગ વસ્તુ છે આખી. બરાબર છે. Okay. હાં sir. તો અમારે બહુ જ precise [M R I]{MRI} કરાવતા હોય, એ Harness Protocol અમે કરાવીયે.
- **edits**: []
- **judge**: ""

### row 74 (gu, minor) ed_in=2 ed_out=2 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: Okay. હાં. તમારા પૈસા એના ઉપર bet કરવા, તમારી reputation એના ઉપર bet કરવી. Yes. એ અલગ વસ્તુ છે આખી. બરાબર છે. Okay. હાં sir. તો અમારે બહુ જ precise [M R I]{MRI} કરાવતા હોય, એ harness protocol અમે કરાવીયે.
- **output**: Okay. હાં. તમારા પૈસા એના ઉપર bet કરવા, તમારી reputation એના ઉપર bet કરવી. Yes. એ અલગ વસ્તુ છે આખી. બરાબર છે. Okay. હાં sir. તો અમારે બહુ જ precise [M R I]{MRI} કરાવતા હોય, એ harness protocol અમે કરાવીયે.
- **sop_target**: Okay. હાં. તમારા પૈસા એના ઉપર bet કરવા, તમારી reputation એના ઉપર bet કરવી. Yes. એ અલગ વસ્તુ છે આખી. બરાબર છે. Okay. હાં sir. તો અમારે બહુ જ precise [M R I]{MRI} કરાવતા હોય, એ Harness Protocol અમે કરાવીયે.
- **edits**: []
- **judge**: ""

### row 110 (gu, correct) ed_in=2 ed_out=2 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: પહોંચ્યા. hmm. [P C O D]{PCOD} ના. તો તમને તકલીફ શું થાય છે? umm, irregular period હતો. કેટલા કેટલા દિવસે આવે?
- **output**: પહોંચ્યા. hmm. [P C O D]{PCOD} ના. તો તમને તકલીફ શું થાય છે? umm, irregular period હતો. કેટલા કેટલા દિવસે આવે?
- **sop_target**: પહોંચ્યા. hmm. [P C O D]{PCOD}ના. તો તમને તકલીફ શું થાય છે? umm, irregular period હતો. કેટલા કેટલા દિવસે આવે?
- **edits**: []
- **judge**: ""
