# Run baseline_code_only_train
Baseline: code_only on train (target=sop_target)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_RER | -0.055 | -0.006 | -0.024 |
| edit_P | 0.407 | 0.438 | 0.419 |
| edit_R | 0.153 | 0.053 | 0.089 |
| edit_F1 | 0.222 | 0.095 | 0.146 |
| identity_rate | 0.894 | 0.964 | 0.915 |
| identity_rate_lenient | 1.000 | 1.000 | 1.000 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 0.000 | 0.000 | 0.000 |
| plain_WER | 0.014 | 0.022 | 0.017 |
| mWER | 0.173 | 0.158 | 0.163 |
| PER | 0.024 | 0.099 | 0.057 |
| lint_remaining | 40 | 64 | 104 |
| verdict_acc_sop | 0.638 | 0.522 | 0.583 |
| verdict_macroF1_sop | 0.355 | 0.324 | 0.343 |
| verdict_acc_reviewer | 0.583 | 0.357 | 0.475 |
| cost_per_row | 0.000 | 0.000 | 0.000 |
| latency_per_row | 0.000 | 0.000 | 0.000 |
| plain_WER (input) | 0.013 | 0.021 | 0.016 |
| mWER (input) | 0.157 | 0.159 | 0.159 |
| PER (input) | 0.018 | 0.099 | 0.055 |
| lint_remaining (input) | 69 | 86 | 155 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 6 | 3 | 47 | 0.667 | 0.113 |
| Caps | 1 | 0 | 47 | 1.000 | 0.021 |
| Punctuation | 1 | 0 | 27 | 1.000 | 0.036 |
| combined word | 0 | 0 | 25 | - | 0.000 |
| Extra space | 6 | 12 | 1 | 0.333 | 0.857 |
| Double Representation | 0 | 2 | 11 | 0.000 | 0.000 |
| Spacing | 4 | 8 | 1 | 0.333 | 0.800 |
| Comma missed | 0 | 0 | 12 | - | 0.000 |
| Question mark | 0 | 0 | 4 | - | 0.000 |
| SOP not followed | 0 | 0 | 4 | - | 0.000 |
| Spell error | 0 | 0 | 4 | - | 0.000 |
| code switch | 0 | 0 | 2 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.265 R=0.095 F1=0.140
| category | tp | fp | fn |
|---|---|---|---|
| caps | 1 | 0 | 17 |
| double_rep | 0 | 1 | 5 |
| filler | 3 | 4 | 26 |
| punct | 0 | 0 | 24 |
| spacing | 5 | 20 | 10 |
| spell | 0 | 0 | 4 |

## 15 worst rows
### row 391 (te, minor) ed_in=12 ed_out=11 fp=1 fn=6 verdict gold/eng=minor/minor
- **input**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం  కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **output**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **sop_target**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ  బాగుంటది. ఆ నిద్ర. Danger అంటాం కదా ఆ , danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety. umm. umm. height safety, umm, ది uh sharp objects. Okay. ఆ.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "]]
- **judge**: ""

### row 69 (gu, minor) ed_in=9 ed_out=9 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: પછી spicy માં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે, okay, ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ season માં અત્યાર? આ season માં. Okay. અત્યારથી લઈને.
- **output**: પછી spicy માં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે, okay, ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ season માં અત્યાર? આ season માં. Okay. અત્યારથી લઈને.
- **sop_target**: પછી spicyમાં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે. Okay. ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ seasonમાં અત્યાર? આ seasonમાં. Okay. અત્યારથી લઈને.
- **edits**: []
- **judge**: ""

### row 24 (gu, minor) ed_in=4 ed_out=6 fp=2 fn=2 verdict gold/eng=major/minor
- **input**: Okay. જય સ્વામિનારાયણ. હા જય સ્વામિનારાયણ. આ ક્યારનું થયું છે આ? આ ઝાઝો time થયો છે. Okay uh Diabetes એવું કઈ છે? Diabetes છે. એક તો જો આને છેને સાદી ભાષામાં આંજણી કહેવાય, english માં  Stye  કહેવાય. એક Diabetes હોય તો થાય, [Vitamin B twelve]{Vitamin B12},[Vitamin D]{Vitamin D} ઓછું હોય તો થાય, માથાનો dandruff આંખમાં જતો હોય તો થાય. Okay.
- **output**: Okay. જય સ્વામિનારાયણ. હા જય સ્વામિનારાયણ. આ ક્યારનું થયું છે આ? આ ઝાઝો time થયો છે. Okay uh Diabetes એવું કઈ છે? Diabetes છે. એક તો જો આને છેને સાદી ભાષામાં આંજણી કહેવાય, english માં Stye કહેવાય. એક Diabetes હોય તો થાય, [Vitamin B twelve]{Vitamin B12}, [Vitamin D]{Vitamin D} ઓછું હોય તો થાય, માથાનો dandruff આંખમાં જતો હોય તો થાય. Okay.
- **sop_target**: Okay. જય સ્વામિનારાયણ. હા જય સ્વામિનારાયણ. આ ક્યારનું થયું છે આ? આ ઝાઝો time થયો છે. Okay uh Diabetes એવું કઈ છે? Diabetes છે. એક તો જો આને છેને સાદી ભાષામાં આંજણી કહેવાય, englishમાં  Stye  કહેવાય. એક Diabetes હોય તો થાય, [Vitamin B twelve]{Vitamin B12},Vitamin D ઓછું હોય તો થાય, માથાનો dandruff આંખમાં જતો હોય તો થાય. Okay.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_DOUBLE_SPACE", "  ", " "], ["WS_SPACE_AFTER_PUNCT", ",", ", "]]
- **judge**: ""

### row 66 (gu, minor) ed_in=8 ed_out=8 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: Okay, અત્યારે હું ટીપા ન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctor ને બતાવી દઈએ. Okay? હું અત્યારે ટીપા ન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામે જ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **output**: Okay, અત્યારે હું ટીપા ન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctor ને બતાવી દઈએ. Okay? હું અત્યારે ટીપા ન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામે જ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **sop_target**: Okay, અત્યારે હું ટીપાન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctorને બતાવી દઈએ. Okay? હું અત્યારે ટીપાન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામેજ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **edits**: []
- **judge**: ""

### row 302 (te, minor) ed_in=8 ed_out=8 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **sop_target**: uh రేపు చేసేస్తా. umm. రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: []
- **judge**: ""

### row 358 (te, minor) ed_in=4 ed_out=6 fp=2 fn=3 verdict gold/eng=minor/minor
- **input**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **output**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But uh, uh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **sop_target**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder. huh. You could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad. hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **edits**: [["FILLER_AH_EH", "eh", "uh"], ["FILLER_AH_EH", "eh", "uh"]]
- **judge**: ""

### row 301 (te, minor) ed_in=7 ed_out=7 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **sop_target**: ఆ రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: []
- **judge**: ""

### row 3 (gu, minor) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: ચાર દિવસ થી તાવ આવે છે, બે દિવસ થી માથું દુખે છે. Dolo [છસો પચાસ]{650} લેવાની છે દિવસ માં બે વાર.
- **output**: ચાર દિવસ થી તાવ આવે છે, બે દિવસ થી માથું દુખે છે. Dolo [છસો પચાસ]{650} લેવાની છે દિવસ માં બે વાર.
- **sop_target**: ચાર દિવસથી તાવ આવે છે, બે દિવસથી માથું દુખે છે. Dolo [છસો પચાસ]{650} લેવાની છે દિવસમાં બે વાર.
- **edits**: []
- **judge**: ""

### row 22 (gu, minor) ed_in=6 ed_out=6 fp=0 fn=5 verdict gold/eng=minor/correct
- **input**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે orthopedic surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine surgeon. Spine surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **output**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે orthopedic surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine surgeon. Spine surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **sop_target**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે Orthopedic Surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine Surgeon. Spine Surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા Neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ Anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **edits**: []
- **judge**: ""

### row 72 (gu, minor) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: હવે [L five]{L5} નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5} વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5} વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **output**: હવે [L five]{L5} નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5} વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5} વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **sop_target**: હવે [L five]{L5}નો જે supply હોય ને, આ રીત ના અહીંયા પાછો જતો હોય. Okay. જે [L five]{L5} છે ને color બતાવે. hmm. કે આ color છે એ [L five]{L5}વાળો area છે. આ calf માં હોય. hmm. ઠીક છે? So specific એનું connection calf માં તમે કહો છો ને પગ માં દુખાવો થોડો થાય છે. Okay. પગ પકડાય જાય છે. [L five]{L5}વાળો area હોય. જી, જી, જી. જે પકડાય જાય. [L five]{L5}.
- **edits**: []
- **judge**: ""

### row 129 (gu, correct) ed_in=0 ed_out=3 fp=3 fn=0 verdict gold/eng=correct/minor
- **input**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **output**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના. હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard માં ઓલી dish જ આપીતી. હા. જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **sop_target**: હવે શું થાય છે આપણા India માં patient બહુ વાર doctor પાસે file લઈને આવે તમે ફરવા ગયા ને તમને એ તકલીફ થઈ. આપણે ફરવા થોડી file કોઈ લઈને જાય. ના ના.હા, તો આ file ની ઝંઝટ ને બધું. એ આપણે કરાઈ છે ને mummyનું આપણે કરાઈ હતું ખબર છે body checkup Wockhard  માં ઓલી dish જ આપીતી. હા.જ્યાં જાઓ ત્યાં ખોલો એટલે બધું આવી જાય, card બી આપ્યું તું. હા ને એ હવે એ પણ ને, હવે તો બધા computerise કરવા મંડયા. હવે એવું લીધું જ છે.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "], ["WS_SPACE_AFTER_PUNCT", ".", ". "], ["WS_SPACE_AFTER_PUNCT", ".", ". "]]
- **judge**: ""

### row 160 (gu, major) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: અવાશે અહીંયા exercise માટે? પર આવું જ પડશે, huh. <is>. હા basically શું છે કે તમારા case માં minimum thirty, હું આમ તો શું હોય, કોઈને પાંચ દિવસ ની જરૂર હોય, કોઈ દસ દિવસ ની. હવે તમારો thirty years થી છે, તો treatment અમારી જેવા minimum thirty sessions તો compulsory થશે. ત્રીસ દિવસ ની. ત્રીસ દિવસ તો compulsory થશે. એક બે દિવસ તમને હું.
- **output**: અવાશે અહીંયા exercise માટે? પર આવું જ પડશે, huh. <is>. હા basically શું છે કે તમારા case માં minimum thirty, હું આમ તો શું હોય, કોઈને પાંચ દિવસ ની જરૂર હોય, કોઈ દસ દિવસ ની. હવે તમારો thirty years થી છે, તો treatment અમારી જેવા minimum thirty sessions તો compulsory થશે. ત્રીસ દિવસ ની. ત્રીસ દિવસ તો compulsory થશે. એક બે દિવસ તમને હું.
- **sop_target**: અવાશે અહીંયા exercise માટે? પર આવું જ પડશે, huh. <is>. હા basically શું છે કે તમારા case માં minimum thirty, હું આમ તો શું હોય, કોઈને પાંચ દિવસની જરૂર હોય, કોઈ દસ દિવસની. હવે તમારો thirty years થી છે, તો treatment અમારી જેવા minimum thirty sessions તો compulsory થશે. ત્રીસ દિવસની. ત્રીસ દિવસ તો compulsory થશે. એક બે દિવસ તમને હું.
- **edits**: []
- **judge**: ""

### row 379 (te, minor) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: సరే. Stool once per day normal <is>. Weight బరువేం తగ్గలేదు కదా? బరువు [one]{1} [kilo]{kg} తగ్గాను. అంతేనా? ah, అంతే. Non-diabetic? Diabetic controlలో ఉంది. [B P]{BP}కి ఏం వేసుకుంటలేదా? ah, [B P]{BP} ఎసుకుంటున్నారా? ఎసుకుంటున్నాను.
- **output**: సరే. Stool once per day normal <is>. Weight బరువేం తగ్గలేదు కదా? బరువు [one]{1} [kilo]{kg} తగ్గాను. అంతేనా? ah, అంతే. Non-diabetic? Diabetic controlలో ఉంది. [B P]{BP}కి ఏం వేసుకుంటలేదా? ah, [B P]{BP} ఎసుకుంటున్నారా? ఎసుకుంటున్నాను.
- **sop_target**: సరే. Stool once per day normal <is>. Weight బరువేం తగ్గలేదు కదా? బరువు [one]{1} [kilo]{kg} తగ్గాను. అంతేనా? ఆ అంతే. Non-Diabetic? Diabetic controlలో ఉంది. [B P]{BP}కి ఏం వేసుకుంటలేదా? ఆ [B P]{BP}. ఎసుకుంటున్నారా? ఎసుకుంటున్నాను.
- **edits**: []
- **judge**: ""

### row 7 (gu, correct) ed_in=0 ed_out=3 fp=2 fn=0 verdict gold/eng=correct/major
- **input**: તો આજની તારીખમાં કોઈ એની દવા નથી તો, oh, એમને થોડી weakness જેવું લાગે છે. Body pain થાય છે થોડું. Tablet [Zofer M D]{Zofer MD], hmm, [four]{4}[m g]{mg}, one, one tablet, three times, three day. Enerzal powder.
- **output**: તો આજની તારીખમાં કોઈ એની દવા નથી તો, oh, એમને થોડી weakness જેવું લાગે છે. Body pain થાય છે થોડું. Tablet [Zofer M D]{Zofer MD}, hmm, [four]{4} [m g]{mg}, one, one tablet, three times, three day. Enerzal powder.
- **sop_target**: તો આજની તારીખમાં કોઈ એની દવા નથી તો, oh, એમને થોડી weakness જેવું લાગે છે. Body pain થાય છે થોડું. Tablet [Zofer M D]{Zofer MD], hmm, [four]{4}[m g]{mg}, one, one tablet, three times, three day. Enerzal powder.
- **edits**: [["BRACKET_BROKEN", "]{Zofer MD]", "]{Zofer MD}"], ["BRACKET_PAIR_SPACING", "}", "} "]]
- **judge**: ""

### row 210 (gu, major) ed_in=5 ed_out=5 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: એવું છેને. huh huh huh. તો હવે કઈ દવા લઉં? બરાબરને બધું એવું જ હોય. તમને પૂછી ને કેવું છે. આ Augmentin.
- **output**: એવું છેને. huh huh huh. તો હવે કઈ દવા લઉં? બરાબરને બધું એવું જ હોય. તમને પૂછી ને કેવું છે. આ Augmentin.
- **sop_target**: એવું છેને. હા, હા, હા. તો હવે કઈ દવા લઉં? બરાબરને બધું એવું જ હોય. તમને પૂછી ને કેવું છે. આ Augmentin.
- **edits**: []
- **judge**: ""
