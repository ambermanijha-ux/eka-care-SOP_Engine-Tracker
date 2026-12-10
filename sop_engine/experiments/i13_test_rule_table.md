# i13_test: per-SOP-rule table (TEST split, post-freeze run, target = reviewer)

| lang | SOP area | rule | bucket | errors | fixed | suggested/flagged | missed | coverage | extra changes (FP) | FP that QC rules require |
|---|---|---|---|---|---|---|---|---|---|---|
| gu | Caps | CAPS_MEDICAL | code | 4 | 4 | 0 | 0 | 100% | 1 | 1 |
| gu | Caps | LOWER_NON_MEDICAL | llm | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | Caps | SENT_START_CAP | code | 0 | 0 | 0 | 0 | - | 1 | 1 |
| gu | Double Representation | DOUBLE_REP_TEST_FULL | llm | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | Extra space | WS_DOUBLE_SPACE | code | 5 | 5 | 0 | 0 | 100% | 1 | 0 |
| gu | Extra space | WS_SPACE_BEFORE_PUNCT | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | Punctuation | FILLER_PUNCT | audio_flag | 2 | 0 | 2 | 0 | 100% | 0 | 0 |
| gu | Spacing | WS_LINEBREAK | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | combined word | SUFFIX_JOIN_NATIVE | not_error | 4 | 0 | 0 | 0 | - | 0 | 0 |
| gu | combined word | SUFFIX_JOIN_ENGLISH | code | 3 | 3 | 0 | 0 | 100% | 8 | 8 |
| gu | combined word | SUFFIX_JOIN_NATIVE | code | 2 | 2 | 0 | 0 | 100% | 6 | 6 |
| gu | combined word | SUFFIX_JOIN_BRACKET | code | 0 | 0 | 0 | 0 | - | 4 | 4 |
| gu | filler error | FILLER_AH_EH | not_error | 3 | 0 | 0 | 0 | - | 0 | 0 |
| gu | filler error | AFFIRMATION_NOT_FILLER | llm | 2 | 2 | 0 | 0 | 100% | 1 | 0 |
| te | Caps | CAPS_MEDICAL | code | 5 | 0 | 4 | 1 | 80% | 1 | 1 |
| te | Caps | LOWER_NON_MEDICAL | llm | 2 | 0 | 0 | 2 | 0% | 0 | 0 |
| te | Caps | SENT_START_CAP | code | 0 | 0 | 0 | 0 | - | 1 | 1 |
| te | Comma missed | COMMA_LIST | llm | 3 | 0 | 0 | 3 | 0% | 0 | 0 |
| te | Double Representation | DOUBLE_REP_TEST_FULL | llm | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| te | Extra space | WS_DOUBLE_SPACE | code | 3 | 2 | 1 | 0 | 100% | 1 | 0 |
| te | Extra space | WS_TRIM | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| te | Punctuation | FILLER_PUNCT | audio_flag | 11 | 0 | 9 | 2 | 82% | 0 | 0 |
| te | Punctuation | SENTENCE_BOUNDARY | llm | 1 | 0 | 1 | 0 | 100% | 0 | 0 |
| te | Spacing | WS_SPACE_AFTER_PUNCT | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| te | filler error | AFFIRMATION_NOT_FILLER | llm | 7 | 1 | 6 | 0 | 100% | 1 | 0 |
| te | filler error | FILLER_AH_EH | code | 6 | 3 | 3 | 0 | 100% | 6 | 0 |
| te | filler error | FILLER_ALLOWED_SET | llm | 1 | 0 | 1 | 0 | 100% | 0 | 0 |
| te | filler error | FILLER_LOWERCASE | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| **gu total (code+llm)** | | | | 20 | 20 | 0 | 0 | 100% | 22 | 20 |
| **all total (code+llm)** | | | | 52 | 30 | 16 | 6 | 88% | 32 | 22 |
| **te total (code+llm)** | | | | 32 | 10 | 16 | 6 | 81% | 10 | 2 |
