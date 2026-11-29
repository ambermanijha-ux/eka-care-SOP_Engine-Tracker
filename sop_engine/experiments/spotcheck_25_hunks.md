| # | row | lang | annotator → reviewer GT | label | rule_id | how | sop_text |
|---|---|---|---|---|---|---|---|
| 1 | 210 | gu | `huh huh huh` → `હા, હા, હા` | SOP | AFFIRMATION_NOT_FILLER | heur |  |
| 2 | 74 | gu | `harness protocol` → `Harness Protocol` | SOP | CAPS_MEDICAL | heur |  |
| 3 | 236 | te | `ah` → `uh` | SOP | FILLER_AH_EH | heur |  |
| 4 | 342 | te | `∅` → `,` | SOP | COMMA_LIST | heur |  |
| 5 | 25 | gu | `બેહીજા. કેવું ખરાબ છે મને કે` → `કઈં ઊભા રેવાની જરૂર નથી` | AUDIO | AUDIO_MISHEARD | llm |  |
| 6 | 37 | gu | `Varicose` → `Varicose` | SOP | WS_DOUBLE_SPACE | heur |  |
| 7 | 398 | te | `hmm.` → `∅` | AUDIO | AUDIO_FILLER_PRESENCE | heur |  |
| 8 | 301 | te | `, general anesthesia,` → `. General Anesthesia.` | SOP | CAPS_MEDICAL | heur |  |
| 9 | 51 | gu | `depression` → `, Depression` | SOP | CAPS_MEDICAL | heur |  |
| 10 | 226 | te | `Umm` → `umm` | SOP | FILLER_LOWERCASE | heur |  |
| 11 | 319 | te | `body` → `Body` | SOP | CAPS_MEDICAL | heur |  |
| 12 | 30 | gu | `,` → `.` | AUDIO | AUDIO_PROSODY | llm |  |
| 13 | 284 | te | `size` → `sizeఉ` | AUDIO | AUDIO_MISSED | llm |  |
| 14 | 118 | gu | `[પાન સો]{500}` → `[પાનસો]{500}` | SOP | SPOKEN_SIDE_VERBATIM | heur |  |
| 15 | 22 | gu | `anaesthetist` → `Anaesthetist` | SOP | CAPS_MEDICAL | heur |  |
| 16 | 48 | gu | `દિવસ થી` → `દિવસથી` | SOP | SUFFIX_JOIN_NATIVE | heur |  |
| 17 | 251 | te | `[first fourth]{01 April}` → `పొద్దుపోదు` | AUDIO | AUDIO_MISHEARD | llm |  |
| 18 | 249 | te | `బానున్నాయా` → `బానేఉన్నాయా` | AUDIO | AUDIO_MISHEARD | heur |  |
| 19 | 36 | gu | `,` → `.` | AUDIO | AUDIO_PROSODY | llm |  |
| 20 | 148 | gu | `antibiotic` → `Antibiotic` | SOP | CAPS_MEDICAL | heur |  |
| 21 | 48 | gu | `દિવસ થી` → `દિવસથી` | SOP | SUFFIX_JOIN_NATIVE | heur |  |
| 22 | 305 | te | `ah ah` → `ఆ ఆ` | SOP | AFFIRMATION_NOT_FILLER | heur |  |
| 23 | 250 | te | `Omega [three]{3}` → `[Omega three]{Omega 3}` | SOP | DOUBLE_REP_TEST_FULL | heur |  |
| 24 | 30 | gu | `,` → `.` | AUDIO | AUDIO_PROSODY | llm |  |
| 25 | 400 | te | `ah మీది` → `<is>` | AUDIO | AUDIO_IS_PLACEMENT | heur |  |