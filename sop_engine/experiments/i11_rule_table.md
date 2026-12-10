# i11: per-SOP-rule table (train + dev, target = reviewer)

| lang | SOP area | rule | bucket | errors | fixed | suggested/flagged | missed | coverage | extra changes (FP) | FP that QC rules require |
|---|---|---|---|---|---|---|---|---|---|---|
| gu | Caps | CAPS_MEDICAL | code | 25 | 15 | 4 | 6 | 76% | 4 | 3 |
| gu | Caps | SENT_START_CAP | code | 2 | 2 | 0 | 0 | 100% | 1 | 1 |
| gu | Caps | LOWER_NON_MEDICAL | llm | 2 | 2 | 0 | 0 | 100% | 2 | 0 |
| gu | Caps | DATE_SPOKEN_CASE | llm | 1 | 0 | 0 | 1 | 0% | 1 | 0 |
| gu | Comma missed | COMMA_LIST | llm | 4 | 0 | 0 | 4 | 0% | 0 | 0 |
| gu | Double Representation | DOUBLE_REP_TEST_FULL | llm | 6 | 6 | 0 | 0 | 100% | 2 | 1 |
| gu | Double Representation | BRACKET_NOTATION | llm | 1 | 0 | 0 | 1 | 0% | 1 | 0 |
| gu | Double Representation | DOUBLE_REP_IDENTICAL_SIDES | llm | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | Extra space | WS_DOUBLE_SPACE | code | 11 | 10 | 0 | 1 | 91% | 0 | 0 |
| gu | Extra space | WS_SPACE_BEFORE_PUNCT | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | OTHER | OTHER | llm | 0 | 0 | 0 | 0 | - | 1 | 0 |
| gu | Punctuation | FILLER_PUNCT | audio_flag | 1 | 0 | 0 | 1 | 0% | 0 | 0 |
| gu | Question mark | QUESTION_MARK | llm | 3 | 0 | 2 | 1 | 67% | 0 | 0 |
| gu | SOP not followed | NUM_UNDER3_WORDS | llm | 2 | 2 | 0 | 0 | 100% | 0 | 0 |
| gu | Spacing | WS_SPACE_AFTER_PUNCT | code | 8 | 8 | 0 | 0 | 100% | 0 | 0 |
| gu | Spacing | SPLIT_EXCEPTIONS | code | 1 | 1 | 0 | 0 | 100% | 1 | 1 |
| gu | Spacing | BRACKET_PAIR_SPACING | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | Spell error | SPOKEN_SIDE_VERBATIM | llm | 3 | 2 | 1 | 0 | 100% | 0 | 0 |
| gu | code switch | ENGLISH_WORD_LATIN_SCRIPT | llm | 1 | 0 | 1 | 0 | 100% | 0 | 0 |
| gu | combined word | SUFFIX_JOIN_NATIVE | code | 14 | 11 | 0 | 3 | 79% | 11 | 10 |
| gu | combined word | SUFFIX_JOIN_ENGLISH | code | 6 | 6 | 0 | 0 | 100% | 31 | 30 |
| gu | combined word | SUFFIX_JOIN_BRACKET | code | 6 | 4 | 2 | 0 | 100% | 3 | 2 |
| gu | combined word | SUFFIX_JOIN_NATIVE | not_error | 4 | 0 | 0 | 0 | - | 0 | 0 |
| gu | combined word | SUFFIX_JOIN_ENGLISH | not_error | 4 | 0 | 0 | 0 | - | 0 | 0 |
| gu | filler error | FILLER_AH_EH | not_error | 5 | 0 | 0 | 0 | - | 0 | 0 |
| gu | filler error | FILLER_LOWERCASE | code | 1 | 1 | 0 | 0 | 100% | 0 | 0 |
| gu | filler error | AFFIRMATION_NOT_FILLER | llm | 1 | 0 | 0 | 1 | 0% | 1 | 0 |
| te | Caps | CAPS_MEDICAL | code | 26 | 7 | 10 | 9 | 65% | 12 | 7 |
| te | Caps | LOWER_NON_MEDICAL | llm | 5 | 0 | 1 | 4 | 20% | 0 | 0 |
| te | Caps | DATE_SPOKEN_CASE | llm | 2 | 2 | 0 | 0 | 100% | 0 | 0 |
| te | Comma missed | COMMA_LIST | llm | 10 | 0 | 2 | 8 | 20% | 0 | 0 |
| te | Double Representation | DOUBLE_REP_TEST_FULL | llm | 6 | 4 | 0 | 2 | 67% | 3 | 0 |
| te | Double Representation | DOUBLE_REP_SAID_AS_WORD | llm | 1 | 0 | 0 | 1 | 0% | 0 | 0 |
| te | Extra space | WS_DOUBLE_SPACE | code | 11 | 11 | 0 | 0 | 100% | 0 | 0 |
| te | Punctuation | FILLER_PUNCT | audio_flag | 34 | 0 | 13 | 21 | 38% | 0 | 0 |
| te | Punctuation | SENTENCE_BOUNDARY | llm | 1 | 0 | 0 | 1 | 0% | 0 | 0 |
| te | Question mark | QUESTION_MARK | llm | 1 | 0 | 0 | 1 | 0% | 0 | 0 |
| te | SOP not followed | NUM_UNDER3_WORDS | llm | 2 | 0 | 0 | 2 | 0% | 0 | 0 |
| te | Spacing | BRACKET_PAIR_SPACING | code | 2 | 2 | 0 | 0 | 100% | 0 | 0 |
| te | Spacing | SPLIT_EXCEPTIONS | code | 1 | 0 | 0 | 1 | 0% | 1 | 1 |
| te | Spell error | SPOKEN_SIDE_VERBATIM | llm | 3 | 3 | 0 | 0 | 100% | 0 | 0 |
| te | code switch | ENGLISH_WORD_LATIN_SCRIPT | llm | 2 | 0 | 2 | 0 | 100% | 0 | 0 |
| te | combined word | SUFFIX_JOIN_ENGLISH | code | 0 | 0 | 0 | 0 | - | 5 | 5 |
| te | filler error | FILLER_AH_EH | code | 34 | 19 | 15 | 0 | 100% | 17 | 4 |
| te | filler error | AFFIRMATION_NOT_FILLER | llm | 31 | 10 | 20 | 1 | 97% | 22 | 0 |
| te | filler error | FILLER_LOWERCASE | code | 4 | 4 | 0 | 0 | 100% | 0 | 0 |
| te | filler error | FILLER_ALLOWED_SET | llm | 1 | 0 | 1 | 0 | 100% | 0 | 0 |
| **gu total (code+llm)** | | | | 101 | 73 | 10 | 18 | 82% | 59 | 48 |
| **all total (code+llm)** | | | | 244 | 135 | 61 | 48 | 80% | 119 | 65 |
| **te total (code+llm)** | | | | 143 | 62 | 51 | 30 | 79% | 60 | 17 |
