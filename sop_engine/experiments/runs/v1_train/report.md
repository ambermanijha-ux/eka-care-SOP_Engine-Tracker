# Run v1_train
Engine on train (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_RER | -0.112 | -0.274 | -0.207 |
| edit_P | 0.473 | 0.257 | 0.357 |
| edit_R | 0.738 | 0.287 | 0.459 |
| edit_F1 | 0.577 | 0.271 | 0.402 |
| identity_rate | 0.758 | 0.643 | 0.723 |
| identity_rate_lenient | 0.803 | 0.643 | 0.755 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 14.961 | 20.000 | 17.355 |
| plain_WER | 0.021 | 0.024 | 0.022 |
| mWER | 0.164 | 0.167 | 0.166 |
| PER | 0.033 | 0.148 | 0.085 |
| lint_remaining | 1 | 20 | 21 |
| verdict_acc_sop | 0.772 | 0.678 | 0.727 |
| verdict_macroF1_sop | 0.767 | 0.639 | 0.710 |
| verdict_acc_reviewer | 0.661 | 0.670 | 0.665 |
| cost_per_row | 0.020 | 0.021 | 0.021 |
| latency_per_row | 9.848 | 10.783 | 10.292 |
| plain_WER (input) | 0.014 | 0.022 | 0.017 |
| mWER (input) | 0.199 | 0.170 | 0.180 |
| PER (input) | 0.022 | 0.099 | 0.056 |
| lint_remaining (input) | 69 | 86 | 155 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| Caps | 22 | 48 | 26 | 0.314 | 0.458 |
| filler error | 13 | 35 | 41 | 0.271 | 0.241 |
| combined word | 17 | 44 | 8 | 0.279 | 0.680 |
| Punctuation | 7 | 23 | 21 | 0.233 | 0.250 |
| Question mark | 2 | 14 | 2 | 0.125 | 0.500 |
| Comma missed | 1 | 5 | 11 | 0.167 | 0.083 |
| Double Representation | 10 | 5 | 2 | 0.667 | 0.833 |
| Extra space | 12 | 0 | 3 | 1.000 | 0.800 |
| Spacing | 11 | 1 | 1 | 0.917 | 0.917 |
| OTHER | 0 | 5 | 0 | 0.000 | - |
| SOP not followed | 2 | 0 | 2 | 1.000 | 0.500 |
| Spell error | 2 | 0 | 2 | 1.000 | 0.500 |
| code switch | 2 | 0 | 0 | 1.000 | 1.000 |
| filler missed | 0 | 1 | 0 | 0.000 | - |
| missed word | 0 | 1 | 0 | 0.000 | - |

## Review comments (category-level vs SOP-class reviewer entries): P=0.270 R=0.611 F1=0.374
| category | tp | fp | fn |
|---|---|---|---|
| caps | 14 | 33 | 4 |
| double_rep | 5 | 9 | 0 |
| filler | 18 | 17 | 11 |
| punct | 8 | 41 | 16 |
| spacing | 13 | 47 | 2 |
| spell | 0 | 10 | 4 |

## 15 worst rows
### row 391 (te, minor) ed_in=10 ed_out=13 fp=6 fn=7 verdict gold/eng=minor/minor
- **input**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం  కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **output**: One to two step instructions. umm, umm, అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది uh, నిద్ర. Danger అంటాం కదా? uh, danger awareness నేర్పియ్యాలి. umm, umm, road safety, fire safety, umm, umm, height safety, umm, ది uh, sharp objects. Okay. uh.
- **sop_target**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ  బాగుంటది. ఆ నిద్ర. Danger అంటాం కదా ఆ , danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety. umm. umm. height safety, umm, ది uh sharp objects. Okay. ఆ.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["FILLER_AH_EH", "బాగుంటది ah, నిద్ర", "బాగుంటది uh, నిద్ర"], ["FILLER_AH_EH", "కదా ah, danger", "కదా uh, danger"], ["FILLER_AH_EH", "Okay. ah.", "Okay. uh."], ["FILLER_PUNCT", "umm అది", "umm, అది"], ["QUESTION_MARK", "కదా", "కదా?"], ["FILLER_PUNCT", "umm road", "umm, road"], ["FILLER_PUNCT", "uh sharp", "uh, sharp"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "నిద్ర బానే ఉంటదా? ah, బాగుంటది", "నిద్ర బానే ఉంటదా? ఆ, బాగుంటది", "reject", "The 'ah' here functions as a filler or hesitation sound before the patient confirms the sleep is good, not as a direct yes/acknowledgment."]]

### row 133 (gu, correct) ed_in=0 ed_out=8 fp=5 fn=0 verdict gold/eng=correct/minor
- **input**: Okay, હાલ secondary, uh, secondary infertilityનું patient છે. Since, ah, try to conceive two થી three years થી જ કરે છે. પણ હજી તો, infertility માટે કરો છો, okay?
- **output**: Okay, હાલ secondary, uh, Secondary Infertilityનું patient છે. Since, uh, try to conceive twoથી three yearsથી જ કરે છે. પણ હજી તો, Infertility માટે કરો છો, okay?
- **sop_target**: Okay, હાલ secondary, uh, secondary infertilityનું patient છે. Since, ah, try to conceive two થી three years થી જ કરે છે. પણ હજી તો, infertility માટે કરો છો, okay?
- **edits**: [["FILLER_AH_EH", "ah", "uh"], ["SUFFIX_JOIN_ENGLISH", "two થી", "twoથી"], ["SUFFIX_JOIN_ENGLISH", "years થી", "yearsથી"], ["CAPS_MEDICAL", "secondary infertilityનું", "Secondary Infertilityનું"], ["CAPS_MEDICAL", "infertility માટે", "Infertility માટે"]]
- **judge**: []

### row 352 (te, minor) ed_in=5 ed_out=8 fp=4 fn=4 verdict gold/eng=minor/minor
- **input**: ah, కానీ emotional regulations లేదు. So అది లేదు. Safety awareness? అంటే భయం ఉంటది, umm వాడికి వాడే ఉంటాడు, ఏమన్నా తగిలిద్దేమో అని, ah తెలుసు umm little care. ఎప్పడైనా తగిల్నా, ఇప్పుడు బండి మీద వెనకమాల కూర్చోబెట్టుకున్నా పడిపోతామేమో, umm అని జాగ్రత్తగా పట్టు.
- **output**: ah, కానీ emotional regulations లేదు. So అది లేదు. Safety awareness? అంటే భయం ఉంటది, umm, వాడికి వాడే ఉంటాడు, ఏమన్నా తగిలిద్దేమో అని, uh, తెలుసు umm, little care. ఎప్పడైనా తగిల్నా, ఇప్పుడు బండి మీద వెనకమాల కూర్చోబెట్టుకున్నా పడిపోతామేమో, umm, అని జాగ్రత్తగా పట్టు.
- **sop_target**: ఆ, కానీ emotional regulations లేదు. So అది లేదు. Safety awareness? అంటే భయం ఉంటది, umm వాడికి వాడే ఉంటాడు, ఏమన్నా తగిలిద్దేమో అని. ఆ తెలుసు umm little care. ఎప్పడైనా తగిల్నా, ఇప్పుడు బండి మీద వెనకమాల కూర్చోబెట్టుకున్నా పడిపోతామేమో. umm. అని జాగ్రత్తగా పట్టు.
- **edits**: [["FILLER_AH_EH", "అని, ah తెలుసు", "అని, uh తెలుసు"], ["FILLER_PUNCT", "umm వాడికి", "umm, వాడికి"], ["FILLER_PUNCT", "uh తెలుసు", "uh, తెలుసు"], ["FILLER_PUNCT", "umm little", "umm, little"], ["FILLER_PUNCT", "umm అని", "umm, అని"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah, కానీ", "ఆ, కానీ", "reject", "The interjection 'ah' here functions as a hesitation or thinking sound before continuing the thought, not as a yes/acknowledgement reply."]]

### row 358 (te, minor) ed_in=4 ed_out=8 fp=4 fn=3 verdict gold/eng=minor/minor
- **input**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **output**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by Physiotherapy. Okay. Okay? huh. But uh, uh, if the, oh freeze is so bad, hmm, Physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **sop_target**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder. huh. You could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad. hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **edits**: [["FILLER_AH_EH", "eh", "uh"], ["FILLER_AH_EH", "eh", "uh"], ["CAPS_MEDICAL", "by physiotherapy", "by Physiotherapy"], ["CAPS_MEDICAL", "hmm, physiotherapy", "hmm, Physiotherapy"]]
- **judge**: []

### row 77 (gu, minor) ed_in=1 ed_out=6 fp=5 fn=1 verdict gold/eng=minor/minor
- **input**: બરાબર છે? હવે તો Radiationને બી ખાસો time થઈ ગયો. Radiationને આપડે six month થઈ ગયા. છ મહિના થઈ જશે. Novemberમાં six month થશે. [ત્રણ છ]{03/06}એ, Radiation completed on [Three June Twenty Five]{03/06/2025} બરાબર? હાં. એટલે now we can go for dilatation. કોઈ વાંધો નથી. Endoscopy અને guided dilatation. Doctor Bhavesh Thakkar ને બતાઈ દેશુ. હા. એ પ્રમાણે dilatation કરશે. બરાબર?
- **output**: બરાબર છે? હવે તો Radiationને બી ખાસો time થઈ ગયો. Radiationને આપડે six month થઈ ગયા. છ મહિના થઈ જશે. Novemberમાં six month થશે. [ત્રણ છ]{03/06}એ, Radiation completed on [three June twenty five]{03/06/2025} બરાબર? હાં. એટલે now we can go for Dilatation. કોઈ વાંધો નથી. Endoscopy અને guided Dilatation. Doctor Bhavesh Thakkarને બતાઈ દેશુ. હા. એ પ્રમાણે Dilatation કરશે. બરાબર?
- **sop_target**: બરાબર છે? હવે તો Radiationને બી ખાસો time થઈ ગયો. Radiationને આપડે six month થઈ ગયા. છ મહિના થઈ જશે. Novemberમાં six month થશે. [ત્રણ છ]{03/06}એ, Radiation completed on [three june twenty five]{03/06/2025} બરાબર? હાં. એટલે now we can go for dilatation. કોઈ વાંધો નથી. Endoscopy અને guided dilatation. Doctor Bhavesh Thakkar ને બતાઈ દેશુ. હા. એ પ્રમાણે dilatation કરશે. બરાબર?
- **edits**: [["SUFFIX_JOIN_ENGLISH", "Thakkar ને", "Thakkarને"], ["DATE_SPOKEN_CASE", "[Three June Twenty Five]{03/06/2025}", "[three June twenty five]{03/06/2025}"], ["CAPS_MEDICAL", "dilatation", "Dilatation"], ["CAPS_MEDICAL", "dilatation", "Dilatation"], ["CAPS_MEDICAL", "dilatation", "Dilatation"]]
- **judge**: []

### row 412 (te, minor) ed_in=1 ed_out=7 fp=4 fn=1 verdict gold/eng=minor/minor
- **input**: Constipation కూడా on and off అప్పుడు start అయింది. umm. దాంతో పాటు sleep disturbancesఉ, దాంతో పాటు మనకు panic attacks కూడా ఆ timeలో. Ma'am panic attacks ఇంకా అప్పుడు కాదు <is> ఏ అప్పుడు నుండి start అయింది. ah అదే okay. So around that time only study related nights ah stress start అయ్యాక start అయింది.
- **output**: Constipation కూడా on and off అప్పుడు start అయింది. umm. దాంతో పాటు sleep disturbancesఉ, దాంతో పాటు మనకు Panic Attacks కూడా ఆ timeలో. Ma'am Panic Attacks ఇంకా అప్పుడు కాదు <is> ఏ అప్పుడు నుండి start అయింది. uh, అదే okay. So around that time only study related nights uh, stress start అయ్యాక start అయింది.
- **sop_target**: Constipation కూడా on and off అప్పుడు start అయింది. umm. దాంతో పాటు sleep disturbancesఉ, దాంతో పాటు మనకు panic attacks కూడా ఆ timeలో. Ma'am panic attacks ఇంకా అప్పుడు కాదు <is> ఏ అప్పుడు నుండి start అయింది. uh అదే okay. So around that time only study related nights ah stress start అయ్యాక start అయింది.
- **edits**: [["FILLER_AH_EH", "ah అదే okay", "uh అదే okay"], ["FILLER_AH_EH", "nights ah stress", "nights uh stress"], ["CAPS_MEDICAL", "panic attacks", "Panic Attacks"], ["CAPS_MEDICAL", "panic attacks", "Panic Attacks"], ["FILLER_PUNCT", "uh అదే", "uh, అదే"], ["FILLER_PUNCT", "uh stress", "uh, stress"]]
- **judge**: []

### row 72 (gu, minor) ed_in=6 ed_out=6 fp=3 fn=0 verdict gold/eng=minor/minor
- **input**: હવે [L five]{L5} નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5} વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5} વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **output**: હવે [L five]{L5}નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5}વાળો area છે. આ calfમાં હોય. hmm. ઠીક છે? So specific એનું connection calfમાં તમે કહો છો ને પગમાં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5}વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **sop_target**: હવે [L five]{L5}નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5}વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5}વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **edits**: [["SUFFIX_JOIN_BRACKET", "[L five]{L5} નો", "[L five]{L5}નો"], ["SUFFIX_JOIN_BRACKET", "[L five]{L5} વાળો", "[L five]{L5}વાળો"], ["SUFFIX_JOIN_ENGLISH", "calf માં", "calfમાં"], ["SUFFIX_JOIN_ENGLISH", "calf માં", "calfમાં"], ["SUFFIX_JOIN_NATIVE", "પગ માં", "પગમાં"], ["SUFFIX_JOIN_BRACKET", "[L five]{L5} વાળો", "[L five]{L5}વાળો"]]
- **judge**: []

### row 129 (gu, correct) ed_in=3 ed_out=6 fp=3 fn=1 verdict gold/eng=correct/minor
- **input**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **output**: હવે શું થાય છે આપણા Indiaમાં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના. હા, તો આ fileની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhardમાં ઓલી dish જ આપીતી. હા. જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **sop_target**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["SUFFIX_JOIN_ENGLISH", "India માં", "Indiaમાં"], ["SUFFIX_JOIN_ENGLISH", "file ની", "fileની"], ["SUFFIX_JOIN_ENGLISH", "Wockhard માં", "Wockhardમાં"]]
- **judge**: []

### row 164 (gu, correct) ed_in=0 ed_out=6 fp=3 fn=0 verdict gold/eng=correct/minor
- **input**: ગઈ બીજ, હા, વસ્તુ છે એ. દીવા સ્વપ્ન એટલે દિવસ માં ના સૂવું. ઈ આ બધું વર્જ્ય છે. આ બધું avoid કરવાનું. એ બધું avoid કરશો ત્યારે જ તમારી body માં cough નહીં વધે અને ત્યારે જ બધું balance માં આવશે. Okay. અને cough વધશે તો પછી આ જે graph ઉપર જઈ રહ્યું છે ને, પછી થી નીચે આવી જશે. hmm hmm.
- **output**: ગઈ બીજ, હા, વસ્તુ છે એ. દીવા સ્વપ્ન એટલે દિવસમાં ના સૂવું. ઈ આ બધું વર્જ્ય છે. આ બધું avoid કરવાનું. એ બધું avoid કરશો ત્યારે જ તમારી bodyમાં cough નહીં વધે અને ત્યારે જ બધું balanceમાં આવશે. Okay. અને cough વધશે તો પછી આ જે graph ઉપર જઈ રહ્યું છે ને, પછી થી નીચે આવી જશે. hmm hmm.
- **sop_target**: ગઈ બીજ, હા, વસ્તુ છે એ. દીવા સ્વપ્ન એટલે દિવસ માં ના સૂવું. ઈ આ બધું વર્જ્ય છે. આ બધું avoid કરવાનું. એ બધું avoid કરશો ત્યારે જ તમારી body માં cough નહીં વધે અને ત્યારે જ બધું balance માં આવશે. Okay. અને cough વધશે તો પછી આ જે graph ઉપર જઈ રહ્યું છે ને, પછી થી નીચે આવી જશે. hmm hmm.
- **edits**: [["SUFFIX_JOIN_NATIVE", "દિવસ માં", "દિવસમાં"], ["SUFFIX_JOIN_ENGLISH", "body માં", "bodyમાં"], ["SUFFIX_JOIN_ENGLISH", "balance માં", "balanceમાં"]]
- **judge**: []

### row 263 (te, minor) ed_in=1 ed_out=5 fp=4 fn=0 verdict gold/eng=minor/minor
- **input**: Okay mam, check చేసుకుంట. umm [H B V]{HBV}కి మీరు vaccine ఏసుకుంటే. దానిలో antibodies మీ body లొ ఉంటుంది కాబట్టి అప్పుడు అది మీకు [పది]{10} పైన చూపిస్తుంది. కానీ మీరు vaccine వేసుకోలేదు, మీకు జబ్బు కూడా రాలేదుకాబట్టి, మీ bodyలొ umm antibodies అనేది ఉండవు కాబట్టి అది తక్కువగానే చూపిస్తుంది.
- **output**: Okay mam, check చేసుకుంట. umm, [H B V]{HBV}కి మీరు Vaccine ఏసుకుంటే. దానిలో antibodies మీ bodyలొ ఉంటుంది కాబట్టి అప్పుడు అది మీకు [పది]{10} పైన చూపిస్తుంది. కానీ మీరు Vaccine వేసుకోలేదు, మీకు జబ్బు కూడా రాలేదుకాబట్టి, మీ bodyలొ umm, antibodies అనేది ఉండవు కాబట్టి అది తక్కువగానే చూపిస్తుంది.
- **sop_target**: Okay mam, check చేసుకుంట. umm, [H B V]{HBV}కి మీరు vaccine ఏసుకుంటే. దానిలో antibodies మీ body లొ ఉంటుంది కాబట్టి అప్పుడు అది మీకు [పది]{10} పైన చూపిస్తుంది. కానీ మీరు vaccine వేసుకోలేదు, మీకు జబ్బు కూడా రాలేదుకాబట్టి, మీ bodyలొ umm antibodies అనేది ఉండవు కాబట్టి అది తక్కువగానే చూపిస్తుంది.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "body లొ", "bodyలొ"], ["FILLER_PUNCT", "umm", "umm,"], ["CAPS_MEDICAL", "vaccine", "Vaccine"], ["CAPS_MEDICAL", "vaccine", "Vaccine"], ["FILLER_PUNCT", "umm", "umm,"]]
- **judge**: []

### row 302 (te, minor) ed_in=8 ed_out=7 fp=2 fn=4 verdict gold/eng=minor/minor
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు Surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, General Anesthesia, hmm.
- **sop_target**: uh రేపు చేసేస్తా. umm. రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: [["CAPS_MEDICAL", "surgery", "Surgery"], ["CAPS_MEDICAL", "general anesthesia", "General Anesthesia"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah రేపు చేసేస్తా", "ఆ రేపు చేసేస్తా", "reject", "The 'ah' here is a filler or hesitation sound before the patient states the action, not a reply to a question."]]

### row 410 (te, minor) ed_in=1 ed_out=6 fp=3 fn=1 verdict gold/eng=minor/minor
- **input**: Egg పెరిగిందా? Release అయిందా అంటే release అయింది. Sperm count చూస్తే [వంద]{100}. లోపలికి పొయినంక ఏమైతుందనేది again మనకి తెలవవు. Microscopically అంటే sperm పోయి egg ని కలుస్తుందా? Fertilization అవుతుందా? పోనీ baby form అయినంక అది మళ్ళా <is> uterus లోకి పోతుందా లేదా? ఎందుకంటే ఇవన్నీ tube లో అవుతాయి tube వరకు పోవాలె tube నుంచి మళ్ళా baby uterus.
- **output**: Egg పెరిగిందా? Release అయిందా అంటే release అయింది. Sperm Count చూస్తే [వంద]{100}. లోపలికి పొయినంక ఏమైతుందనేది again మనకి తెలవవు. Microscopically అంటే sperm పోయి egg ని కలుస్తుందా? Fertilization అవుతుందా? పోనీ baby form అయినంక అది మళ్ళా <is> uterusలోకి పోతుందా లేదా? ఎందుకంటే ఇవన్నీ tubeలో అవుతాయి tube వరకు పోవాలె tube నుంచి మళ్ళా baby uterus.
- **sop_target**: Egg పెరిగిందా? Release అయిందా అంటే release అయింది. Sperm count చూస్తే [వంద]{100}. లోపలికి పొయినంక ఏమైతుందనేది again మనకి తెలవవు. Microscopically, అంటే sperm పోయి egg ని కలుస్తుందా? Fertilization అవుతుందా? పోనీ baby form అయినంక అది మళ్ళా <is> uterus లోకి పోతుందా లేదా? ఎందుకంటే ఇవన్నీ tube లో అవుతాయి tube వరకు పోవాలె tube నుంచి మళ్ళా baby uterus.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "uterus లోకి", "uterusలోకి"], ["SUFFIX_JOIN_ENGLISH", "tube లో", "tubeలో"], ["CAPS_MEDICAL", "Sperm count", "Sperm Count"]]
- **judge**: []

### row 22 (gu, minor) ed_in=6 ed_out=5 fp=3 fn=0 verdict gold/eng=minor/minor
- **input**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે orthopedic surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine surgeon. Spine surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **output**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે Orthopedic Surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine Surgeon. Spine Surgeon એટલે Orthopedic Surgeryમાં જે spineની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા Neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ Anaesthetist છે એટલે Anaesthesiaના doctor છે. umhm.
- **sop_target**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે Orthopedic Surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine Surgeon. Spine Surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા Neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ Anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **edits**: [["SUFFIX_JOIN_ENGLISH", "surgery માં", "surgeryમાં"], ["SUFFIX_JOIN_ENGLISH", "spine ની", "spineની"], ["CAPS_MEDICAL", "orthopedic surgeon", "Orthopedic Surgeon"], ["CAPS_MEDICAL", "Spine surgeon", "Spine Surgeon"], ["CAPS_MEDICAL", "Spine surgeon", "Spine Surgeon"], ["CAPS_MEDICAL", "Orthopedic surgeryમાં", "Orthopedic Surgeryમાં"], ["CAPS_MEDICAL", "neurosurgeon", "Neurosurgeon"], ["CAPS_MEDICAL", "anaesthetist", "Anaesthetist"], ["CAPS_MEDICAL", "anaesthesiaના", "Anaesthesiaના"]]
- **judge**: []

### row 260 (te, minor) ed_in=1 ed_out=4 fp=4 fn=1 verdict gold/eng=minor/minor
- **input**: Ah ఎప్పటికాప్పుడు తుడ్చుకుంటాం కదా కాలు చేతులూ వాతావరణం బాగలేదు కదా, చలి గాలులు పోద్దండీ. Yoga చేస్తున్నావా? భోజనం తరవాత walking చెయ్యాలి మీరూ, ఇంటి దెగ్గరే కానీ, ఒక పది నిమిషాలు చేసుకోవల్లా, సరేనమ్మా?
- **output**: uh, ఎప్పటికాప్పుడు తుడ్చుకుంటాం కదా? కాలు, చేతులూ వాతావరణం బాగలేదు కదా? చలి గాలులు పోద్దండీ. Yoga చేస్తున్నావా? భోజనం తరవాత walking చెయ్యాలి మీరూ, ఇంటి దెగ్గరే కానీ, ఒక పది నిమిషాలు చేసుకోవల్లా, సరేనమ్మా?
- **sop_target**: uh ఎప్పటికాప్పుడు తుడ్చుకుంటాం కదా కాలు చేతులూ వాతావరణం బాగలేదు కదా, చలి గాలులు పోద్దండీ. Yoga చేస్తున్నావా? భోజనం తరవాత walking చెయ్యాలి మీరూ, ఇంటి దెగ్గరే కానీ, ఒక పది నిమిషాలు చేసుకోవల్లా, సరేనమ్మా?
- **edits**: [["FILLER_AH_EH", "Ah", "uh"], ["FILLER_PUNCT", "uh", "uh,"], ["QUESTION_MARK", "కదా కాలు", "కదా? కాలు"], ["COMMA_LIST", "కాలు చేతులూ", "కాలు, చేతులూ"], ["QUESTION_MARK", "కదా,", "కదా?"]]
- **judge**: []

### row 301 (te, minor) ed_in=7 ed_out=6 fp=2 fn=3 verdict gold/eng=minor/minor
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు Surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, General Anesthesia, hmm.
- **sop_target**: ఆ రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: [["CAPS_MEDICAL", "surgery", "Surgery"], ["CAPS_MEDICAL", "general anesthesia", "General Anesthesia"]]
- **judge**: [["AFFIRMATION_NOT_FILLER", "ah రేపు చేసేస్తా", "ఆ రేపు చేసేస్తా", "reject", "The 'ah' here is a filler or hesitation sound before the patient states the action, not a reply to a question."]]


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_RER | -0.400 | -0.350 | -0.369 |
| edit_P | 0.374 | 0.237 | 0.300 |
| edit_R | 0.681 | 0.275 | 0.419 |
| edit_F1 | 0.483 | 0.254 | 0.350 |
| identity_rate | 0.758 | 0.643 | 0.723 |
| identity_rate_lenient | 0.803 | 0.643 | 0.755 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 14.961 | 20.000 | 17.355 |
| plain_WER | 0.021 | 0.025 | 0.023 |
| mWER | 0.197 | 0.176 | 0.183 |
| PER | 0.036 | 0.148 | 0.086 |
| lint_remaining | 1 | 20 | 21 |
| verdict_acc_sop | 0.772 | 0.678 | 0.727 |
| verdict_macroF1_sop | 0.767 | 0.639 | 0.710 |
| verdict_acc_reviewer | 0.661 | 0.670 | 0.665 |
| cost_per_row | 0.020 | 0.021 | 0.021 |
| latency_per_row | 9.848 | 10.783 | 10.292 |
| plain_WER (input) | 0.013 | 0.021 | 0.016 |
| mWER (input) | 0.157 | 0.159 | 0.159 |
| PER (input) | 0.018 | 0.099 | 0.055 |
| lint_remaining (input) | 69 | 86 | 155 |

## Run info
- rows 242, wall 304s, new spend $5.057, opts {}
- prompt versions {"gemini": "v001", "gpt": "v001", "judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"lowercases_sentence_start": 22, "shape:filler_punct_without_filler": 5, "empty_or_noop": 2, "before_not_in_text": 2, "shape:num_words_language_unknown(audio)": 2, "shape:spelling_change_outside_its_bracket_side": 2, "shape:spelling_rule_not_a_respelling": 2, "shape:script_rule_not_same_sound(translation?)": 1, "native_content_changed": 1, "ambiguous_before": 1, "shape:filler_map_violated": 1, "shape:join_rule_not_space_removal": 1}