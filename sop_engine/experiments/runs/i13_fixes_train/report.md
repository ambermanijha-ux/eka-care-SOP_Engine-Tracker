# Run i13_fixes_train
Engine on train (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_coverage | 0.844 | 0.807 | 0.823 |
| SOP_fix_rate | 0.753 | 0.376 | 0.532 |
| SOP_RER | 0.056 | 0.196 | 0.138 |
| edit_P | 0.574 | 0.512 | 0.547 |
| edit_R | 0.753 | 0.376 | 0.532 |
| edit_F1 | 0.652 | 0.434 | 0.540 |
| identity_rate | 0.818 | 0.893 | 0.840 |
| identity_rate_lenient | 0.879 | 0.929 | 0.894 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 11.024 | 27.826 | 19.008 |
| plain_WER | 0.021 | 0.016 | 0.019 |
| mWER | 0.124 | 0.118 | 0.120 |
| PER | 0.020 | 0.091 | 0.052 |
| lint_remaining | 6 | 28 | 34 |
| verdict_acc_sop | 0.764 | 0.757 | 0.760 |
| verdict_macroF1_sop | 0.755 | 0.719 | 0.736 |
| verdict_acc_reviewer | 0.646 | 0.574 | 0.612 |
| cost_per_row | 0.027 | 0.027 | 0.027 |
| latency_per_row | 14.460 | 17.043 | 15.687 |
| plain_WER (input) | 0.014 | 0.022 | 0.017 |
| mWER (input) | 0.199 | 0.170 | 0.180 |
| PER (input) | 0.022 | 0.099 | 0.056 |
| lint_remaining (input) | 67 | 84 | 151 |

## Coverage (QC buckets): an SOP error counts as covered if fixed, or suggested/flagged at its place
| lang | bucket | n | fixed | suggested/flagged | missed | fix rate | coverage |
|---|---|---|---|---|---|---|---|
| gu | code | 57 | 47 | 5 | 5 | 0.825 | 0.912 |
| gu | llm | 20 | 11 | 2 | 7 | 0.550 | 0.650 |
| gu | audio_flag | 1 | 0 | 0 | 1 | 0.000 | 0.000 |
| gu | sop | 77 | 58 | 7 | 12 | 0.753 | 0.844 |
| gu | suggestions: at an SOP error | 32 | 8 | | | | 0.250 |
| gu | flags: at an SOP error | 32 | 7 | | | | 0.219 |
| te | code | 58 | 28 | 25 | 5 | 0.483 | 0.914 |
| te | llm | 51 | 13 | 22 | 16 | 0.255 | 0.686 |
| te | audio_flag | 27 | 1 | 25 | 1 | 0.037 | 0.963 |
| te | sop | 109 | 41 | 47 | 21 | 0.376 | 0.807 |
| te | suggestions: at an SOP error | 80 | 34 | | | | 0.425 |
| te | flags: at an SOP error | 147 | 71 | | | | 0.483 |
| all | code | 115 | 75 | 30 | 10 | 0.652 | 0.913 |
| all | llm | 71 | 24 | 24 | 23 | 0.338 | 0.676 |
| all | audio_flag | 28 | 1 | 25 | 2 | 0.036 | 0.929 |
| all | sop | 186 | 99 | 54 | 33 | 0.532 | 0.823 |
| all | suggestions: at an SOP error | 112 | 42 | | | | 0.375 |
| all | flags: at an SOP error | 179 | 78 | | | | 0.436 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 20 | 18 | 33 | 0.526 | 0.377 |
| Caps | 23 | 15 | 25 | 0.605 | 0.479 |
| combined word | 15 | 37 | 5 | 0.288 | 0.750 |
| Double Representation | 9 | 7 | 3 | 0.562 | 0.750 |
| Extra space | 14 | 2 | 1 | 0.875 | 0.933 |
| Spacing | 11 | 3 | 1 | 0.786 | 0.917 |
| Comma missed | 0 | 0 | 12 | - | 0.000 |
| Question mark | 0 | 0 | 4 | - | 0.000 |
| SOP not followed | 4 | 0 | 0 | 1.000 | 1.000 |
| Spell error | 3 | 0 | 1 | 1.000 | 0.750 |
| code switch | 0 | 0 | 2 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.351 R=0.495 F1=0.410
| category | tp | fp | fn |
|---|---|---|---|
| caps | 12 | 18 | 6 |
| double_rep | 5 | 12 | 0 |
| filler | 17 | 10 | 12 |
| punct | 0 | 0 | 24 |
| spacing | 12 | 38 | 3 |
| spell | 1 | 9 | 3 |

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

### row 391 (te, minor) ed_in=10 ed_out=8 fp=3 fn=3 verdict gold/eng=minor/minor
- **input**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం  కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **output**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ, బాగుంటది ah, నిద్ర. Danger అంటాం కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, Height safety, umm, ది uh sharp objects. Okay. ఆ.
- **sop_target**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ  బాగుంటది. ఆ నిద్ర. Danger అంటాం కదా ఆ , danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety. umm. umm. height safety, umm, ది uh sharp objects. Okay. ఆ.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["CAPS_MEDICAL", "height", "Height"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound ⟦ah⟧ directly answers the question 'నిద్ర బానే ఉంటదా?' (Is sleep good?) and is followed by the confirmation 'బాగుంటది' (it is good)."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "unsure", "The sound ⟦ah⟧ immediately follows 'బాగుంటది' (it is good) as an affirmation confirming the answer to the question about sleep."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "unsure", "The sound follows the tag question 'కదా' (right?) and confirms it before continuing the explanation, indicating it functions as 'yes'."], ["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "y

### row 129 (gu, correct) ed_in=3 ed_out=6 fp=3 fn=1 verdict gold/eng=correct/minor
- **input**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **output**: હવે શું થાય છે આપણા Indiaમાં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના. હા, તો આ fileની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhardમાં ઓલી dish જ આપીતી. હા. જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **sop_target**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["SUFFIX_JOIN_ENGLISH", "Wockhard માં", "Wockhardમાં"], ["SUFFIX_JOIN_ENGLISH", "file ની", "fileની"], ["SUFFIX_JOIN_ENGLISH", "India માં", "Indiaમાં"]]
- **judge**: []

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

### row 302 (te, minor) ed_in=8 ed_out=6 fp=1 fn=3 verdict gold/eng=minor/minor
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, General Anesthesia, hmm.
- **sop_target**: uh రేపు చేసేస్తా. umm. రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: [["CAPS_MEDICAL", "general anesthesia", "General Anesthesia"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "unsure", "The sound is used at the very beginning of the turn to mean 'yes' or 'okay' before confirming that the surgery will be done tomorrow."]]

### row 335 (te, minor) ed_in=5 ed_out=6 fp=1 fn=1 verdict gold/eng=minor/minor
- **input**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది, hmm ఇలా కూర్చొని పని చేయాలంటే, hmm, okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **output**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది, hmm ఇలా కూర్చొని పని చేయాలంటే, hmm, okay. అదే అదే <is> మొన్న Neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **sop_target**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది. hmm. ఇలా కూర్చొని పని చేయాలంటే. hmm. Okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **edits**: [["CAPS_MEDICAL", "neurologist", "Neurologist"]]
- **judge**: []

### row 342 (te, minor) ed_in=4 ed_out=5 fp=2 fn=2 verdict gold/eng=minor/major
- **input**: వి మరి నెల రోజుల్ రాసిండ్రు వద్దు మనకు నేను వేరే గోలీ రాసిస్తాను, ఇది ఏందో చెప్పండి మనకి <is>, ఇది Vitamin D కొనుక్కున్నారు గాబట్టి ఏసుకోవచ్చు, huh, దీంతోటి ఏం problem ఏమి ఉండది ఇదేంటి ఇది, Nyle [sixty K]{60k} ఎన్ని ఇచ్చిండ్రు అమ్మ ఇవి? అవి నాలుగు ఇచ్చిండ్రు, ah ఏసుకోండి ఏం కాదు వారానికొ.
- **output**: వి మరి నెల రోజుల్ రాసిండ్రు వద్దు మనకు నేను వేరే గోలీ రాసిస్తాను, ఇది ఏందో చెప్పండి మనకి <is>, ఇది Vitamin D కొనుక్కున్నారు గాబట్టి ఏసుకోవచ్చు, huh, దీంతోటి ఏం problem ఏమి ఉండది ఇదేంటి ఇది, [Nyle sixty K]{Nyle 60K} ఎన్ని ఇచ్చిండ్రు అమ్మ ఇవి? అవి నాలుగు ఇచ్చిండ్రు, ఆ ఏసుకోండి ఏం కాదు వారానికొ.
- **sop_target**: వి మరి నెల రోజుల్ రాసిండ్రు వద్దు మనకు నేను వేరే గోలీ రాసిస్తాను, ఇది, ఏందో చెప్పండి మనకి <is>, ఇది Vitamin D కొనుక్కున్నారు గాబట్టి ఏసుకోవచ్చు. huh, దీంతోటి ఏం problem ఏమి ఉండది ఇదేంటి ఇది, Nyle [sixty K]{60k} ఎన్ని ఇచ్చిండ్రు అమ్మ ఇవి? అవి నాలుగు ఇచ్చిండ్రు. ఆ ఏసుకోండి ఏం కాదు వారానికొ.
- **edits**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ"], ["DOUBLE_REP_DRUG_LETTERS", "Nyle [sixty K]{60k}", "[Nyle sixty K]{Nyle 60K}"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah", "ఆ", "yes", "The sound ⟦ah⟧ acknowledges the patient's answer 'అవి నాలుగు ఇచ్చిండ్రు' (they gave four) before the doctor gives instructions to take them."]]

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


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_coverage | 0.800 | 0.788 | 0.793 |
| SOP_fix_rate | 0.692 | 0.337 | 0.473 |
| SOP_RER | -0.209 | 0.119 | -0.007 |
| edit_P | 0.446 | 0.438 | 0.442 |
| edit_R | 0.692 | 0.337 | 0.473 |
| edit_F1 | 0.542 | 0.380 | 0.457 |
| identity_rate | 0.818 | 0.893 | 0.840 |
| identity_rate_lenient | 0.879 | 0.929 | 0.894 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 11.024 | 27.826 | 19.008 |
| plain_WER | 0.022 | 0.017 | 0.020 |
| mWER | 0.157 | 0.130 | 0.140 |
| PER | 0.023 | 0.091 | 0.053 |
| lint_remaining | 6 | 28 | 34 |
| verdict_acc_sop | 0.764 | 0.757 | 0.760 |
| verdict_macroF1_sop | 0.755 | 0.719 | 0.736 |
| verdict_acc_reviewer | 0.646 | 0.574 | 0.612 |
| cost_per_row | 0.027 | 0.027 | 0.027 |
| latency_per_row | 14.460 | 17.043 | 15.687 |
| plain_WER (input) | 0.013 | 0.021 | 0.016 |
| mWER (input) | 0.157 | 0.159 | 0.159 |
| PER (input) | 0.018 | 0.099 | 0.055 |
| lint_remaining (input) | 67 | 84 | 151 |

## Run info
- rows 242, wall 188s, new spend $3.450, opts {}
- prompt versions {"gemini": "v003", "gpt": "v004", "judge": "v001", "ah_judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"lowercases_sentence_start": 25, "rule_not_owned_by_stage": 10, "before_not_in_text": 4, "shape:script_rule_not_same_sound(translation?)": 2, "shape:spelling_rule_not_a_respelling": 2, "empty_or_noop": 1, "shape:spelling_change_outside_its_bracket_side": 1, "shape:filler_map_violated": 1}