# Run i02_train
Engine on train (primary target = sop_target_clean)

## Metrics (vs sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_RER | 0.352 | 0.101 | 0.204 |
| edit_P | 0.772 | 0.704 | 0.750 |
| edit_R | 0.524 | 0.140 | 0.286 |
| edit_F1 | 0.624 | 0.233 | 0.414 |
| identity_rate | 0.833 | 0.893 | 0.851 |
| identity_rate_lenient | 0.939 | 0.929 | 0.936 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 12.598 | 53.043 | 31.818 |
| plain_WER | 0.010 | 0.021 | 0.014 |
| mWER | 0.105 | 0.148 | 0.132 |
| PER | 0.022 | 0.100 | 0.057 |
| lint_remaining | 34 | 63 | 97 |
| verdict_acc_sop | 0.709 | 0.522 | 0.620 |
| verdict_macroF1_sop | 0.693 | 0.462 | 0.577 |
| verdict_acc_reviewer | 0.614 | 0.357 | 0.492 |
| cost_per_row | 0.022 | 0.023 | 0.022 |
| latency_per_row | 9.693 | 10.166 | 9.918 |
| plain_WER (input) | 0.014 | 0.022 | 0.017 |
| mWER (input) | 0.199 | 0.170 | 0.180 |
| PER (input) | 0.022 | 0.099 | 0.056 |
| lint_remaining (input) | 69 | 88 | 157 |

## Per-category edit P/R (all)
| category | tp | fp | fn | P | R |
|---|---|---|---|---|---|
| filler error | 6 | 3 | 48 | 0.667 | 0.111 |
| Caps | 5 | 1 | 43 | 0.833 | 0.104 |
| combined word | 11 | 7 | 14 | 0.611 | 0.440 |
| Punctuation | 1 | 0 | 27 | 1.000 | 0.036 |
| Double Representation | 9 | 7 | 3 | 0.562 | 0.750 |
| Extra space | 15 | 3 | 0 | 0.833 | 1.000 |
| Comma missed | 0 | 0 | 12 | - | 0.000 |
| Spacing | 11 | 0 | 1 | 1.000 | 0.917 |
| Question mark | 0 | 0 | 4 | - | 0.000 |
| SOP not followed | 2 | 0 | 2 | 1.000 | 0.500 |
| Spell error | 3 | 0 | 1 | 1.000 | 0.750 |
| code switch | 0 | 0 | 2 | - | 0.000 |

## Review comments (category-level vs SOP-class reviewer entries): P=0.306 R=0.232 F1=0.263
| category | tp | fp | fn |
|---|---|---|---|
| caps | 4 | 1 | 14 |
| double_rep | 5 | 10 | 0 |
| filler | 3 | 4 | 26 |
| punct | 0 | 0 | 24 |
| spacing | 9 | 26 | 6 |
| spell | 1 | 9 | 3 |

## 15 worst rows
### row 391 (te, minor) ed_in=10 ed_out=9 fp=1 fn=7 verdict gold/eng=minor/minor
- **input**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం  కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **output**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ah, బాగుంటది ah, నిద్ర. Danger అంటాం కదా ah, danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety, umm, umm, height safety, umm, ది uh sharp objects. Okay. ah.
- **sop_target**: One to two step instructions. umm, umm అది పెట్టు మధ్యలో. నిద్ర బానే ఉంటదా? ఆ  బాగుంటది. ఆ నిద్ర. Danger అంటాం కదా ఆ , danger awareness నేర్పియ్యాలి. umm, umm road safety, fire safety. umm. umm. height safety, umm, ది uh sharp objects. Okay. ఆ.
- **edits**: [["WS_DOUBLE_SPACE", "  ", " "]]
- **judge**: []

### row 69 (gu, minor) ed_in=9 ed_out=9 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: પછી spicy માં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે, okay, ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ season માં અત્યાર? આ season માં. Okay. અત્યારથી લઈને.
- **output**: પછી spicy માં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે, okay, ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ season માં અત્યાર? આ season માં. Okay. અત્યારથી લઈને.
- **sop_target**: પછી spicyમાં અત્યારે જે પણ તજ, લવંગ એ બધું use કરી શકો અત્યારે. Okay. ખાવામાં. એનું તડકા નાખી શકો. Okay. તે cough ને તો અત્યારે આનું વધારે use કરવાનું અને આનું ઓછું. મતલબ આ seasonમાં અત્યાર? આ seasonમાં. Okay. અત્યારથી લઈને.
- **edits**: []
- **judge**: []

### row 66 (gu, minor) ed_in=8 ed_out=8 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: Okay, અત્યારે હું ટીપા ન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctor ને બતાવી દઈએ. Okay? હું અત્યારે ટીપા ન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામે જ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **output**: Okay, અત્યારે હું ટીપા ન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctor ને બતાવી દઈએ. Okay? હું અત્યારે ટીપા ન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામે જ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **sop_target**: Okay, અત્યારે હું ટીપાન બધું આપી દઉં છું. કાલે આપણે એક પડદાના doctorને બતાવી દઈએ. Okay? હું અત્યારે ટીપાન બધું ચાલુ કરી દઉં છું એમનું. ઈ જે doctorને બત તાવવાનું હતું ન્યાં? ના, એ હું તમને address આપું છું, ત્યાં એક વખત બતાઈજો. તમારે રહેવાનું ક્યાં છે? સામે <is>. તમારી સામે. સામેજ રહો છો. Okay, તો Naroda કાલે બપોરે બતાવવા જતા આવજો. હું address આપી દઉં.
- **edits**: []
- **judge**: []

### row 302 (te, minor) ed_in=8 ed_out=8 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **sop_target**: uh రేపు చేసేస్తా. umm. రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: []
- **judge**: []

### row 358 (te, minor) ed_in=4 ed_out=6 fp=2 fn=3 verdict gold/eng=minor/minor
- **input**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **output**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder, huh, you could do it by physiotherapy. Okay. Okay? huh. But uh, uh, if the, oh freeze is so bad, hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **sop_target**: Frozen Shoulder. But why can't physio can help, no? I had twice doctor, physio helped me. If it is a very little amount of Frozen Shoulder. huh. You could do it by physiotherapy. Okay. Okay? huh. But eh, eh, if the, oh freeze is so bad. hmm, physiotherapy it will only, add more pain to it. So watch. So why this in calf rotation and you don't need to see this, you know what it is. Yeah, yeah, I'll do it. I mean I'll have a look at it. Okay. There would be other things associated.
- **edits**: [["FILLER_AH_EH", "eh", "uh"], ["FILLER_AH_EH", "eh", "uh"]]
- **judge**: []

### row 301 (te, minor) ed_in=7 ed_out=7 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **output**: ah రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము, okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay, general anesthesia, hmm.
- **sop_target**: ఆ రేపు చేసేస్తా. umm, రేపు surgery morningఉ చేస్తాము. Okay. ఒక గంటలో అయిపోతది. umm, full Anesthesia ఇచ్చి చేస్తాం. Okay. General Anesthesia. hmm.
- **edits**: []
- **judge**: []

### row 342 (te, minor) ed_in=4 ed_out=6 fp=1 fn=3 verdict gold/eng=minor/major
- **input**: వి మరి నెల రోజుల్ రాసిండ్రు వద్దు మనకు నేను వేరే గోలీ రాసిస్తాను, ఇది ఏందో చెప్పండి మనకి <is>, ఇది Vitamin D కొనుక్కున్నారు గాబట్టి ఏసుకోవచ్చు, huh, దీంతోటి ఏం problem ఏమి ఉండది ఇదేంటి ఇది, Nyle [sixty K]{60k} ఎన్ని ఇచ్చిండ్రు అమ్మ ఇవి? అవి నాలుగు ఇచ్చిండ్రు, ah ఏసుకోండి ఏం కాదు వారానికొ.
- **output**: వి మరి నెల రోజుల్ రాసిండ్రు వద్దు మనకు నేను వేరే గోలీ రాసిస్తాను, ఇది ఏందో చెప్పండి మనకి <is>, ఇది Vitamin D కొనుక్కున్నారు గాబట్టి ఏసుకోవచ్చు, huh, దీంతోటి ఏం problem ఏమి ఉండది ఇదేంటి ఇది, [Nyle sixty K]{Nyle 60k} ఎన్ని ఇచ్చిండ్రు అమ్మ ఇవి? అవి నాలుగు ఇచ్చిండ్రు, ah ఏసుకోండి ఏం కాదు వారానికొ.
- **sop_target**: వి మరి నెల రోజుల్ రాసిండ్రు వద్దు మనకు నేను వేరే గోలీ రాసిస్తాను, ఇది, ఏందో చెప్పండి మనకి <is>, ఇది Vitamin D కొనుక్కున్నారు గాబట్టి ఏసుకోవచ్చు. huh, దీంతోటి ఏం problem ఏమి ఉండది ఇదేంటి ఇది, Nyle [sixty K]{60k} ఎన్ని ఇచ్చిండ్రు అమ్మ ఇవి? అవి నాలుగు ఇచ్చిండ్రు. ఆ ఏసుకోండి ఏం కాదు వారానికొ.
- **edits**: [["DOUBLE_REP_DRUG_LETTERS", "Nyle [sixty K]{60k}", "[Nyle sixty K]{Nyle 60k}"]]
- **judge**: []

### row 22 (gu, minor) ed_in=6 ed_out=6 fp=0 fn=5 verdict gold/eng=minor/correct
- **input**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે orthopedic surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine surgeon. Spine surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **output**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે orthopedic surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine surgeon. Spine surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **sop_target**: બરાબર? એ શબ્દ બધા અલગ અલગ છે. હા. Suppose તમે Orthopedic Surgeon પાસે જાઓ તો અલગ શબ્દ વાપરે. Spine Surgeon. Spine Surgeon એટલે Orthopedic surgery માં જે spine ની training લીધી હોય, એ અલગ શબ્દ વાપરે. એમા Neurosurgeon અલગ શબ્દ વાપરે. hmm. આ Hitesh છે, એ Anaesthetist છે એટલે anaesthesiaના doctor છે. umhm.
- **edits**: []
- **judge**: []

### row 379 (te, minor) ed_in=6 ed_out=6 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: సరే. Stool once per day normal <is>. Weight బరువేం తగ్గలేదు కదా? బరువు [one]{1} [kilo]{kg} తగ్గాను. అంతేనా? ah, అంతే. Non-diabetic? Diabetic controlలో ఉంది. [B P]{BP}కి ఏం వేసుకుంటలేదా? ah, [B P]{BP} ఎసుకుంటున్నారా? ఎసుకుంటున్నాను.
- **output**: సరే. Stool once per day normal <is>. Weight బరువేం తగ్గలేదు కదా? బరువు [one]{1} [kilo]{kg} తగ్గాను. అంతేనా? ah, అంతే. Non-diabetic? Diabetic controlలో ఉంది. [B P]{BP}కి ఏం వేసుకుంటలేదా? ah, [B P]{BP} ఎసుకుంటున్నారా? ఎసుకుంటున్నాను.
- **sop_target**: సరే. Stool once per day normal <is>. Weight బరువేం తగ్గలేదు కదా? బరువు [one]{1} [kilo]{kg} తగ్గాను. అంతేనా? ఆ అంతే. Non-Diabetic? Diabetic controlలో ఉంది. [B P]{BP}కి ఏం వేసుకుంటలేదా? ఆ [B P]{BP}. ఎసుకుంటున్నారా? ఎసుకుంటున్నాను.
- **edits**: []
- **judge**: []

### row 139 (gu, major) ed_in=2 ed_out=4 fp=1 fn=2 verdict gold/eng=minor/minor
- **input**: એમ થાય દાદર ચડવામાં તકલીફ પડે. આ બે ત્રણ દિવસ થી એવું થાય છે. હા. Mehul ભાઈ, મારું કેહવું એવું થાય છે. હરખું cardiac ને બતાઈ દયો.
- **output**: એમ થાય દાદર ચડવામાં તકલીફ પડે. આ બે ત્રણ દિવસથી એવું થાય છે. હા. Mehul ભાઈ, મારું કેહવું એવું થાય છે. હરખું cardiac ને બતાઈ દયો.
- **sop_target**: એમ થાય દાદર ચડવામાં તકલીફ પડે. આ બે ત્રણ દિવસ થી એવું થાય છે? હા. Mehul ભાઈ, મારું કેહવું એવું થાય છે. હરખું Cardiac ને બતાઈ દયો.
- **edits**: [["SUFFIX_JOIN_NATIVE", "દિવસ થી", "દિવસથી"]]
- **judge**: []

### row 210 (gu, major) ed_in=5 ed_out=5 fp=0 fn=1 verdict gold/eng=minor/correct
- **input**: એવું છેને. huh huh huh. તો હવે કઈ દવા લઉં? બરાબરને બધું એવું જ હોય. તમને પૂછી ને કેવું છે. આ Augmentin.
- **output**: એવું છેને. huh huh huh. તો હવે કઈ દવા લઉં? બરાબરને બધું એવું જ હોય. તમને પૂછી ને કેવું છે. આ Augmentin.
- **sop_target**: એવું છેને. હા, હા, હા. તો હવે કઈ દવા લઉં? બરાબરને બધું એવું જ હોય. તમને પૂછી ને કેવું છે. આ Augmentin.
- **edits**: []
- **judge**: []

### row 237 (te, minor) ed_in=5 ed_out=5 fp=0 fn=3 verdict gold/eng=minor/correct
- **input**: <is>. ah huh అస్సలు జరగకూడదు అన్నది unrealistic. <is> umm, umm. So, తక్కువ frequencyలో జరగ ah జరగాలి. అది two అవ్వచ్చు five అవ్వచ్చు but ah గొడవ అయ్యిన తర్వాత feelingఉ.
- **output**: <is>. ah huh అస్సలు జరగకూడదు అన్నది unrealistic. <is> umm, umm. So, తక్కువ frequencyలో జరగ ah జరగాలి. అది two అవ్వచ్చు five అవ్వచ్చు but ah గొడవ అయ్యిన తర్వాత feelingఉ.
- **sop_target**: <is>. uh huh అస్సలు జరగకూడదు అన్నది unrealistic. <is> umm, umm. So, తక్కువ frequencyలో జరగ uh జరగాలి. అది two అవ్వచ్చు five అవ్వచ్చు. But ఆ గొడవ అయ్యిన తర్వాత feelingఉ.
- **edits**: []
- **judge**: []

### row 335 (te, minor) ed_in=5 ed_out=5 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది, hmm ఇలా కూర్చొని పని చేయాలంటే, hmm, okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **output**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది, hmm ఇలా కూర్చొని పని చేయాలంటే, hmm, okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **sop_target**: <is>. కూర్చోడానికి ఇబ్బందిగానే ఉంటుంది. hmm. ఇలా కూర్చొని పని చేయాలంటే. hmm. Okay. అదే అదే <is> మొన్న neurologist రాశారు sir. uhuh. <is> తగ్గింది sir ఇపుడు. uh.
- **edits**: []
- **judge**: []

### row 352 (te, minor) ed_in=5 ed_out=5 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: ah, కానీ emotional regulations లేదు. So అది లేదు. Safety awareness? అంటే భయం ఉంటది, umm వాడికి వాడే ఉంటాడు, ఏమన్నా తగిలిద్దేమో అని, ah తెలుసు umm little care. ఎప్పడైనా తగిల్నా, ఇప్పుడు బండి మీద వెనకమాల కూర్చోబెట్టుకున్నా పడిపోతామేమో, umm అని జాగ్రత్తగా పట్టు.
- **output**: ah, కానీ emotional regulations లేదు. So అది లేదు. Safety awareness? అంటే భయం ఉంటది, umm వాడికి వాడే ఉంటాడు, ఏమన్నా తగిలిద్దేమో అని, ah తెలుసు umm little care. ఎప్పడైనా తగిల్నా, ఇప్పుడు బండి మీద వెనకమాల కూర్చోబెట్టుకున్నా పడిపోతామేమో, umm అని జాగ్రత్తగా పట్టు.
- **sop_target**: ఆ, కానీ emotional regulations లేదు. So అది లేదు. Safety awareness? అంటే భయం ఉంటది, umm వాడికి వాడే ఉంటాడు, ఏమన్నా తగిలిద్దేమో అని. ఆ తెలుసు umm little care. ఎప్పడైనా తగిల్నా, ఇప్పుడు బండి మీద వెనకమాల కూర్చోబెట్టుకున్నా పడిపోతామేమో. umm. అని జాగ్రత్తగా పట్టు.
- **edits**: []
- **judge**: []

### row 254 (te, minor) ed_in=4 ed_out=4 fp=0 fn=4 verdict gold/eng=minor/correct
- **input**: <is> ah, ah, ah, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, ah.
- **output**: <is> ah, ah, ah, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, ah.
- **sop_target**: <is> uh, uh, uh, oh, అంటే full కంప్, ఎల్లిపోయిందా? తెలీదండి, uh.
- **edits**: []
- **judge**: []


## Literal target (sop_target)
| metric | gu | te | all |
|---|---|---|---|
| rows | 127 | 115 | 242 |
| SOP_RER | 0.118 | 0.023 | 0.059 |
| edit_P | 0.544 | 0.519 | 0.536 |
| edit_R | 0.431 | 0.107 | 0.222 |
| edit_F1 | 0.481 | 0.177 | 0.314 |
| identity_rate | 0.833 | 0.893 | 0.851 |
| identity_rate_lenient | 0.939 | 0.929 | 0.936 |
| content_changes | 0 | 0 | 0 |
| guard_reverts_per100 | 12.598 | 53.043 | 31.818 |
| plain_WER | 0.011 | 0.022 | 0.016 |
| mWER | 0.144 | 0.156 | 0.152 |
| PER | 0.025 | 0.100 | 0.058 |
| lint_remaining | 34 | 63 | 97 |
| verdict_acc_sop | 0.709 | 0.522 | 0.620 |
| verdict_macroF1_sop | 0.693 | 0.462 | 0.577 |
| verdict_acc_reviewer | 0.614 | 0.357 | 0.492 |
| cost_per_row | 0.022 | 0.023 | 0.022 |
| latency_per_row | 9.693 | 10.166 | 9.918 |
| plain_WER (input) | 0.013 | 0.021 | 0.016 |
| mWER (input) | 0.157 | 0.159 | 0.159 |
| PER (input) | 0.018 | 0.099 | 0.055 |
| lint_remaining (input) | 69 | 88 | 157 |

## Run info
- rows 242, wall 125s, new spend $3.022, opts {}
- prompt versions {"gemini": "v001", "gpt": "v002", "judge": "v001", "labeler": "v001"}
- guard rejections by reason: {"lowercases_sentence_start": 30, "shape:filler_punct_without_filler": 30, "before_not_in_text": 5, "empty_or_noop": 3, "shape:num_words_language_unknown(audio)": 2, "shape:spelling_rule_not_a_respelling": 2, "shape:format_rule_changed_spoken_words": 1, "shape:script_rule_not_same_sound(translation?)": 1, "native_content_changed": 1, "shape:filler_map_violated": 1, "shape:join_rule_not_space_removal": 1}