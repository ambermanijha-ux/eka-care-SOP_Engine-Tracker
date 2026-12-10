# Test split, post-freeze run (i13 engine), 30 Nov 2026

**Status: post-freeze, not clean proof.** The test split was run once at the Phase-5 freeze (`final_test`). The engine has changed since (QC sign-off, i10–i13), and the split has been seen. This run was made at the owner's request. Nothing was tuned on it. A fresh batch of about 100 rows reviewed under the QC rules is still needed as proof.

Run: `python -m eval.run_engine --split test --run-id i13_test_postfreeze --final` (81 rows, $0.02; most calls were cached from the 413-row export). Both runs below are scored with today's scorer (QC buckets, coverage), so `final_test` differs slightly from the numbers reported at the freeze.

## Overall (target = Batch-1 reviewer corrections, SOP part)

| run | fix rate (R) | coverage | P | F1 | audio flags | identity strict / lenient | content changes | verdict acc / macro-F1 |
|---|---|---|---|---|---|---|---|---|
| code-only, current rules | 46.2% | 82.7% | 0.490 | 0.475 | – | – / 0.806 | 0 | – |
| final_test (frozen Phase-5 engine) | 34.6% | 80.8% | **0.545** | 0.424 | 9/13 | 0.839 / **0.968** | 0 | 0.568 / 0.664 |
| **i13 engine (current)** | **57.7%** | **88.5%** | 0.484 | **0.526** | **11/13** | 0.742 / 0.806 | **0** | **0.704 / 0.792** |

Against the **QC-updated target** (reviewer target plus the QC code rules the reviewers skipped; circular for code rules): fix rate 71.2%, coverage 93.2%, P 0.839.

## By language (i13 vs final_test)

| lang | fix rate | coverage | P | false positives | of which a QC/SOP rule requires |
|---|---|---|---|---|---|
| Gujarati | 55.0% → **100%** (20/20) | 100% → 100% | 0.458 → 0.476 | 22 | 20 |
| Telugu | 21.9% → **31.2%** | 68.8% → **81.2%** | 0.778 → 0.500 | 10 | 2 |

## Per rule (52 SOP errors; full table `experiments/i13_test_rule_table.md`)

- **Fixed 30, suggested/flagged 16, missed 6 → 88% coverage.**
- **Missed (all Telugu):** COMMA_LIST 3 (clause commas, which depend on the audio), LOWER_NON_MEDICAL 2, CAPS_MEDICAL 1.
- **False positives 32:** 22 are QC-required changes the reviewers skipped (Gujarati English joins 8, native joins 6, bracket joins 4, caps/sentence caps 4). Telugu `ah` accounts for 7: the text alone cannot settle ఆ vs uh, and each one carries the other reading as a suggestion.
- **Identity (lenient) 0.968 → 0.806:** 6 rows the reviewers passed as `correct` now get SOP fixes: English joins (3), a native join, medical caps (2), double spaces. All are QC or SOP code rules.
- **SOP-RER** (0.031 → 0.010) stays near zero for the same reason. Every QC join the reviewers did not make counts as distance from their target.

## Telugu on test: why 31% fixed, 81% covered

Telugu has 32 SOP errors on the test split: **10 fixed (31%), 16 suggested/flagged (50%), 6 missed (19%).**

**The 6 missed:**

| errors | reviewer change | why the engine did not make it |
|---|---|---|
| 3 | comma between two clauses | depends on the audio; a flag for these was tried in i12 and gave 93 false alarms for 2 hits, so it was reverted |
| 1 | `dysuria` → `Dysuria` | the SOP keeps symptoms lowercase and names "dysuria" as its example (LOWER_NON_MEDICAL): the reviewer contradicts the SOP |
| 2 | `Sleep Study` → `sleep study` | the SOP's own CAPS_MEDICAL example is "Sleep Study": the reviewer contradicts the SOP |

So 3 depend on the audio and 3 are reviewer changes against the SOP's own examples. If QC confirms the SOP on the last 3, Telugu missed falls to 3 of 32 (9%).

**The 16 flagged instead of fixed:**

| errors | type | why only flagged |
|---|---|---|
| 9 | Telugu `ah` → ఆ or uh | the two judges disagreed (kept + flagged), or one reading was applied and the other suggested; from text alone the call is right about 63% of the time |
| 3 | `, okay` → `. Okay` | sentence boundary, depends on intonation |
| 1 | `don't` → `. Don't` | sentence boundary, depends on intonation |
| 1 | `ah` → `hmm` | which filler was said is audio |
| 1 | `న్యూమర్` → `numer` | English word typed in Telugu script: suggested, not applied |
| 1 | double space next to an `ah` | flagged together with the kept `ah` |

Telugu `ah` is the main reason the Telugu fix rate is low. Gujarati errors are mostly mechanical (joins, spaces, caps), which code handles exactly, hence 20/20.

**Levers:**
- `ah_judge_vote: [gemini]` fixes more `ah` outright, at the cost of about one wrong in three.
- A QC answer on "dysuria" / "Sleep Study" settles 3 misses.
- The rest needs audio.

## Reading it
- The current engine finds and handles far more SOP errors on unseen-at-design-time data: coverage rises from 81% to 89%, fix rate from 35% to 58%, verdict macro-F1 from 0.66 to 0.79, and there are 0 content changes.
- The precision drop and the identity drop come from QC rules that the Batch-1 test reviewers did not apply, the same pattern as on train and dev.

## Remaining challenges
See `documents/history.md` §7: audio-only decisions (Telugu `ah`, clause commas, intonation), a noisy yardstick (QC rules reviewers skipped, changes against SOP examples), open QC questions, and the need for a fresh reviewed batch as clean proof.
