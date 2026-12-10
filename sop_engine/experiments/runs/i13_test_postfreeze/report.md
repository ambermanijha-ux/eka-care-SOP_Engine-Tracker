# Run i13_test_postfreeze
Engine on test (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 43 | 38 | 81 |
| SOP_coverage | 1.000 | 0.812 | 0.885 |
| SOP_fix_rate | 1.000 | 0.312 | 0.577 |
| SOP_RER | -0.214 | 0.185 | 0.010 |
| edit_P | 0.476 | 0.500 | 0.484 |
| edit_R | 1.000 | 0.312 | 0.577 |
| edit_F1 | 0.645 | 0.385 | 0.526 |
| identity_rate | 0.667 | 0.900 | 0.742 |
| identity_rate_lenient | 0.762 | 0.900 | 0.806 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 6.977 | 15.789 | 11.111 |
| plain_WER | 0.032 | 0.013 | 0.025 |
| mWER | 0.113 | 0.096 | 0.103 |
| PER | 0.025 | 0.117 | 0.064 |
| lint_remaining | 5 | 5 | 10 |
| verdict_acc_sop | 0.744 | 0.658 | 0.704 |
| verdict_macroF1_sop | 0.723 | 0.763 | 0.792 |
| verdict_acc_reviewer | 0.535 | 0.553 | 0.543 |
| cost_per_row | 0.026 | 0.025 | 0.025 |
| latency_per_row | 14.558 | 15.202 | 14.860 |
| plain_WER (input) | 0.016 | 0.016 | 0.016 |
| mWER (input) | 0.160 | 0.144 | 0.151 |
| PER (input) | 0.032 | 0.117 | 0.068 |
| lint_remaining (input) | 32 | 25 | 57 |

## Coverage (QC buckets): an SOP error counts as covered if fixed, or suggested/flagged at its place
| lang | bucket | n | fixed | suggested/flagged | missed | fix rate | coverage |
|---|---|---|---|---|---|---|---|
| gu | code | 16 | 16 | 0 | 0 | 1.000 | 1.000 |
| gu | llm | 4 | 4 | 0 | 0 | 1.000 | 1.000 |
| gu | audio_flag | 2 | 0 | 2 | 0 | 0.000 | 1.000 |
| gu | sop | 20 | 20 | 0 | 0 | 1.000 | 1.000 |
| gu | suggestions: at an SOP error | 12 | 3 | | | | 0.250 |
| gu | flags: at an SOP error | 13 | 2 | | | | 0.154 |
| te | code | 17 | 8 | 8 | 1 | 0.471 | 0.941 |
| te | llm | 15 | 2 | 8 | 5 | 0.133 | 0.667 |
| te | audio_flag | 11 | 0 | 9 | 2 | 0.000 | 0.818 |
| te | sop | 32 | 10 | 16 | 6 | 0.312 | 0.812 |
| te | suggestions: at an SOP error | 25 | 8 | | | | 0.320 |
| te | flags: at an SOP error | 46 | 24 | | | | 0.522 |
| all | code | 33 | 24 | 8 | 1 | 0.727 | 0.970 |
| all | llm | 19 | 6 | 8 | 5 | 0.316 | 0.737 |
| all | audio_flag | 13 | 0 | 11 | 2 | 0.000 | 0.846 |
| all | sop | 52 | 30 | 16 | 6 | 0.577 | 0.885 |
| all | suggestions: at an SOP error | 37 | 11 | | | | 0.297 |
| all | flags: at an SOP error | 59 | 26 | | | | 0.441 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 7 | 8 | 10 | 0.467 | 0.412 |
| combined word | 5 | 18 | 0 | 0.217 | 1.000 |
| Caps | 5 | 4 | 7 | 0.556 | 0.417 |
| Extra space | 9 | 2 | 1 | 0.818 | 0.900 |
| Comma missed | 0 | 0 | 3 | - | 0.000 |
| Double Representation | 2 | 0 | 0 | 1.000 | 1.000 |
| Spacing | 2 | 0 | 0 | 1.000 | 1.000 |
| Punctuation | 0 | 0 | 1 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.390 R=0.500 F1=0.438
| category | tp | fp | fn |
|---|---|---|---|
| caps | 6 | 4 | 1 |
| double_rep | 1 | 0 | 0 |
| filler | 6 | 6 | 5 |
| punct | 0 | 0 | 10 |
| spacing | 3 | 15 | 0 |

## 15 worst rows
### row 2 (gu, major) ed_in=6 ed_out=5 fp=3 fn=0 verdict gold/eng=minor/minor
- **input**: પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય,  hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm.  અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ part માં paralysis થવાનો risk રહેતું હોય છે.
- **output**: પણ કોઈક વાર અમુક દર્દીઓમાં એવું થાય, hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગમાં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.
- **sop_target**: પણ કોઈક વાર અમુક દર્દીઓ માં એવું થાય. hmm કે જ્યારે પણ operation કરતા હોય, તો brain hyper react કરે. hmm. અને કોઈક ભાગ માં blood vessel માંથી લોહી પહોંચવાનું ઓછું થઈ જાય. એ partમાં Paralysis થવાનો risk રહેતું હોય છે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["CAPS_MEDICAL", "paralysis", "Paralysis"], ["SUFFIX_JOIN_ENGLISH", "part માં", "partમાં"], ["SUFFIX_JOIN_NATIVE", "ભાગ માં", "ભાગમાં"], ["SUFFIX_JOIN_NATIVE", "દર્દીઓ માં", "દર્દીઓમાં"]]
- **judge**: []

### row 137 (gu, minor) ed_in=2 ed_out=5 fp=3 fn=0 verdict gold/eng=correct/minor
- **input**: પેશાબમાં બળતરા? ah, રાત્રે પેશાબ મારે કરવા ઉઠવું પડે છે. મતલબ કે બે થી ત્રણ વાર વધારે ઉઠવું પડે એવું લાગે છે મને. Sonography કે કોઈ report કરાવ્યા હતા પહેલા? ના sir, Sonography નો report નોતો કરાયો. સાહેબે કીધું તમારી પાહે જાય ને તયે કરાઈ દેજો .
- **output**: પેશાબમાં બળતરા? હા, રાત્રે પેશાબ મારે કરવા ઉઠવું પડે છે. મતલબ કે બેથી ત્રણ વાર વધારે ઉઠવું પડે એવું લાગે છે મને. Sonography કે કોઈ report કરાવ્યા હતા પહેલા? ના sir, Sonographyનો report નોતો કરાયો. સાહેબે કીધું તમારી પાહે જાય ને તયે કરાઈ દેજો.
- **sop_target**: પેશાબમાં બળતરા? uh, રાત્રે પેશાબ મારે કરવા ઉઠવું પડે છે. મતલબ કે બે થી ત્રણ વાર વધારે ઉઠવું પડે એવું લાગે છે મને. Sonography કે કોઈ report કરાવ્યા હતા પહેલા? ના sir, Sonography નો report નોતો કરાયો. સાહેબે કીધું તમારી પાહે જાય ને તયે કરાઈ દેજો .
- **edits**: [["WS_SPACE_BEFORE_PUNCT", " .", "."], ["SUFFIX_JOIN_ENGLISH", "Sonography નો", "Sonographyનો"], ["SUFFIX_JOIN_NATIVE", "બે થી", "બેથી"], ["AFFIRMATION_NOT_FILLER", "ah", "હા"]]
- **judge**: []

### row 167 (gu, correct) ed_in=1 ed_out=5 fp=3 fn=0 verdict gold/eng=correct/minor
- **input**: Okay, ઠીક છે. અને કોઈ specific fruit ખરું કે એક તો તમે કેરી કીધું અત્યારે.  હા. season ની. season. બરાબર. જો season પ્રમાણે ખાશો ને તો એને કોઈ specific fruit હોય જેમાં calcium વધારે હોય, પણ એ આ season માં નહીં મળે.
- **output**: Okay, ઠીક છે. અને કોઈ specific fruit ખરું કે એક તો તમે કેરી કીધું અત્યારે. હા. Seasonની. Season. બરાબર. જો season પ્રમાણે ખાશો ને તો એને કોઈ specific fruit હોય જેમાં calcium વધારે હોય, પણ એ આ seasonમાં નહીં મળે.
- **sop_target**: Okay, ઠીક છે. અને કોઈ specific fruit ખરું કે એક તો તમે કેરી કીધું અત્યારે.  હા. season ની. season. બરાબર. જો season પ્રમાણે ખાશો ને તો એને કોઈ specific fruit હોય જેમાં calcium વધારે હોય, પણ એ આ season માં નહીં મળે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["SENT_START_CAP", ". season", ". Season"], ["SENT_START_CAP", ". season", ". Season"], ["SUFFIX_JOIN_ENGLISH", "season માં", "seasonમાં"], ["SUFFIX_JOIN_ENGLISH", "Season ની", "Seasonની"]]
- **judge**: []

### row 388 (te, minor) ed_in=4 ed_out=5 fp=2 fn=2 verdict gold/eng=minor/minor
- **input**: ah, Melatonin ఏదన్నా ఇచ్చానా మీకు? last time. లేదండి. umm. ah, so what we will do is Nexito Plusని తీసేసి Nexito Forte చేద్దాం night.
- **output**: uh, Melatonin ఏదన్నా ఇచ్చానా మీకు? Last time. లేదండి. umm. ah, so what we will do is Nexito Plusని తీసేసి Nexito Forte చేద్దాం night.
- **sop_target**: ఆ. Melatonin ఏదన్నా ఇచ్చానా మీకు? last time. లేదండి. umm. ఆ. so what we will do is Nexito Plusని తీసేసి Nexito Forte చేద్దాం night.
- **edits**: [["SENT_START_CAP", "? last", "? Last"], ["FILLER_AH_EH", "ah", "uh"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound ⟦ah⟧ is used at the very beginning of a turn to initiate a question, serving as a hesitation or conversational filler rather than an affirmation."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "unsure", "The sound ⟦ah⟧ follows the filler 'umm' and precedes the doctor's decision 'so what we will do is', indicating a pause for thinking rather than an affirmation."]]

### row 4 (gu, correct) ed_in=1 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: See the hands ની length જોઈ તમે? આ થોડું distance માં છે આ. હાથ તો તમે જોવો normally જ મૂકેલો છે. hmm. પણ જે આવશે એ capture કરશે. ખબર છે? આખું આમ તો open cloth સાથે proper પેલું એ હોય, પણ આપણે બહાર  અમે એ નથી કહેતા skin tight કપડામાં હોય. પણ આ તમારું skinny હતું એટલે આમાં ખબર પડી ગઈ. hmm. એટલે આખો plan એવી રીતના જતો હોય.
- **output**: See the handsની length જોઈ તમે? આ થોડું distanceમાં છે આ. હાથ તો તમે જોવો normally જ મૂકેલો છે. hmm. પણ જે આવશે એ capture કરશે. ખબર છે? આખું આમ તો open cloth સાથે proper પેલું એ હોય, પણ આપણે બહાર અમે એ નથી કહેતા skin tight કપડામાં હોય. પણ આ તમારું skinny હતું એટલે આમાં ખબર પડી ગઈ. hmm. એટલે આખો plan એવી રીતના જતો હોય.
- **sop_target**: See the hands ની length જોઈ તમે? આ થોડું distance માં છે આ. હાથ તો તમે જોવો normally જ મૂકેલો છે. hmm. પણ જે આવશે એ capture કરશે. ખબર છે? આખું આમ તો open cloth સાથે proper પેલું એ હોય, પણ આપણે બહાર  અમે એ નથી કહેતા skin tight કપડામાં હોય. પણ આ તમારું skinny હતું એટલે આમાં ખબર પડી ગઈ. hmm. એટલે આખો plan એવી રીતના જતો હોય.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["SUFFIX_JOIN_ENGLISH", "distance માં", "distanceમાં"], ["SUFFIX_JOIN_ENGLISH", "hands ની", "handsની"]]
- **judge**: []

### row 38 (gu, minor) ed_in=1 ed_out=4 fp=2 fn=0 verdict gold/eng=minor/minor
- **input**: તો uh આ doctor uh Sanjeev Bhatia, cardiologist સાહેબ છે, એમણે જોયેલું જ છે. એમને બતાડજો. તો પછી એ Bhatia સાહેબ તમને [B P]{BP} ની દવા લખી આપે અત્યારે. અને પછી આગળની દવા તમારે જો [B P]{BP} normal રહેતું હોય તો ચાલુ રાખજો નઇતર પછી તમારે મહિના પછી ત્યાં સાહેબને મળીને [B P]{BP} ની દવા જે આઘી પાછી કરવી હોય એ કરાઈ દેજો.
- **output**: તો uh આ doctor uh Sanjeev Bhatia, Cardiologist સાહેબ છે, એમણે જોયેલું જ છે. એમને બતાડજો. તો પછી એ Bhatia સાહેબ તમને [B P]{BP}ની દવા લખી આપે અત્યારે. અને પછી આગળની દવા તમારે જો [B P]{BP} normal રહેતું હોય તો ચાલુ રાખજો નઇતર પછી તમારે મહિના પછી ત્યાં સાહેબને મળીને [B P]{BP}ની દવા જે આઘી પાછી કરવી હોય એ કરાઈ દેજો.
- **sop_target**: તો uh આ doctor uh Sanjeev Bhatia, Cardiologist સાહેબ છે, એમણે જોયેલું જ છે. એમને બતાડજો. તો પછી એ Bhatia સાહેબ તમને [B P]{BP} ની દવા લખી આપે અત્યારે. અને પછી આગળની દવા તમારે જો [B P]{BP} normal રહેતું હોય તો ચાલુ રાખજો નઇતર પછી તમારે મહિના પછી ત્યાં સાહેબને મળીને [B P]{BP} ની દવા જે આઘી પાછી કરવી હોય એ કરાઈ દેજો.
- **edits**: [["CAPS_MEDICAL", "cardiologist", "Cardiologist"], ["SUFFIX_JOIN_BRACKET", "[B P]{BP} ની", "[B P]{BP}ની"], ["SUFFIX_JOIN_BRACKET", "[B P]{BP} ની", "[B P]{BP}ની"]]
- **judge**: []

### row 44 (gu, minor) ed_in=4 ed_out=4 fp=2 fn=0 verdict gold/eng=minor/minor
- **input**: અને એટલા માટે જ આપણે second surgery avoid કરીયે છીએ, કેમ કે બધું ચોંટેલું હોય અંદર. hmm. પછી ખોટું મોઢા નું Paralysis પડી જાય કે હાથ પગ નું Paralysis પડી જાય, એ that is also not acceptable for any patient. તો જે નસ ને જે damage, damage ના કહેવાય, પણ જે heat મળી છે, એ ધીરે ધીરે recovery થય જાય? Yes, એ recover થાય ધીરે ધીરે. That's what I am telling you. hmm.
- **output**: અને એટલા માટે જ આપણે second surgery avoid કરીયે છીએ, કેમ કે બધું ચોંટેલું હોય અંદર. hmm. પછી ખોટું મોઢાનું Paralysis પડી જાય કે હાથ પગનું Paralysis પડી જાય, એ that is also not acceptable for any patient. તો જે નસને જે damage, damageના કહેવાય, પણ જે heat મળી છે, એ ધીરે ધીરે recovery થય જાય? Yes, એ recover થાય ધીરે ધીરે. That's what I am telling you. hmm.
- **sop_target**: અને એટલા માટે જ આપણે second surgery avoid કરીયે છીએ, કેમ કે બધું ચોંટેલું હોય અંદર. hmm. પછી ખોટું મોઢાનું Paralysis પડી જાય કે હાથ પગ નું Paralysis પડી જાય, એ that is also not acceptable for any patient. તો જે નસને જે damage, damage ના કહેવાય, પણ જે heat મળી છે, એ ધીરે ધીરે recovery થય જાય? Yes, એ recover થાય ધીરે ધીરે. That's what I am telling you. hmm.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "damage ના", "damageના"], ["SUFFIX_JOIN_NATIVE", "પગ નું", "પગનું"], ["SUFFIX_JOIN_NATIVE", "મોઢા નું", "મોઢાનું"], ["SUFFIX_JOIN_NATIVE", "નસ ને", "નસને"]]
- **judge**: []

### row 65 (gu, correct) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: બચ્ચું કેટલું small છે? એક વર્ષ નું થઈ ગયું. I, I was here in that hotel for night. મને એમ થયુ કે અહિયા કાંય problem થય. Okay, સારું. અને feeding બચ્ચું નું ચાલુ છે? હા.
- **output**: બચ્ચું કેટલું small છે? એક વર્ષનું થઈ ગયું. I, I was here in that hotel for night. મને એમ થયુ કે અહિયા કાંય problem થય. Okay, સારું. અને feeding બચ્ચુંનું ચાલુ છે? હા.
- **sop_target**: બચ્ચું કેટલું small છે? એક વર્ષ નું થઈ ગયું. I, I was here in that hotel for night. મને એમ થયુ કે અહિયા કાંય problem થય. Okay, સારું. અને feeding બચ્ચું નું ચાલુ છે? હા.
- **edits**: [["SUFFIX_JOIN_NATIVE", "બચ્ચું નું", "બચ્ચુંનું"], ["SUFFIX_JOIN_NATIVE", "વર્ષ નું", "વર્ષનું"]]
- **judge**: []

### row 181 (gu, minor) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: અને આમાં [L five]{L5} sacralization આવ્યું છે. તો [L four L five]{L4 L5} માં problem થોડો. [L five]{L5} જુઓ. Okay. આમાં [L five]{L5} means? [પાંચ]{5}માં મણકામાં. આ એક [વીસ]{20} છે, આ [વીસ]{20} છે, [અઢાર]{18}, આ [પંદર]{15} અને આ [દસ]{10}. hmm hmm hmm. એટલે આમાં સૌથી [L five]{L5} [S one]{S1} માં [દસ]{10} [m m]{mm} થઈ ગયેલી છે જગ્યા. ગાદી પરની જે હોય ને. Okay.
- **output**: અને આમાં [L five]{L5} sacralization આવ્યું છે. તો [L four L five]{L4 L5}માં problem થોડો. [L five]{L5} જુઓ. Okay. આમાં [L five]{L5} means? [પાંચ]{5}માં મણકામાં. આ એક [વીસ]{20} છે, આ [વીસ]{20} છે, [અઢાર]{18}, આ [પંદર]{15} અને આ [દસ]{10}. hmm hmm hmm. એટલે આમાં સૌથી [L five]{L5} [S one]{S1}માં [દસ]{10} [m m]{mm} થઈ ગયેલી છે જગ્યા. ગાદી પરની જે હોય ને. Okay.
- **sop_target**: અને આમાં [L five]{L5} sacralization આવ્યું છે. તો [L four L five]{L4 L5} માં problem થોડો. [L five]{L5} જુઓ. Okay. આમાં [L five]{L5} means? [પાંચ]{5}માં મણકામાં. આ એક [વીસ]{20} છે, આ [વીસ]{20} છે, [અઢાર]{18}, આ [પંદર]{15} અને આ [દસ]{10}. hmm hmm hmm. એટલે આમાં સૌથી [L five]{L5} [S one]{S1} માં [દસ]{10} [m m]{mm} થઈ ગયેલી છે જગ્યા. ગાદી પરની જે હોય ને. Okay.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[S one]{S1} માં", "[S one]{S1}માં"], ["SUFFIX_JOIN_BRACKET", "[L four L five]{L4 L5} માં", "[L four L five]{L4 L5}માં"]]
- **judge**: []

### row 328 (te, minor) ed_in=7 ed_out=4 fp=2 fn=1 verdict gold/eng=minor/minor
- **input**: uh నాకైతే ఇప్పుడు దేనికోసం అయితే, surgery చేసినామో  hmm uh Mucus Retention Cyst అంటారు దాన్ని. Okay  అదైతే ఉన్నట్లు ఏమీ అనిపియట్లేదు.  ah అది ఏమీలేదు sir అలా. అది generalగా transparentగా,  translucentగా ఉంటది.
- **output**: uh నాకైతే ఇప్పుడు దేనికోసం అయితే, surgery చేసినామో hmm uh Mucus Retention Cyst అంటారు దాన్ని. Okay అదైతే ఉన్నట్లు ఏమీ అనిపియట్లేదు. ఆ అది ఏమీలేదు sir అలా. అది generalగా transparentగా, translucentగా ఉంటది.
- **sop_target**: uh నాకైతే ఇప్పుడు దేనికోసం అయితే, surgery చేసినామో. hmm. uh, Mucus Retention Cyst అంటారు దాన్ని. Okay  అదైతే ఉన్నట్లు ఏమీ అనిపియట్లేదు.  ah అది ఏమీలేదు sir అలా. అది generalగా transparentగా,  translucentగా ఉంటది. 
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound ⟦ah⟧ is followed by 'అది ఏమీలేదు sir అలా', which confirms and agrees with the previous statement that the cyst is no longer felt."]]

### row 386 (te, minor) ed_in=5 ed_out=5 fp=1 fn=3 verdict gold/eng=minor/minor
- **input**: అది. ఇప్పుడు దీనికీ, మిరూ, ah పూర్తిగా కాలు అరిగిపోయిందా అంటే అలా అరిగిపోలా, okay. మధ్యలో నేను చెప్పినట్లు ఆది ఒకటి రెండు వైపులా గుజ్జు అయిపోతా ఉందది, గుజ్జు గుజ్జుగా అయిపోతా ఉంది, okay. కొంచమూ, దాన్ని ఆపటం కుడా కోసార్లు కొంచం కష్టంగానె ఉంటుంది, huh, అది ఒకటి. తర్వాత cushionలు ఒకటి పాడవుతున్నయి, huh, ఇక joint లోపలేదైతే smoothగా ఉండాలో దీని మీద coveringఉ, umm.
- **output**: అది. ఇప్పుడు దీనికీ, మిరూ, uh పూర్తిగా కాలు అరిగిపోయిందా అంటే అలా అరిగిపోలా, okay. మధ్యలో నేను చెప్పినట్లు ఆది ఒకటి రెండు వైపులా గుజ్జు అయిపోతా ఉందది, గుజ్జు గుజ్జుగా అయిపోతా ఉంది, okay. కొంచమూ, దాన్ని ఆపటం కుడా కోసార్లు కొంచం కష్టంగానె ఉంటుంది, huh, అది ఒకటి. తర్వాత cushionలు ఒకటి పాడవుతున్నయి, huh, ఇక joint లోపలేదైతే smoothగా ఉండాలో దీని మీద coveringఉ, umm.
- **sop_target**: అది. ఇప్పుడు దీనికీ, మిరూ, ఆ పూర్తిగా కాలు అరిగిపోయిందా అంటే అలా అరిగిపోలా. Okay. మధ్యలో నేను చెప్పినట్లు ఆది ఒకటి రెండు వైపులా గుజ్జు అయిపోతా ఉందది, గుజ్జు గుజ్జుగా అయిపోతా ఉంది. Okay. కొంచమూ, దాన్ని ఆపటం కుడా కోసార్లు కొంచం కష్టంగానె ఉంటుంది, huh, అది ఒకటి. తర్వాత cushionలు ఒకటి పాడవుతున్నయి, huh, ఇక joint లోపలేదైతే smoothగా ఉండాలో దీని మీద coveringఉ, umm.
- **edits**: [["FILLER_AH_EH", "ah", "uh"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound ⟦ah⟧ occurs mid-sentence after 'మిరూ' (you) and before 'పూర్తిగా' (completely) as the speaker pauses to formulate their thought, indicating a hesitation."]]

### row 98 (gu, correct) ed_in=6 ed_out=4 fp=0 fn=0 verdict gold/eng=minor/minor
- **input**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Hole ની surgery આવે.
- **output**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Holeની surgery આવે.
- **sop_target**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાંજ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈજ દો તમે. Okay, આની surgery આવે, Macular Holeની surgery આવે.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "Hole ની", "Holeની"]]
- **judge**: []

### row 99 (gu, minor) ed_in=6 ed_out=4 fp=0 fn=0 verdict gold/eng=minor/minor
- **input**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Hole ની surgery આવે.
- **output**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાં જ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈ જ દો તમે. Okay, આની surgery આવે, Macular Holeની surgery આવે.
- **sop_target**: એટલે આમ ટપકા વધુ દેખાય છે તમને? ના, હવે હાલ તો નથ દેખાતા. હમણાંજ. Okay, okay. હવે એક વખત પડદાના doctorને બતાઈજ દો તમે. Okay, આની surgery આવે, Macular Holeની surgery આવે.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "Hole ની", "Holeની"]]
- **judge**: []

### row 266 (te, minor) ed_in=4 ed_out=4 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: Sure I will speak. ah doctor నాకు కాళ్ళవాపులు ఒస్తున్నాయి. Doctor I have even dysuria.
- **output**: Sure I will speak. ah doctor నాకు కాళ్ళవాపులు ఒస్తున్నాయి. Doctor I have even dysuria.
- **sop_target**: Sure, I will speak uh, doctor నాకు కాళ్ళవాపులు ఒస్తున్నాయి. Doctor I have even Dysuria.
- **edits**: []
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "unsure", "The sound follows the patient's agreement to speak and introduces their medical complaint to the doctor, functioning as an acknowledgement or 'yes/okay' (ఆ)."]]

### row 343 (te, minor) ed_in=2 ed_out=2 fp=2 fn=2 verdict gold/eng=minor/minor
- **input**: So ఈలోపు ఏదైనా ఇబ్బంది ఉంటే మాకు message చేయండి మేము మీకు, ah, get back అవుతాం. Okay అండి. Okay, ah, ఏదైనా ఒకవేళు నిద్ర గనక ఒస్తే అది వాడిన తర్వాతా, night timeకి మార్చండి.
- **output**: So ఈలోపు ఏదైనా ఇబ్బంది ఉంటే మాకు message చేయండి మేము మీకు, uh, get back అవుతాం. Okay అండి. Okay, uh, ఏదైనా ఒకవేళు నిద్ర గనక ఒస్తే అది వాడిన తర్వాతా, night timeకి మార్చండి.
- **sop_target**: So ఈలోపు ఏదైనా ఇబ్బంది ఉంటే మాకు message చేయండి మేము మీకు, ఆ, get back అవుతాం. Okay అండి. Okay, ఆ, ఏదైనా ఒకవేళు నిద్ర గనక ఒస్తే అది వాడిన తర్వాతా, night timeకి మార్చండి.
- **edits**: [["FILLER_AH_EH", "ah", "uh"], ["FILLER_AH_EH", "ah", "uh"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound ⟦ah⟧ is used as a filler pause between 'మేము మీకు' and 'get back అవుతాం' while the speaker is formulating their sentence."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "hesitation", "The sound is used as a filler pause between 'Okay' and the next instruction 'ఏదైనా ఒకవేళు', indicating hesitation rather than an affirmation."]]


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 43 | 38 | 81 |
| SOP_coverage | 1.000 | 0.750 | 0.829 |
| SOP_fix_rate | 1.000 | 0.214 | 0.463 |
| SOP_RER | -0.657 | 0.020 | -0.259 |
| edit_P | 0.310 | 0.300 | 0.306 |
| edit_R | 1.000 | 0.214 | 0.463 |
| edit_F1 | 0.473 | 0.250 | 0.369 |
| identity_rate | 0.667 | 0.900 | 0.742 |
| identity_rate_lenient | 0.762 | 0.900 | 0.806 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 6.977 | 15.789 | 11.111 |
| plain_WER | 0.032 | 0.013 | 0.025 |
| mWER | 0.147 | 0.118 | 0.131 |
| PER | 0.028 | 0.117 | 0.066 |
| lint_remaining | 5 | 5 | 10 |
| verdict_acc_sop | 0.744 | 0.658 | 0.704 |
| verdict_macroF1_sop | 0.723 | 0.763 | 0.792 |
| verdict_acc_reviewer | 0.535 | 0.553 | 0.543 |
| cost_per_row | 0.026 | 0.025 | 0.025 |
| latency_per_row | 14.558 | 15.202 | 14.860 |
| plain_WER (input) | 0.016 | 0.016 | 0.016 |
| mWER (input) | 0.109 | 0.123 | 0.117 |
| PER (input) | 0.028 | 0.117 | 0.066 |
| lint_remaining (input) | 32 | 25 | 57 |

## Run info
- rows 81, wall 25s, new spend $0.020, opts {}
- prompt versions {"gemini": "v003", "gpt": "v004", "judge": "v001", "ah_judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"before_not_in_text": 2, "rule_not_owned_by_stage": 2, "shape:num_pair_value_mismatch": 1, "shape:script_rule_not_same_sound(translation?)": 1, "native_content_changed": 1, "empty_or_noop": 1, "lowercases_sentence_start": 1}