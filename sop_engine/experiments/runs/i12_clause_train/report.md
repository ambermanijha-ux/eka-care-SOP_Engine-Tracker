# Run i12_clause_train
Engine on train (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_coverage | 0.870 | 0.761 | 0.806 |
| SOP_fix_rate | 0.740 | 0.394 | 0.538 |
| SOP_RER | 0.056 | 0.229 | 0.158 |
| edit_P | 0.576 | 0.462 | 0.521 |
| edit_R | 0.740 | 0.394 | 0.538 |
| edit_F1 | 0.648 | 0.426 | 0.529 |
| identity_rate | 0.818 | 0.857 | 0.830 |
| identity_rate_lenient | 0.879 | 0.893 | 0.883 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 14.961 | 20.000 | 17.355 |
| plain_WER | 0.022 | 0.014 | 0.019 |
| mWER | 0.124 | 0.107 | 0.113 |
| PER | 0.020 | 0.086 | 0.049 |
| lint_remaining | 6 | 10 | 16 |
| verdict_acc_sop | 0.756 | 0.791 | 0.773 |
| verdict_macroF1_sop | 0.748 | 0.694 | 0.725 |
| verdict_acc_reviewer | 0.654 | 0.635 | 0.645 |
| cost_per_row | 0.027 | 0.027 | 0.027 |
| latency_per_row | 15.301 | 15.712 | 15.496 |
| plain_WER (input) | 0.014 | 0.022 | 0.017 |
| mWER (input) | 0.199 | 0.170 | 0.180 |
| PER (input) | 0.022 | 0.099 | 0.056 |
| lint_remaining (input) | 67 | 84 | 151 |

## Coverage (QC buckets): an SOP error counts as covered if fixed, or suggested/flagged at its place
| lang | bucket | n | fixed | suggested/flagged | missed | fix rate | coverage |
|---|---|---|---|---|---|---|---|
| gu | code | 57 | 47 | 4 | 6 | 0.825 | 0.895 |
| gu | llm | 20 | 10 | 6 | 4 | 0.500 | 0.800 |
| gu | audio_flag | 1 | 0 | 0 | 1 | 0.000 | 0.000 |
| gu | sop | 77 | 57 | 10 | 10 | 0.740 | 0.870 |
| gu | suggestions: at an SOP error | 33 | 9 | | | | 0.273 |
| gu | flags: at an SOP error | 69 | 11 | | | | 0.159 |
| te | code | 58 | 28 | 23 | 7 | 0.483 | 0.879 |
| te | llm | 51 | 15 | 17 | 19 | 0.294 | 0.627 |
| te | audio_flag | 27 | 1 | 25 | 1 | 0.037 | 0.963 |
| te | sop | 109 | 43 | 40 | 26 | 0.394 | 0.761 |
| te | suggestions: at an SOP error | 100 | 52 | | | | 0.520 |
| te | flags: at an SOP error | 165 | 55 | | | | 0.333 |
| all | code | 115 | 75 | 27 | 13 | 0.652 | 0.887 |
| all | llm | 71 | 25 | 23 | 23 | 0.352 | 0.676 |
| all | audio_flag | 28 | 1 | 25 | 2 | 0.036 | 0.929 |
| all | sop | 186 | 100 | 50 | 36 | 0.538 | 0.806 |
| all | suggestions: at an SOP error | 133 | 61 | | | | 0.459 |
| all | flags: at an SOP error | 234 | 66 | | | | 0.282 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 25 | 33 | 28 | 0.431 | 0.472 |
| Caps | 23 | 15 | 25 | 0.605 | 0.479 |
| combined word | 15 | 37 | 5 | 0.288 | 0.750 |
| Double Representation | 9 | 5 | 3 | 0.643 | 0.750 |
| Extra space | 14 | 0 | 1 | 1.000 | 0.933 |
| Spacing | 11 | 2 | 1 | 0.846 | 0.917 |
| Comma missed | 0 | 0 | 12 | - | 0.000 |
| Question mark | 0 | 0 | 4 | - | 0.000 |
| SOP not followed | 2 | 0 | 2 | 1.000 | 0.500 |
| Spell error | 1 | 0 | 3 | 1.000 | 0.250 |
| code switch | 0 | 0 | 2 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.381 R=0.558 F1=0.453
| category | tp | fp | fn |
|---|---|---|---|
| caps | 12 | 18 | 6 |
| double_rep | 5 | 8 | 0 |
| filler | 24 | 17 | 5 |
| punct | 0 | 0 | 24 |
| spacing | 12 | 37 | 3 |
| spell | 0 | 6 | 4 |

## 15 worst rows
### row 72 (gu, minor) ed_in=6 ed_out=12 fp=4 fn=2 verdict gold/eng=minor/minor
- **input**: હવે [L five]{L5} નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5} વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5} વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **output**: હવે [L five]{L5}નો જે supply હોય ને, આ રીતના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5} વાળો area છે. આ calfમાં હોય. hmm. ઠીક છે? So specific એનું connection calfમાં તમે કહો છો ને પગમાં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5} વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **sop_target**: હવે [L five]{L5}નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5}વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5}વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **edits**: [["SUFFIX_JOIN_NATIVE", "પગ માં", "પગમાં"], ["SUFFIX_JOIN_ENGLISH", "calf માં", "calfમાં"], ["SUFFIX_JOIN_ENGLISH", "calf માં", "calfમાં"], ["SUFFIX_JOIN_BRACKET", "[L five]{L5} નો", "[L five]{L5}નો"], ["SUFFIX_JOIN_NATIVE", "રીત ના", "રીતના"]]
- **judge**: []

### row 164 (gu, correct) ed_in=0 ed_out=8 fp=4 fn=0 verdict gold/eng=correct/minor
- **input**: ગઈ બીજ, હા, વસ્તુ છે એ. દીવા સ્વપ્ન એટલે દિવસ માં ના સૂવું. ઈ આ બધું વર્જ્ય છે. આ બધું avoid કરવાનું. એ બધું avoid કરશો ત્યારે જ તમારી body માં cough નહીં વધે અને ત્યારે જ બધું balance માં આવશે. Okay. અને cough વધશે તો પછી આ જે graph ઉપર જઈ રહ્યું છે ને, પછી થી નીચે આવી જશે. hmm hmm.
- **output**: ગઈ બીજ, હા, વસ્તુ છે એ. દીવા સ્વપ્ન એટલે દિવસમાં ના સૂવું. ઈ આ બધું વર્જ્ય છે. આ બધું avoid કરવાનું. એ બધું avoid કરશો ત્યારે જ તમારી bodyમાં cough નહીં વધે અને ત્યારે જ બધું balanceમાં આવશે. Okay. અને cough વધશે તો પછી આ જે graph ઉપર જઈ રહ્યું છે ને, પછીથી નીચે આવી જશે. hmm hmm.
- **sop_target**: ગઈ બીજ, હા, વસ્તુ છે એ. દીવા સ્વપ્ન એટલે દિવસ માં ના સૂવું. ઈ આ બધું વર્જ્ય છે. આ બધું avoid કરવાનું. એ બધું avoid કરશો ત્યારે જ તમારી body માં cough નહીં વધે અને ત્યારે જ બધું balance માં આવશે. Okay. અને cough વધશે તો પછી આ જે graph ઉપર જઈ રહ્યું છે ને, પછી થી નીચે આવી જશે. hmm hmm.
- **edits**: [["SUFFIX_JOIN_NATIVE", "પછી થી", "પછીથી"], ["SUFFIX_JOIN_ENGLISH", "balance માં", "balanceમાં"], ["SUFFIX_JOIN_ENGLISH", "body માં", "bodyમાં"], ["SUFFIX_JOIN_NATIVE", "દિવસ માં", "દિવસમાં"]]
- **judge**: []

### row 391 (te, minor) ed_in=10 ed_out=7 fp=3 fn=2 verdict gold/eng=minor/minor
- **input**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం  కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **output**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ, బాగుంటది ఆ, నిద్ర. Danger అంటాం కదా ఆ, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, Height safety, umm, ది uh sharp objects. Okay. ఆ.
- **sop_target**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ  బాగుంటది. ఆ నిద్ర. Danger అంటాం కదా ఆ , danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety. umm. umm. height safety, umm, ది uh sharp objects. Okay. ఆ.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["CAPS_MEDICAL", "height", "Height"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound ⟦ah⟧ directly answers the question 'నిద్ర బానే ఉంటదా?' (Is sleep good?) and is followed by the confirmation 'బాగుంటది' (it is good)."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound ⟦ah⟧ immediately follows 'బాగుంటది' (it is good) as an affirmation confirming the answer to the question about sleep."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound follows the tag question 'కదా' (right?) and confirms it before continuing the explanation, indicating it functions as 'yes'."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "

### row 129 (gu, correct) ed_in=3 ed_out=6 fp=3 fn=1 verdict gold/eng=correct/minor
- **input**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **output**: હવે શું થાય છે આપણા Indiaમાં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના. હા, તો આ fileની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhardમાં ઓલી dish જ આપીતી. હા. જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **sop_target**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["SUFFIX_JOIN_ENGLISH", "Wockhard માં", "Wockhardમાં"], ["SUFFIX_JOIN_ENGLISH", "file ની", "fileની"], ["SUFFIX_JOIN_ENGLISH", "India માં", "Indiaમાં"]]
- **judge**: []

### row 302 (te, minor) ed_in=8 ed_out=6 fp=2 fn=3 verdict gold/eng=minor/minor
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ఆ రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, General Anesthesia, hmm.
- **sop_target**: uh రేపు చేసేస్తా. umm. రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: [["CAPS_MEDICAL", "general anesthesia", "General Anesthesia"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound is used at the very beginning of the turn to mean 'yes' or 'okay' before confirming that the surgery will be done tomorrow."]]

### row 358 (te, minor) ed_in=4 ed_out=6 fp=2 fn=1 verdict gold/eng=minor/minor
- **input**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **output**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But uh, uh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **sop_target**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder. huh. You could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad. hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **edits**: [["FILLER_AH_EH", "eh", "uh"], ["FILLER_AH_EH", "eh", "uh"]]
- **judge**: []

### row 139 (gu, major) ed_in=2 ed_out=5 fp=2 fn=2 verdict gold/eng=minor/minor
- **input**: એમ થાય દાદર ચડવામાં તકલીફ પડે. આ બે ત્રણ દિવસ થી એવું થાય છે. હા. Mehul ભાઈ, મારું કેહવું એવું થાય છે. હરખું cardiac ને બતાઈ દયો.
- **output**: એમ થાય દાદર ચડવામાં તકલીફ પડે. આ બે ત્રણ દિવસથી એવું થાય છે. હા. Mehul ભાઈ, મારું કેહવું એવું થાય છે. હરખું cardiacને બતાઈ દયો.
- **sop_target**: એમ થાય દાદર ચડવામાં તકલીફ પડે. આ બે ત્રણ દિવસ થી એવું થાય છે? હા. Mehul ભાઈ, મારું કેહવું એવું થાય છે. હરખું Cardiac ને બતાઈ દયો.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "cardiac ને", "cardiacને"], ["SUFFIX_JOIN_NATIVE", "દિવસ થી", "દિવસથી"]]
- **judge**: []

### row 335 (te, minor) ed_in=5 ed_out=6 fp=1 fn=1 verdict gold/eng=minor/minor
- **input**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది, hmm ఇలా కూర్చొని పని చేయాలంటే, hmm, okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **output**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది, hmm ఇలా కూర్చొని పని చేయాలంటే, hmm, okay. అదే అదే <is> మొన్న Neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **sop_target**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది. hmm. ఇలా కూర్చొని పని చేయాలంటే. hmm. Okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **edits**: [["CAPS_MEDICAL", "neurologist", "Neurologist"]]
- **judge**: []

### row 410 (te, minor) ed_in=1 ed_out=5 fp=2 fn=1 verdict gold/eng=minor/minor
- **input**: Egg పెరిగిందా? Release అయిందా అంటే release అయింది. Sperm count చూస్తే [వంద]{100}. లోపలికి పొయినంక ఏమైతుందనేది again మనకి తెలవవు. Microscopically అంటే sperm పోయి egg ని కలుస్తుందా? Fertilization అవుతుందా? పోనీ baby form అయినంక అది మళ్ళా <is> uterus లోకి పోతుందా లేదా? ఎందుకంటే ఇవన్నీ tube లో అవుతాయి tube వరకు పోవాలె tube నుంచి మళ్ళా baby uterus.
- **output**: Egg పెరిగిందా? Release అయిందా అంటే release అయింది. Sperm count చూస్తే [వంద]{100}. లోపలికి పొయినంక ఏమైతుందనేది again మనకి తెలవవు. Microscopically అంటే sperm పోయి eggని కలుస్తుందా? Fertilization అవుతుందా? పోనీ baby form అయినంక అది మళ్ళా <is> uterus లోకి పోతుందా లేదా? ఎందుకంటే ఇవన్నీ tubeలో అవుతాయి tube వరకు పోవాలె tube నుంచి మళ్ళా baby uterus.
- **sop_target**: Egg పెరిగిందా? Release అయిందా అంటే release అయింది. Sperm count చూస్తే [వంద]{100}. లోపలికి పొయినంక ఏమైతుందనేది again మనకి తెలవవు. Microscopically, అంటే sperm పోయి egg ని కలుస్తుందా? Fertilization అవుతుందా? పోనీ baby form అయినంక అది మళ్ళా <is> uterus లోకి పోతుందా లేదా? ఎందుకంటే ఇవన్నీ tube లో అవుతాయి tube వరకు పోవాలె tube నుంచి మళ్ళా baby uterus.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "tube లో", "tubeలో"], ["SUFFIX_JOIN_ENGLISH", "egg ని", "eggని"]]
- **judge**: []

### row 22 (gu, minor) ed_in=6 ed_out=4 fp=2 fn=0 verdict gold/eng=minor/minor
- **input**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે orthopedic surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine surgeon. Spine surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **output**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે Orthopedic Surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine Surgeon. Spine Surgeon એટલે Orthopedic surgeryમાં જે spineની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા Neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ Anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **sop_target**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે Orthopedic Surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine Surgeon. Spine Surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા Neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ Anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **edits**: [["CAPS_MEDICAL", "orthopedic surgeon", "Orthopedic Surgeon"], ["CAPS_MEDICAL", "Spine surgeon", "Spine Surgeon"], ["CAPS_MEDICAL", "Spine surgeon", "Spine Surgeon"], ["CAPS_MEDICAL", "neurosurgeon", "Neurosurgeon"], ["CAPS_MEDICAL", "anaesthetist", "Anaesthetist"], ["SUFFIX_JOIN_ENGLISH", "spine ની", "spineની"], ["SUFFIX_JOIN_ENGLISH", "surgery માં", "surgeryમાં"]]
- **judge**: []

### row 30 (gu, minor) ed_in=2 ed_out=5 fp=1 fn=1 verdict gold/eng=minor/minor
- **input**: આટલું ત્રણ વસ્તુ કરશો એ like તમારો જે pain છે એ ફરીથી પાછો ના આવે. તમારે આ આખા ત્રણે phase પૂરા કરવા compulsory છે તમે કોઈ પણ ગોળી લો, તેનો dose ખતમ કરો, હા, ને એના માટે. I know થોડું અમુક ઘણી વાર બધા patients ને exercise નો phase આવે ને એટલે એવું થાય કે હવે કંટાળો આવે છે pain જતું રહ્યું છે પણ માય હું બધાને .
- **output**: આટલું ત્રણ વસ્તુ કરશો એ like તમારો જે pain છે એ ફરીથી પાછો ના આવે. તમારે આ આખા ત્રણે phase પૂરા કરવા compulsory છે તમે કોઈ પણ ગોળી લો, તેનો dose ખતમ કરો, હા, ને એના માટે. I know થોડું અમુક ઘણી વાર બધા patientsને exerciseનો phase આવે ને એટલે એવું થાય કે હવે કંટાળો આવે છે pain જતું રહ્યું છે પણ માય હું બધાને.
- **sop_target**: આટલું ત્રણ વસ્તુ કરશો, એ like તમારો જે pain છે એ ફરીથી પાછો ના આવે. તમારે આ આખા ત્રણે phase પૂરા કરવા compulsory છે તમે કોઈ પણ ગોળી લો, તેનો dose ખતમ કરો, હા, ને એના માટે. I know થોડું અમુક ઘણી વાર બધા patients ને exercise નો phase આવે ને એટલે એવું થાય કે હવે કંટાળો આવે છે pain જતું રહ્યું છે પણ માય હું બધાને .
- **edits**: [["WS_SPACE_BEFORE_PUNCT", " .", "."], ["SUFFIX_JOIN_ENGLISH", "exercise નો", "exerciseનો"], ["SUFFIX_JOIN_ENGLISH", "patients ને", "patientsને"]]
- **judge**: []

### row 66 (gu, minor) ed_in=8 ed_out=6 fp=0 fn=2 verdict gold/eng=minor/minor
- **input**: Okay, અત્યારે હું ટીપા ન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctor ને બતાવી દઈએ. Okay? હું અત્યારે ટીપા ન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામે જ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **output**: Okay, અત્યારે હું ટીપા ન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctorને બતાવી દઈએ. Okay? હું અત્યારે ટીપા ન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામે જ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **sop_target**: Okay, અત્યારે હું ટીપાન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctorને બતાવી દઈએ. Okay? હું અત્યારે ટીપાન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામેજ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "doctor ને", "doctorને"]]
- **judge**: []

### row 69 (gu, minor) ed_in=9 ed_out=5 fp=1 fn=1 verdict gold/eng=minor/minor
- **input**: પછી spicy માં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે, okay, ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ season માં અત્યાર? આ season માં. Okay. અત્યારથી લઈને.
- **output**: પછી spicyમાં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે, okay, ખાવામાં. એનું તડકા નાખી શકો. Okay. તે coughને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ seasonમાં અત્યાર? આ seasonમાં. Okay. અત્યારથી લઈને.
- **sop_target**: પછી spicyમાં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે. Okay. ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ seasonમાં અત્યાર? આ seasonમાં. Okay. અત્યારથી લઈને.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "season માં", "seasonમાં"], ["SUFFIX_JOIN_ENGLISH", "season માં", "seasonમાં"], ["SUFFIX_JOIN_ENGLISH", "cough ને", "coughને"], ["SUFFIX_JOIN_ENGLISH", "spicy માં", "spicyમાં"]]
- **judge**: []

### row 133 (gu, correct) ed_in=0 ed_out=4 fp=2 fn=0 verdict gold/eng=correct/minor
- **input**: Okay, હાલ secondary, uh, secondary infertilityનું patient છે. Since, ah, try to conceive two થી three years થી જ કરે છે. પણ હજી તો, infertility માટે કરો છો, okay?
- **output**: Okay, હાલ secondary, uh, secondary infertilityનું patient છે. Since, ah, try to conceive twoથી three yearsથી જ કરે છે. પણ હજી તો, infertility માટે કરો છો, okay?
- **sop_target**: Okay, હાલ secondary, uh, secondary infertilityનું patient છે. Since, ah, try to conceive two થી three years થી જ કરે છે. પણ હજી તો, infertility માટે કરો છો, okay?
- **edits**: [["SUFFIX_JOIN_ENGLISH", "years થી", "yearsથી"], ["SUFFIX_JOIN_ENGLISH", "two થી", "twoથી"]]
- **judge**: []

### row 160 (gu, major) ed_in=6 ed_out=4 fp=2 fn=0 verdict gold/eng=minor/minor
- **input**: અવાશે અહીંયા exercise માટે? પર આવું જ પડશે, huh. <is>. હા basically શું છે કે તમારા case માં minimum thirty, હું આમ તો શું હોય, કોઈને પાંચ દિવસ ની જરૂર હોય, કોઈ દસ દિવસ ની. હવે તમારો thirty years થી છે, તો treatment અમારી જેવા minimum thirty sessions તો compulsory થશે. ત્રીસ દિવસ ની. ત્રીસ દિવસ તો compulsory થશે. એક બે દિવસ તમને હું.
- **output**: અવાશે અહીંયા exercise માટે? પર આવું જ પડશે, huh. <is>. હા basically શું છે કે તમારા caseમાં minimum thirty, હું આમ તો શું હોય, કોઈને પાંચ દિવસની જરૂર હોય, કોઈ દસ દિવસની. હવે તમારો thirty yearsથી છે, તો treatment અમારી જેવા minimum thirty sessions તો compulsory થશે. ત્રીસ દિવસની. ત્રીસ દિવસ તો compulsory થશે. એક બે દિવસ તમને હું.
- **sop_target**: અવાશે અહીંયા exercise માટે? પર આવું જ પડશે, huh. <is>. હા basically શું છે કે તમારા case માં minimum thirty, હું આમ તો શું હોય, કોઈને પાંચ દિવસની જરૂર હોય, કોઈ દસ દિવસની. હવે તમારો thirty years થી છે, તો treatment અમારી જેવા minimum thirty sessions તો compulsory થશે. ત્રીસ દિવસની. ત્રીસ દિવસ તો compulsory થશે. એક બે દિવસ તમને હું.
- **edits**: [["SUFFIX_JOIN_NATIVE", "દિવસ ની", "દિવસની"], ["SUFFIX_JOIN_ENGLISH", "years થી", "yearsથી"], ["SUFFIX_JOIN_NATIVE", "દિવસ ની", "દિવસની"], ["SUFFIX_JOIN_NATIVE", "દિવસ ની", "દિવસની"], ["SUFFIX_JOIN_ENGLISH", "case માં", "caseમાં"]]
- **judge**: []


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_coverage | 0.831 | 0.740 | 0.775 |
| SOP_fix_rate | 0.677 | 0.337 | 0.467 |
| SOP_RER | -0.209 | 0.153 | 0.014 |
| edit_P | 0.444 | 0.376 | 0.411 |
| edit_R | 0.677 | 0.337 | 0.467 |
| edit_F1 | 0.537 | 0.355 | 0.438 |
| identity_rate | 0.818 | 0.857 | 0.830 |
| identity_rate_lenient | 0.879 | 0.893 | 0.883 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 14.961 | 20.000 | 17.355 |
| plain_WER | 0.023 | 0.016 | 0.020 |
| mWER | 0.157 | 0.125 | 0.137 |
| PER | 0.023 | 0.088 | 0.052 |
| lint_remaining | 6 | 10 | 16 |
| verdict_acc_sop | 0.756 | 0.791 | 0.773 |
| verdict_macroF1_sop | 0.748 | 0.694 | 0.725 |
| verdict_acc_reviewer | 0.654 | 0.635 | 0.645 |
| cost_per_row | 0.027 | 0.027 | 0.027 |
| latency_per_row | 15.301 | 15.712 | 15.496 |
| plain_WER (input) | 0.013 | 0.021 | 0.016 |
| mWER (input) | 0.157 | 0.159 | 0.159 |
| PER (input) | 0.018 | 0.099 | 0.055 |
| lint_remaining (input) | 67 | 84 | 151 |

## Run info
- rows 242, wall 166s, new spend $3.170, opts {}
- prompt versions {"gemini": "v003", "gpt": "v005", "judge": "v001", "ah_judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"lowercases_sentence_start": 28, "before_not_in_text": 3, "shape:script_rule_not_same_sound(translation?)": 3, "shape:num_words_language_unknown(audio)": 2, "shape:spelling_change_outside_its_bracket_side": 2, "shape:spelling_rule_not_a_respelling": 2, "shape:filler_map_violated": 1, "rule_not_owned_by_stage": 1}