# Run final_test
Engine on test (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 43 | 38 | 81 |
| SOP_RER | -0.119 | 0.148 | 0.031 |
| edit_P | 0.519 | 0.778 | 0.583 |
| edit_R | 0.483 | 0.163 | 0.292 |
| edit_F1 | 0.500 | 0.269 | 0.389 |
| identity_rate | 0.762 | 1.000 | 0.839 |
| identity_rate_lenient | 0.952 | 1.000 | 0.968 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 13.953 | 31.579 | 22.222 |
| plain_WER | 0.024 | 0.016 | 0.021 |
| mWER | 0.127 | 0.106 | 0.115 |
| PER | 0.022 | 0.117 | 0.062 |
| lint_remaining | 14 | 16 | 30 |
| verdict_acc_sop | 0.698 | 0.500 | 0.605 |
| verdict_macroF1_sop | 0.662 | 0.617 | 0.702 |
| verdict_acc_reviewer | 0.558 | 0.395 | 0.481 |
| cost_per_row | 0.021 | 0.022 | 0.022 |
| latency_per_row | 10.093 | 9.479 | 9.805 |
| plain_WER (input) | 0.016 | 0.016 | 0.016 |
| mWER (input) | 0.160 | 0.144 | 0.151 |
| PER (input) | 0.032 | 0.117 | 0.068 |
| lint_remaining (input) | 35 | 25 | 60 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 4 | 0 | 16 | 1.000 | 0.200 |
| combined word | 2 | 9 | 7 | 0.182 | 0.222 |
| Caps | 1 | 3 | 11 | 0.250 | 0.083 |
| Punctuation | 0 | 0 | 14 | - | 0.000 |
| Extra space | 10 | 2 | 0 | 0.833 | 1.000 |
| Comma missed | 0 | 0 | 3 | - | 0.000 |
| Spacing | 2 | 1 | 0 | 0.667 | 1.000 |
| Double Representation | 2 | 0 | 0 | 1.000 | 1.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.348 R=0.250 F1=0.291
| category | tp | fp | fn |
|---|---|---|---|
| caps | 1 | 2 | 6 |
| double_rep | 1 | 0 | 0 |
| filler | 4 | 0 | 7 |
| punct | 0 | 0 | 10 |
| spacing | 2 | 13 | 1 |

## 15 worst rows
### row 2 (gu, major) ed_in=6 ed_out=8 fp=3 fn=2 verdict gold/eng=minor/minor
- **input**: પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય,  hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm.  અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ part માં paralysis થવાનો risk રહેતું હોય છે.
- **output**: પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય, hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ part માં paralysis થવાનો risk રહેતું હોય છે.
- **sop_target**: પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય. hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["SUFFIX_JOIN_NATIVE", "દર્દીઓ માં", "દર્દીઓમાં"], ["SUFFIX_JOIN_NATIVE", "ભાગ માં", "ભાગમાં"]]
- **judge**: []

### row 38 (gu, minor) ed_in=1 ed_out=5 fp=2 fn=1 verdict gold/eng=minor/minor
- **input**: તો uh આ doctor uh Sanjeev Bhatia, cardiologist સાહેબ છે, એમણે જોયેલું જ છે. એમને બતાડજો. તો પછી એ Bhatia સાહેબ તમને [B P]{BP} ની દવા લખી આપે અત્યારે. અને પછી આગળની દવા તમારે જો [B P]{BP} normal રહેતું હોય તો ચાલુ રાખજો નઇતર પછી તમારે મહિના પછી ત્યાં સાહેબને મળીને [B P]{BP} ની દવા જે આઘી પાછી કરવી હોય એ કરાઈ દેજો.
- **output**: તો uh આ doctor uh Sanjeev Bhatia, cardiologist સાહેબ છે, એમણે જોયેલું જ છે. એમને બતાડજો. તો પછી એ Bhatia સાહેબ તમને [B P]{BP}ની દવા લખી આપે અત્યારે. અને પછી આગળની દવા તમારે જો [B P]{BP} normal રહેતું હોય તો ચાલુ રાખજો નઇતર પછી તમારે મહિના પછી ત્યાં સાહેબને મળીને [B P]{BP}ની દવા જે આઘી પાછી કરવી હોય એ કરાઈ દેજો.
- **sop_target**: તો uh આ doctor uh Sanjeev Bhatia, Cardiologist સાહેબ છે, એમણે જોયેલું જ છે. એમને બતાડજો. તો પછી એ Bhatia સાહેબ તમને [B P]{BP} ની દવા લખી આપે અત્યારે. અને પછી આગળની દવા તમારે જો [B P]{BP} normal રહેતું હોય તો ચાલુ રાખજો નઇતર પછી તમારે મહિના પછી ત્યાં સાહેબને મળીને [B P]{BP} ની દવા જે આઘી પાછી કરવી હોય એ કરાઈ દેજો.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[B P]{BP} ની", "[B P]{BP}ની"], ["SUFFIX_JOIN_BRACKET", "[B P]{BP} ની", "[B P]{BP}ની"]]
- **judge**: []

### row 65 (gu, correct) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: બચ્ચું કેટલું small છે? એક વર્ષ નું થઈ ગયું. I, I was here in that hotel for night. મને એમ થયુ કે અહિયા કાંય problem થય. Okay, સારું. અને feeding બચ્ચું નું ચાલુ છે? હા.
- **output**: બચ્ચું કેટલું small છે? એક વર્ષનું થઈ ગયું. I, I was here in that hotel for night. મને એમ થયુ કે અહિયા કાંય problem થય. Okay, સારું. અને feeding બચ્ચુંનું ચાલુ છે? હા.
- **sop_target**: બચ્ચું કેટલું small છે? એક વર્ષ નું થઈ ગયું. I, I was here in that hotel for night. મને એમ થયુ કે અહિયા કાંય problem થય. Okay, સારું. અને feeding બચ્ચું નું ચાલુ છે? હા.
- **edits**: [["SUFFIX_JOIN_NATIVE", "વર્ષ નું", "વર્ષનું"], ["SUFFIX_JOIN_NATIVE", "બચ્ચું નું", "બચ્ચુંનું"]]
- **judge**: []

### row 98 (gu, correct) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Hole ની surgery આવે.
- **output**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Hole ની surgery આવે.
- **sop_target**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાંજ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈજ દો તમે. Okay, આની surgery આવે, Macular Holeની surgery આવે.
- **edits**: []
- **judge**: []

### row 99 (gu, minor) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Hole ની surgery આવે.
- **output**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Hole ની surgery આવે.
- **sop_target**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાંજ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈજ દો તમે. Okay, આની surgery આવે, Macular Holeની surgery આવે.
- **edits**: []
- **judge**: []

### row 181 (gu, minor) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: અને આમાં [L five]{L5} sacralization આવ્યું છે. તો [L four L five]{L4 L5} માં problem થોડો. [L five]{L5} જુઓ. Okay. આમાં [L five]{L5} means? [પાંચ]{5}માં મણકામાં. આ એક [વીસ]{20} છે, આ [વીસ]{20} છે, [અઢાર]{18}, આ [પંદર]{15} અને આ [દસ]{10}. hmm hmm hmm. એટલે આમાં સૌથી [L five]{L5} [S one]{S1} માં [દસ]{10} [m m]{mm} થઈ ગયેલી છે જગ્યા. ગાદી પરની જે હોય ને. Okay.
- **output**: અને આમાં [L five]{L5} sacralization આવ્યું છે. તો [L four L five]{L4 L5}માં problem થોડો. [L five]{L5} જુઓ. Okay. આમાં [L five]{L5} means? [પાંચ]{5}માં મણકામાં. આ એક [વીસ]{20} છે, આ [વીસ]{20} છે, [અઢાર]{18}, આ [પંદર]{15} અને આ [દસ]{10}. hmm hmm hmm. એટલે આમાં સૌથી [L five]{L5} [S one]{S1}માં [દસ]{10} [m m]{mm} થઈ ગયેલી છે જગ્યા. ગાદી પરની જે હોય ને. Okay.
- **sop_target**: અને આમાં [L five]{L5} sacralization આવ્યું છે. તો [L four L five]{L4 L5} માં problem થોડો. [L five]{L5} જુઓ. Okay. આમાં [L five]{L5} means? [પાંચ]{5}માં મણકામાં. આ એક [વીસ]{20} છે, આ [વીસ]{20} છે, [અઢાર]{18}, આ [પંદર]{15} અને આ [દસ]{10}. hmm hmm hmm. એટલે આમાં સૌથી [L five]{L5} [S one]{S1} માં [દસ]{10} [m m]{mm} થઈ ગયેલી છે જગ્યા. ગાદી પરની જે હોય ને. Okay.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[L four L five]{L4 L5} માં", "[L four L five]{L4 L5}માં"], ["SUFFIX_JOIN_BRACKET", "[S one]{S1} માં", "[S one]{S1}માં"]]
- **judge**: []

### row 388 (te, minor) ed_in=4 ed_out=5 fp=1 fn=2 verdict gold/eng=minor/minor
- **input**: ah, Melatonin ఏదన్నా ఇచ్చానా మీకు? last time. లేదండి. umm. ah, so what we will do is Nexito Plusని తీసేసి Nexito Forte చేద్దాం night.
- **output**: ah, Melatonin ఏదన్నా ఇచ్చానా మీకు? Last time. లేదండి. umm. ah, so what we will do is Nexito Plusని తీసేసి Nexito Forte చేద్దాం night.
- **sop_target**: ఆ. Melatonin ఏదన్నా ఇచ్చానా మీకు? last time. లేదండి. umm. ఆ. so what we will do is Nexito Plusని తీసేసి Nexito Forte చేద్దాం night.
- **edits**: [["SENT_START_CAP", "? last", "? Last"]]
- **judge**: []

### row 386 (te, minor) ed_in=5 ed_out=5 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: అది. ఇప్పుడు దీనికీ, మిరూ, ah పూర్తిగా కాలు అరిగిపోయిందా అంటే అలా అరిగిపోలా, okay. మధ్యలో నేను చెప్పినట్లు ఆది ఒకటి రెండు వైపులా గుజ్జు అయిపోతా ఉందది, గుజ్జు గుజ్జుగా అయిపోతా ఉంది, okay. కొంచమూ, దాన్ని ఆపటం కుడా కోసార్లు కొంచం కష్టంగానె ఉంటుంది, huh, అది ఒకటి. తర్వాత cushionలు ఒకటి పాడవుతున్నయి, huh, ఇక joint లోపలేదైతే smoothగా ఉండాలో దీని మీద coveringఉ, umm.
- **output**: అది. ఇప్పుడు దీనికీ, మిరూ, ah పూర్తిగా కాలు అరిగిపోయిందా అంటే అలా అరిగిపోలా, okay. మధ్యలో నేను చెప్పినట్లు ఆది ఒకటి రెండు వైపులా గుజ్జు అయిపోతా ఉందది, గుజ్జు గుజ్జుగా అయిపోతా ఉంది, okay. కొంచమూ, దాన్ని ఆపటం కుడా కోసార్లు కొంచం కష్టంగానె ఉంటుంది, huh, అది ఒకటి. తర్వాత cushionలు ఒకటి పాడవుతున్నయి, huh, ఇక joint లోపలేదైతే smoothగా ఉండాలో దీని మీద coveringఉ, umm.
- **sop_target**: అది. ఇప్పుడు దీనికీ, మిరూ, ఆ పూర్తిగా కాలు అరిగిపోయిందా అంటే అలా అరిగిపోలా. Okay. మధ్యలో నేను చెప్పినట్లు ఆది ఒకటి రెండు వైపులా గుజ్జు అయిపోతా ఉందది, గుజ్జు గుజ్జుగా అయిపోతా ఉంది. Okay. కొంచమూ, దాన్ని ఆపటం కుడా కోసార్లు కొంచం కష్టంగానె ఉంటుంది, huh, అది ఒకటి. తర్వాత cushionలు ఒకటి పాడవుతున్నయి, huh, ఇక joint లోపలేదైతే smoothగా ఉండాలో దీని మీద coveringఉ, umm.
- **edits**: []
- **judge**: []

### row 167 (gu, correct) ed_in=1 ed_out=2 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: Okay, ઠીક છે. અને કોઈ specific fruit ખરું કે એક તો તમે કેરી કીધું અત્યારે.  હા. season ની. season. બરાબર. જો season પ્રમાણે ખાશો ને તો એને કોઈ specific fruit હોય જેમાં calcium વધારે હોય, પણ એ આ season માં નહીં મળે.
- **output**: Okay, ઠીક છે. અને કોઈ specific fruit ખરું કે એક તો તમે કેરી કીધું અત્યારે. હા. Season ની. Season. બરાબર. જો season પ્રમાણે ખાશો ને તો એને કોઈ specific fruit હોય જેમાં calcium વધારે હોય, પણ એ આ season માં નહીં મળે.
- **sop_target**: Okay, ઠીક છે. અને કોઈ specific fruit ખરું કે એક તો તમે કેરી કીધું અત્યારે.  હા. season ની. season. બરાબર. જો season પ્રમાણે ખાશો ને તો એને કોઈ specific fruit હોય જેમાં calcium વધારે હોય, પણ એ આ season માં નહીં મળે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["SENT_START_CAP", ". season", ". Season"], ["SENT_START_CAP", ". season", ". Season"]]
- **judge**: []

### row 266 (te, minor) ed_in=4 ed_out=4 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: Sure I will speak. ah doctor నాకు కాళ్ళవాపులు ఒస్తున్నాయి. Doctor I have even dysuria.
- **output**: Sure I will speak. ah doctor నాకు కాళ్ళవాపులు ఒస్తున్నాయి. Doctor I have even dysuria.
- **sop_target**: Sure, I will speak uh, doctor నాకు కాళ్ళవాపులు ఒస్తున్నాయి. Doctor I have even Dysuria.
- **edits**: []
- **judge**: []

### row 328 (te, minor) ed_in=7 ed_out=3 fp=1 fn=2 verdict gold/eng=minor/minor
- **input**: uh నాకైతే ఇప్పుడు దేనికోసం అయితే, surgery చేసినామో  hmm uh Mucus Retention Cyst అంటారు దాన్ని. Okay  అదైతే ఉన్నట్లు ఏమీ అనిపియట్లేదు.  ah అది ఏమీలేదు sir అలా. అది generalగా transparentగా,  translucentగా ఉంటది.
- **output**: uh నాకైతే ఇప్పుడు దేనికోసం అయితే, surgery చేసినామో hmm uh Mucus Retention Cyst అంటారు దాన్ని. Okay అదైతే ఉన్నట్లు ఏమీ అనిపియట్లేదు. ah అది ఏమీలేదు sir అలా. అది generalగా transparentగా, translucentగా ఉంటది.
- **sop_target**: uh నాకైతే ఇప్పుడు దేనికోసం అయితే, surgery చేసినామో. hmm. uh, Mucus Retention Cyst అంటారు దాన్ని. Okay  అదైతే ఉన్నట్లు ఏమీ అనిపియట్లేదు.  ah అది ఏమీలేదు sir అలా. అది generalగా transparentగా,  translucentగా ఉంటది. 
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "]]
- **judge**: []

### row 44 (gu, minor) ed_in=4 ed_out=2 fp=1 fn=0 verdict gold/eng=minor/minor
- **input**: અને એટલા માટે જ આપણે second surgery avoid કરીયે છીએ, કેમ કે બધું ચોંટેલું હોય અંદર. hmm. પછી ખોટું મોઢા નું Paralysis પડી જાય કે હાથ પગ નું Paralysis પડી જાય, એ that is also not acceptable for any patient. તો જે નસ ને જે damage, damage ના કહેવાય, પણ જે heat મળી છે, એ ધીરે ધીરે recovery થય જાય? Yes, એ recover થાય ધીરે ધીરે. That's what I am telling you. hmm.
- **output**: અને એટલા માટે જ આપણે second surgery avoid કરીયે છીએ, કેમ કે બધું ચોંટેલું હોય અંદર. hmm. પછી ખોટું મોઢાનું Paralysis પડી જાય કે હાથ પગનું Paralysis પડી જાય, એ that is also not acceptable for any patient. તો જે નસને જે damage, damage ના કહેવાય, પણ જે heat મળી છે, એ ધીરે ધીરે recovery થય જાય? Yes, એ recover થાય ધીરે ધીરે. That's what I am telling you. hmm.
- **sop_target**: અને એટલા માટે જ આપણે second surgery avoid કરીયે છીએ, કેમ કે બધું ચોંટેલું હોય અંદર. hmm. પછી ખોટું મોઢાનું Paralysis પડી જાય કે હાથ પગ નું Paralysis પડી જાય, એ that is also not acceptable for any patient. તો જે નસને જે damage, damage ના કહેવાય, પણ જે heat મળી છે, એ ધીરે ધીરે recovery થય જાય? Yes, એ recover થાય ધીરે ધીરે. That's what I am telling you. hmm.
- **edits**: [["SUFFIX_JOIN_NATIVE", "મોઢા નું", "મોઢાનું"], ["SUFFIX_JOIN_NATIVE", "પગ નું", "પગનું"], ["SUFFIX_JOIN_NATIVE", "નસ ને", "નસને"]]
- **judge**: []

### row 175 (gu, major) ed_in=0 ed_out=2 fp=1 fn=0 verdict gold/eng=correct/minor
- **input**: રોજ સવારે એક જ જમ્યા પછી રોજ, lotion તો આ જ લગાવો. આ ત્રીસ ગોળી રાખો. આ ચહેરા ઉપર ચાલુ રાખજો Aadiબા. જેટલી વાર લગાઈ શકો એટલી વાર. ચાર પાંચ વખત લગાવો. હોવ. કાલથી ચાલુ કર્યુ છે એ તમ કીધું ચાર પાંચ. જેટલી વાર લાગે એટલી વાર ખાલી face પર.
- **output**: રોજ સવારે એક જ જમ્યા પછી રોજ, lotion તો આ જ લગાવો. આ ત્રીસ ગોળી રાખો. આ ચહેરા ઉપર ચાલુ રાખજો Aadi બા. જેટલી વાર લગાઈ શકો એટલી વાર. ચાર પાંચ વખત લગાવો. હોવ. કાલથી ચાલુ કર્યુ છે એ તમ કીધું ચાર પાંચ. જેટલી વાર લાગે એટલી વાર ખાલી face પર.
- **sop_target**: રોજ સવારે એક જ જમ્યા પછી રોજ, lotion તો આ જ લગાવો. આ ત્રીસ ગોળી રાખો. આ ચહેરા ઉપર ચાલુ રાખજો Aadiબા. જેટલી વાર લગાઈ શકો એટલી વાર. ચાર પાંચ વખત લગાવો. હોવ. કાલથી ચાલુ કર્યુ છે એ તમ કીધું ચાર પાંચ. જેટલી વાર લાગે એટલી વાર ખાલી face પર.
- **edits**: [["SPLIT_EXCEPTIONS", "Aadiબા", "Aadi બા"]]
- **judge**: []

### row 186 (gu, major) ed_in=4 ed_out=3 fp=0 fn=1 verdict gold/eng=minor/minor
- **input**: પછી મેં sensitive pro relief જે છે ને Colgate ખરીદી એટલે મને sensitivity જતી રહી. દુખાવાની દવા લેવી પડે છે? ના sir, મેં દવા નહોતી લીધી. મેં કીધું sir તો સાહેબ  પાસા આપશે તો. આપણે check up કરી લઈએ. જી sir.
- **output**: પછી મેં sensitive pro relief જે છે ને Colgate ખરીદી એટલે મને sensitivity જતી રહી. દુખાવાની દવા લેવી પડે છે? ના sir, મેં દવા નહોતી લીધી. મેં કીધું sir તો સાહેબ પાસા આપશે તો. આપણે check up કરી લઈએ. જી sir.
- **sop_target**: પછી મેં Sensitive Pro Relief જે છે ને Colgate ખરીદી એટલે મને sensitivity જતી રહી. દુખાવાની દવા લેવી પડે છે? ના sir, મેં દવા નહોતી લીધી. મેં કીધું sir તો સાહેબ  પાસા આપશે તો. આપણે check up કરી લઈએ. જી sir.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "]]
- **judge**: []

### row 227 (te, minor) ed_in=3 ed_out=3 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: ఇదీ. Yeah. So, next <is> ఏంటంటే over generalization. ఇదేంటంటే you ah నువ్వు ah యాప్ నువ్వు ఎప్పుడూ ఇంతే. నేనింతే ah.
- **output**: ఇదీ. Yeah. So, next <is> ఏంటంటే over generalization. ఇదేంటంటే you ah నువ్వు ah యాప్ నువ్వు ఎప్పుడూ ఇంతే. నేనింతే ah.
- **sop_target**: ఇదీ. Yeah. So, next <is> ఏంటంటే over generalization. ఇదేంటంటే you uh నువ్వు uh యాప్ నువ్వు ఎప్పుడూ ఇంతే. నేనింతే uh.
- **edits**: []
- **judge**: []


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 43 | 38 | 81 |
| SOP_RER | -0.543 | -0.040 | -0.247 |
| edit_P | 0.259 | 0.222 | 0.250 |
| edit_R | 0.318 | 0.051 | 0.148 |
| edit_F1 | 0.286 | 0.083 | 0.186 |
| identity_rate | 0.762 | 1.000 | 0.839 |
| identity_rate_lenient | 0.952 | 1.000 | 0.968 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 13.953 | 31.579 | 22.222 |
| plain_WER | 0.024 | 0.016 | 0.021 |
| mWER | 0.160 | 0.133 | 0.144 |
| PER | 0.025 | 0.117 | 0.064 |
| lint_remaining | 14 | 16 | 30 |
| verdict_acc_sop | 0.698 | 0.500 | 0.605 |
| verdict_macroF1_sop | 0.662 | 0.617 | 0.702 |
| verdict_acc_reviewer | 0.558 | 0.395 | 0.481 |
| cost_per_row | 0.021 | 0.022 | 0.022 |
| latency_per_row | 10.093 | 9.479 | 9.805 |
| plain_WER (input) | 0.016 | 0.016 | 0.016 |
| mWER (input) | 0.109 | 0.123 | 0.117 |
| PER (input) | 0.028 | 0.117 | 0.066 |
| lint_remaining (input) | 35 | 25 | 60 |

## Run info
- rows 81, wall 106s, new spend $1.772, opts {}
- prompt versions {"gemini": "v002", "gpt": "v003", "judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"shape:filler_punct_without_filler": 8, "lowercases_sentence_start": 4, "before_not_in_text": 2, "shape:native_join_not_a_listed_postposition": 1, "shape:num_pair_value_mismatch": 1, "shape:filler_ah_eh_shape": 1, "shape:script_rule_not_same_sound(translation?)": 1}