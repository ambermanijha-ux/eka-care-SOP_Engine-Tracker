# Pulse SOP compliance engine (Gujarati / Telugu)

The engine checks annotator transcripts after annotation. It is text only: it never hears the audio, so it never guesses what was said. For each transcript it produces:

- a **corrected transcript** with only SOP-certain fixes applied,
- **reviewer-style comments** (`Caps - Paralysis`, `combined word - દિવસથી`, `flag - X (verify on 1mg/Apollo/Netmeds)`),
- **advisory suggestions**: SOP violations it detected but did not apply,
- **audio flags**: places where the fix depends on the audio ("listen here"), never applied,
- a **verdict** (correct / minor / major).

The SOP and the Annotator Retraining doc are the authority; where they disagree the Retraining doc wins (`rules/CONFLICTS.md`).

**In production the engine needs only the annotator (2une) transcripts.** Ground truth and reviewer comments were used only to evaluate it and to learn two small settings files once (`rules/apply_policy.yaml`, `rules/severity.yaml`).

## Documents in this folder

| file | what it is |
|---|---|
| `README.md` | this overview: what it does, results, limits |
| `architecture.md` | diagrams of the whole workflow: the build pipeline (phases 1–5 and post-freeze), the runtime engine, guards, judge, data flow, and the second engine (engine2) |
| `setup.md` | install, `.env`, and how to run it on a new batch |
| `handoff.md` | step-by-step manual to reproduce everything from scratch, with every configuration value |
| `history.md` | the whole story: every stage, the scores at each stage (re-scored with today's scorer), the challenges and how they were handled |

All paths below are relative to `sop_engine/`.

## Run on a new batch

```bash
cd sop_engine
python -m engine.pipeline --in X.xlsx --lang auto          # reads column 2une_transcripts
# -> outputs/X_engine.xlsx with engine_corrected, engine_review, engine_suggestions, engine_audio_flags, engine_verdict, engine_edits
```

- `--lang auto` takes the language from the script of each row. Rows written only in English inherit the previous row's language.
- Secrets are read from `../.env`, and only variable names are ever printed.
- LLM calls are cached in `cache/llm_cache.sqlite` and their spend is tracked there (no budget cap since 30 Nov 2026).

Evaluation commands:

- `python -m eval.run_engine --split dev --run-id X`
- `python -m eval.compare A B` (applies the keep rule)
- `python scripts/check_leakage.py`
- `python scripts/check_secrets.py`
- `python tests/test_qc_rules.py` (unit tests for every QC code rule)
- `python scripts/check_spoken_safety.py` (code rules change 0 spoken words on all 413 rows)
- `python scripts/rule_table.py <dev_run> <train_run> <name>` (per-rule fixed / flagged / missed / FP)

## Architecture

Full diagrams: `architecture.md`. In short:

```mermaid
flowchart TD
    IN[annotator transcript + lang] --> N1[① code normalizer<br/>whitespace, brackets, decimals, X, units in braces,<br/>filler case, sentence caps, । → ., date/time braces]
    N1 --> L[①a filler lexicon · ①b medical dictionary]
    L --> QC[①c QC code rules · engine/qc_rules.py<br/>approved joins, honorific/number splits, list commas,<br/>Telugu ah/eh, date spoken case, small numbers, bracket glue]
    QC -- Telugu reply-position ah --> AJ[ah judge: Gemini + GPT must agree<br/>else ah kept + audio flag]
    AJ --> QC
    QC --> G[② Gemini · language & script]
    G --> GG{guards}
    GG --> P[③ GPT · formats & heuristics + drug flags]
    P --> PG{guards}
    PG --> POL{apply policy<br/>learned on train}
    POL -- apply --> J[④ Gemini judge<br/>one yes/no check per risky edit · fails closed]
    POL -- advisory --> SUG[suggestions<br/>not applied]
    J -- English words still in Indic script --> R[≤1 retry → guards → policy → judge]
    J --> W[whole-text content check]
    R --> W
    W --> N2[code normalizer again]
    N2 --> AF[audio flags<br/>filler punctuation, clause commas, okay boundary, undecided ah]
    N2 --> RW[review_writer · code]
    N2 --> V[verdict · code + rules/severity.yaml]
    RW --> OUT[corrected transcript · comments · suggestions · audio flags · verdict]
    V --> OUT
    SUG --> OUT
    AF --> OUT
```

**Guards** (`engine/guards.py`, `engine/shapes.py`). Every LLM edit must pass all of these, or it is dropped and logged:

1. **Schema and ownership.** The rule id is valid and owned by the stage, and confidence is at least 0.6.
2. **Exact match.** `before` is an exact, unambiguous substring that starts and ends on word boundaries (≤120 characters).
3. **Rule shape.**
   - Case rules change only letter case.
   - Join rules only remove a space. Native joins only use the listed Gujarati postpositions, and name + honorific stays separate.
   - Punctuation rules only touch punctuation: commas can only be inserted, and `?` can only be added.
   - Script rules only rewrite an Indic-typed word in Latin letters that sound the same. A consonant-skeleton check blocks translation.
   - Format rules keep the spoken words. A new `[spoken]{n}` must have the value of its spoken number words (en/gu/te).
   - Number-word edits need the same value and English context.
   - Spelling rules only respell inside their own bracket side.
   - Constraint rules (keep dialect, keep repeats, never translate, …) can never produce an edit.
   - DRUG_SPELLING is a flag only.
4. **Sentence starts.** No lower-casing of a sentence start.
5. **Content preservation.** The Indic letter skeleton, number values and `<is>` are unchanged, checked per edit and again over the whole text.

On dev, **0 of 21 guard rejections were correct edits**, and the final dev and test outputs contain **0 content changes**.

**Judge.** Since the QC sign-off (29 Nov 2026) the judge is **Gemini** through the LiteLLM proxy (`config.yaml: judge_model`); before that it was Sarvam, whose endpoint is not the proxy, so the judge prompt never contains SOP or rulebook text. It answers one factual yes/no question per edit, written by code. A missing answer counts as a rejection. It may veto only the families in `config.yaml: judge_veto_rules`. On train it accepted 88 of 126 correct edits (Sarvam: about 60 of 155).

**Telugu `ah` judge.** The one `ah` being asked about is marked ⟦ah⟧. Gemini and GPT (`config.yaml: ah_judge_vote`) must both answer "yes" (→ ఆ) or both "hesitation" (→ uh); otherwise the `ah` is kept and flagged for the reviewer to listen. The other reading is always added as a suggestion.

**Apply policy** (`rules/apply_policy.yaml`, learned on train only). On train, reviewers enforced several Retraining rules only rarely: commas after mid-sentence fillers were added in 32% of cases, and English word + Gujarati suffix joins in 29%. "Correct" rows still contain such violations.

An LLM rule may therefore change the text only if its train precision is at least 0.5 (n≥2). With less evidence, the mechanical bracket, number and spelling families still apply. Everything else is returned as **advisory suggestions** instead of being applied.

## Rule ownership (`rules/rulebook.yaml`, 84 rules)

Since the QC sign-off, the joins, Telugu `ah`/`eh` and the dictionary terms are decided by the QC code rules first (code row). The Gemini/GPT rows show what the LLM stages may still propose for the cases code does not cover.

| owner | # | rules | behaviour |
|---|---|---|---|
| **code** (`engine/normalizer.py`, `engine/fillers.py`, `engine/medterms.py`, `engine/qc_rules.py`) | 19 + QC | WS_* (5), BRACE_INNER_SPACE, BRACKET_BROKEN / PAIR_SPACING / JUNCTION, DECIMAL_LEADING_ZERO, DIM_X_FORMAT, BRACE_NUM_UNIT_SPACE, FILLER_LOWERCASE, SENT_START_CAP, DANDA_TO_STOP, DATE_BRACE_FORMAT, TIME_BRACE_FORMAT, IS_TAG_FORMAT. **QC code rules:** SUFFIX_JOIN_ENGLISH / BRACKET / NATIVE (approved list), TELUGU_U_SUFFIX, SPLIT_EXCEPTIONS, COMMA_LIST (dictionary terms), Telugu FILLER_AH_EH / AFFIRMATION_NOT_FILLER (with the `ah` judge), CAPS_MEDICAL (dictionary), and the certain cases of DATE_SPOKEN_CASE, NUM_UNDER3_WORDS, BRACKET_PAIR_SPACING. Gujarati `ah`/`eh`: never touched | always, through the guards |
| **gemini** (language/script) | 17 | **applied:** SUFFIX_JOIN_NATIVE (gu), SUFFIX_JOIN_BRACKET, SPLIT_EXCEPTIONS, FILLER_ALLOWED_SET, DR_TO_DOCTOR · **advisory:** ENGLISH_WORD_LATIN_SCRIPT, ENGLISH_MEDICAL_TERMS, PROPER_NOUN_ENGLISH, SUFFIX_JOIN_ENGLISH, TELUGU_U_SUFFIX, AFFIRMATION_NOT_FILLER, Telugu FILLER_AH_EH, SUFFIX_JOIN_NATIVE (te) · **constraints only:** VERBATIM_NO_TRANSLATE, HALF_WORD_REPEAT_KEEP, DIALECT_KEEP, SEMANTIC_FILLERS_KEEP, EXAM_SOUNDS, TINNITUS_QUI | guarded |
| **gpt** (formats/heuristics) | 42 | **applied:** BRACKET_NOTATION, NUM_3PLUS / NUM_UNDER3_*, ACRONYM_SPACED, UNITS, DATE/TIME/RANGE/DIMENSIONS/DOSAGE/GRADE/OBGY/ONCOLOGY/OPHTHAL/SPINE formats, SYMBOL_PLUS, MINUS_U2212, DOUBLE_REP_* (7), SPOKEN_SIDE_VERBATIM, BRAND_FORMAT, CAPS_MONTH, DATE_SPOKEN_CASE, LOWER_NON_MEDICAL (gu) · **advisory:** CAPS_MEDICAL, FILLER_PUNCT, QUESTION_MARK, COMMA_LIST, SENTENCE_BOUNDARY, LOWER_NON_MEDICAL (te) · **flag only:** DRUG_SPELLING · **constraints only:** QUERY_WORD, DICTATION_MODE, SHORT_FORMS, CONTENT_SENSITIVITY | guarded |
| **judge** (Gemini; Sarvam before 29 Nov 2026) | – | yes/no verification of the `judge_veto_rules` edits (AFFIRMATION, SUFFIX_JOIN_NATIVE, FILLER_AH_EH, LOWER_NON_MEDICAL, NUM_UNDER3_WORDS, SPOKEN_SIDE_VERBATIM, BRAND_FORMAT). Also scans for English words still in Indic script (feeds the retry) and, with GPT, decides Telugu reply-position `ah`. It cannot add edits. | veto only |
| **audio flags** | – | FILLER_PUNCT and clause commas (QC D), `, okay` sentence boundary, undecided Telugu `ah`: shown to the reviewer, never applied, severity minor | flag only |
| **audio** (out of scope) | 6 | AUDIO_IS_PLACEMENT, AUDIO_MISHEARD, AUDIO_MISSED, AUDIO_FILLER_PRESENCE, AUDIO_PROSODY, FILE_REJECT_DEFERRED | never touched |

Models:

- `gpt-6.1-sol-litellm`, with `reasoning_effort=low`. That's the lowest setting the proxy allows; it rejects temperature 0 while reasoning is on.
- `vertex_ai/gemini-3.5-flash`, via `IRON_GEMINI_MODEL`, at temperature 0.
- `sarvam-105b`, at temperature 0 (the judge until 29 Nov 2026; now unused).

Current prompts: `prompts/gemini_lang_script_v003.md`, `prompts/gpt_format_heuristics_v004.md`, `prompts/sarvam_judge_v001.md` (the judge question template, now sent to Gemini), `prompts/sarvam_scan_v001.md` and `prompts/gemini_ah_judge_v001.md`. `gpt_format_heuristics_v005.md` (clause-comma flags) was tried in i12 and reverted. Few-shots are train only (`rules/fewshot/`). The configuration frozen for the Phase-5 test run (gemini v002, gpt v003) is recorded in `experiments/FROZEN`; the engine has changed since.

## Results

### Current engine (i13, 30 Nov 2026): fixed-or-flagged coverage
Headline metric: **coverage** = the share of SOP errors the engine fixes, or suggests / flags at the right place. Audio-flag items and QC "not an error" items are scored separately. Train + dev only: the test split stays locked, and a fresh ~100-row batch reviewed under the QC rules is needed as proof. Scores at every stage: `history.md`. Per-rule table: `experiments/i13_rule_table.md`.

| split | fix rate (= R) | coverage | precision | audio flags covered | identity (lenient) | content changes |
|---|---|---|---|---|---|---|
| dev (79) | 50.0% | **81.0%** | 0.527 | 7/7 | 0.750 | 0 |
| train (242) | 53.2% | **82.3%** | 0.547 | 26/28 | 0.894 | 0 |

**Test split, post-freeze run (owner request; not clean proof):** fix rate 57.7%, coverage **88.5%**, P 0.484, verdict macro-F1 0.792, 0 content changes (frozen engine on the same split, today's scorer: 34.6% / 80.8% / 0.545 / 0.664). See `experiments/test_postfreeze_report.md`.

By language on test: Gujarati 20/20 errors fixed. Telugu 10 fixed, 16 flagged, 6 missed (81% coverage):
- the misses are 3 clause commas (audio) and 3 reviewer changes against the SOP's own examples (`dysuria`, `Sleep Study`);
- the flagged ones are mostly Telugu `ah` and intonation-dependent sentence boundaries.

Train + dev together: 244 SOP errors → **128 fixed, 72 suggested/flagged, 44 missed**; 108 false positives, of which 66 are changes a QC or SOP rule requires that the Batch-1 reviewers skipped.

Precision against these reviewers is low mainly for that reason. Against the **QC-updated** target (the reviewer target plus the QC code rules the reviewers skipped), precision is about 0.79 and the fix rate 65–69% (`experiments/qc_before_after.md`, i10). That target is circular for code rules, so QC must confirm it with `experiments/relabel_report.md` / `outputs/relabel_report.xlsx` (64 conflicting rows + a 25-row spot-check sample).

### Phase-5 frozen engine (historical; numbers as reported at the freeze, before the QC buckets)

### How to read the results

Each row of the results table combines **which data** the engine was scored on with **which version** of the engine was run.

**Which data.** The 402 usable Batch-1 rows were split into three groups:

| split | rows | used for |
|---|---|---|
| **train** | 242 | learning settings: few-shot examples, which rules to apply vs only suggest (`rules/apply_policy.yaml`), which issues count as major (`rules/severity.yaml`) |
| **dev** | 79 | the practice set: improvements were tried here and kept only if they helped |
| **test** | 81 | the final exam: locked until the engine was frozen, then run exactly once, with no changes afterwards |

Dev numbers are somewhat optimistic, because the engine was tuned while looking at dev. **Test numbers are the honest estimate of performance on new data.**

**Which version:**

| version | what runs |
|---|---|
| **identity** | output = input, unchanged. The "do nothing" floor. |
| **code-only** | only the deterministic rule code (spacing, brackets, filler spelling, date/time formats, …), with no AI models. The simple baseline to beat. |
| **v1** | the first full engine (end of Phase 3), before the optimisation loop |
| **final** | the full frozen pipeline: code → Gemini → GPT → guards → Sarvam checks. This is the version to use in production. |

**Reading the comparisons:**

- **Final vs code-only (same data)** shows what the AI stages add on top of plain rules. On test, F1 rises from 0.36 to 0.39 and verdict macro-F1 from 0.36 to 0.70, but SOP-RER falls from 0.17 to 0.03. That fall is mostly the Gujarati join disagreements explained in the notes below the table.
- **Dev vs test (same version)** shows how well the tuning generalises. Dev final has SOP-RER 0.224 against 0.031 on test, so the engine does worse on unseen data; almost all of the drop is in Gujarati.
- **The headline number is "test · final".**

### What each metric means

All scores are measured against the **cleaned target** (`sop_target_clean`): the reviewer's corrected transcript with every audio-dependent change undone (an engine without audio can't be expected to make those), plus the purely mechanical whitespace and bracket fixes.

| metric | meaning | better |
|---|---|---|
| **SOP-RER** | share of the fixable SOP errors removed, measured as token edit distance to the target. 0 = no better than the input; negative = further from the target than the input was. | higher |
| **P** (precision) | of the edits the engine made, the share that match the reviewer's fixes | higher |
| **R** (recall) | of the reviewer's text-fixable fixes, the share the engine also made | higher |
| **F1** | balance of P and R | higher |
| **identity strict / lenient** | on rows the reviewer passed as `correct`: strict = output byte-identical; lenient = no change beyond code mechanics. The 97% floor applies to lenient. | higher |
| **content changes** | changes to what was said that survived the guards (hallucinations). Must be 0. | 0 |
| **mWER** | error rate on markup tokens only (bracket pairs, fillers, caps, …) | lower |
| **PER** | punctuation error rate | lower |
| **lint left** | SOP violations still detectable by the linter after the engine ran | lower |
| **verdict acc / macro-F1** | agreement of the engine's verdict (correct / minor / major) with the verdict implied by the reviewer's SOP fixes. Macro-F1 weighs the three classes equally, so it isn't dominated by "correct". | higher |
| **review F1** | category-level match between the engine's comments and the reviewer's SOP comments | higher |
| **$/row** | LLM cost per transcript | lower |

The literal target (`sop_target`, the reviewer's version without the extra mechanical cleanup) is reported in the notes.

| run | SOP-RER | P | R | F1 | identity strict / lenient | content changes | mWER | PER | lint left | verdict acc / macro-F1 | review F1 | $/row |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev · identity | 0.000 | – | 0.000 | 0.000 | 1.000 / 1.000 | 0 | 0.173 | 0.055 | 59 | 0.519 / 0.228 | – | 0 |
| dev · code-only | 0.143 | 0.882 | 0.208 | 0.337 | 0.929 / 1.000 | 0 | 0.135 | 0.051 | 36 | 0.608 / 0.368 | – | 0 |
| dev · v1 | 0.194 | 0.676 | 0.319 | 0.434 | 0.857 / 0.929 | 0 | 0.135 | 0.050 | 29 | 0.620 / 0.603 | 0.312 | 0.022 |
| **dev · final** | **0.224** | **0.694** | **0.347** | **0.463** | 0.857 / 0.929 | 0 | 0.129 | 0.048 | 29 | 0.633 / 0.616 | 0.338 | 0.023 |
| test · identity | 0.000 | – | 0.000 | 0.000 | 1.000 / 1.000 | 0 | 0.151 | 0.068 | 60 | 0.556 / 0.238 | – | 0 |
| test · code-only | 0.167 | 0.773 | 0.236 | 0.362 | 0.871 / 1.000 | 0 | 0.109 | 0.060 | 34 | 0.605 / 0.361 | – | 0 |
| **test · final** | **0.031** | **0.583** | **0.292** | **0.389** | 0.839 / 0.968 | 0 | 0.115 | 0.062 | 30 | 0.605 / **0.702** | 0.291 | 0.022 |
| test · final, 71 rows never seen | 0.058 | 0.625 | 0.303 | 0.408 | 0.815 / 0.963 | 0 | 0.124 | 0.060 | 29 | 0.592 / 0.696 | – | 0.022 |

Notes:

- **Per language (final, dev → test):**
  - Gujarati: SOP-RER 0.292 → −0.119, P 0.62 → 0.52, R 0.52 → 0.48.
  - Telugu: SOP-RER 0.160 → 0.148, P 0.90 → 0.78, R 0.22 → 0.16.
- **The test drop is a Gujarati effect.** On test, the Retraining-mandated joins `દિવસ થી` → `દિવસથી` (SUFFIX_JOIN_NATIVE: 2 of 7 edits matched the GT) and `[..]{..} ના` → `{..}ના` (SUFFIX_JOIN_BRACKET: 0 of 4) were mostly not made by these reviewers. This is CONFLICTS B5.
  - On test the engine therefore beats code-only on F1 and verdict macro-F1, but not on SOP-RER.
  - The engine was not tuned after the test run.
- **Literal target (`sop_target`):** dev SOP-RER 0.108, P 0.53, R 0.28; test −0.247, P 0.25, R 0.15. Every code whitespace fix that the GT missed counts as an FP here.
- **Reviewer-verdict accuracy** (reference only): dev 0.49, test 0.48. Verdict disagreement in duplicate reviews (17 of 36 pairs) limits what any engine can score.
- **Pre-split exposure:** 10 test rows were looked at during data validation before the split (see LOG). The "never seen" row of the table excludes them.
- **Latency:** about 10 s of LLM time per row. Rows run 8 at a time.

**LLM spend at the freeze: $23.66** (GPT $16.26, Gemini $7.21, Sarvam about $0.19 estimated): labelling, calibration, 2 train runs plus a policy run, 8 dev runs, 1 test run and the full 413-row export (`outputs/batch1_engine_output.xlsx`, not committed; it still holds the frozen engine's output). **Total spend to date: $43.45.** The budget cap was removed on 30 Nov 2026; spend is still tracked.

## Where the remaining errors are (engine i13, train + dev)

All 44 missed errors were checked one by one:

1. **They depend on the audio (17):** commas between clauses (12; flagging them gave 93 false alarms for 2 hits, so this was reverted), question marks from intonation (3), an acronym said as a word, a sentence boundary.
2. **The reviewer goes against the SOP's own examples, or a reviewer choice the SOP doesn't cover (about 19):** caps such as "Left Hip Replacement" (SOP: `left Hip Replacement`), standalone medical adjectives (now suggested), lowercase words inside a named diagnosis, Gujarati joins not on the QC list (`જ`, `તુ`, `ન`).
3. **They need a drug or brand lookup, or got scored as a miss although the engine made the reviewer's change (about 8).**

**False positives (108):** 66 are changes a QC or SOP rule requires that the reviewers skipped (Gujarati English joins 30, native joins 10, capitalisation 10, …). Telugu `ah` accounts for 23; the text alone cannot settle ఆ vs uh, and every one carries the other reading as a suggestion.

## What still needs audio or human judgment

- **Audio** (never touched): `<is>` placement, misheard or missed words, numbers and drug names, which filler was said, intonation-based sentence boundaries and question marks, Reject/Deferred.
- **Audio flags** (shown to the reviewer as "listen here", severity minor): punctuation around fillers, judge-rejected list commas, `, okay` → `. Okay`, Telugu `ah` the two judges disagree on.
- **Suggestions** (the engine detects them, a human decides; see `engine_suggestions`): the other reading of every changed Telugu `ah`, Gujarati "yes" (`હા`), QC-flagged dictionary terms and medical adjectives, undecided Gujarati joins and `વાળો`-type suffixes, a word glued after a bracket pair, advisory LLM rules (QUESTION_MARK, ENGLISH_WORD_LATIN_SCRIPT, …).
- **Flag only:** drug-name spelling (verify on 1mg/Apollo/Netmeds).
- **Open questions for QC:** `rules/OPEN_QUESTIONS.md` §7–8.

## Remaining challenges (summary)

Full list with sizes and next steps: `history.md` §7.

- **Need audio:** Telugu `ah` (ఆ vs uh), clause commas, intonation-based sentence boundaries and question marks, which filler was said.
- **Noisy yardstick:** about 60% of false positives are QC-required changes the Batch-1 reviewers skipped. About 10 misses are reviewer changes against the SOP's own examples. Reviewers also disagree with each other.
- **Waiting on QC:** the re-labelling sign-off and the questions in `rules/OPEN_QUESTIONS.md` §7–8.
- **Proof:** no clean held-out set for the current engine. A fresh batch of about 100 reviewed rows is needed.
- **Process:** GPT is not deterministic, drug/brand formats need a reference list, review-comment wording is untuned, the dictionary build script would drop hand-added terms, and nothing since dc741d4 is committed.

## Second engine: ground-truth audit and formatting tiers (`gsheet_analysis/`)

A separate workstream (30 Nov – 1 Dec; clean copy and handoff in `/home/jovyan/aadi`) audited the 244-row QC sheet and built a three-tier formatting engine (26 rules / two-model agreement / audio flags). Findings: 112 of 240 usable ground-truth cells break the SOP. WER with the tiers on both sides: 9.80 → 8.47 (rules) → 7.74 (rules + LLM). It does not change the Pulse engine, and its scores are not comparable with the ones above. 47 of its rows are in our test split. The two engines disagree on sentence-start capitals, `Doctor`, and `ah`/`eh`: see `history.md` §8.

## Repository map

| Area | Files |
|---|---|
| Engine | `engine/` (normalizer, fillers, medterms, qc_rules, punctuation, stages, guards, shapes, pipeline, review_writer, verdict, linter, tokens, llm) |
| Rules | `rules/` (rulebook, CONFLICTS, OPEN_QUESTIONS, severity, apply_policy, medical_terms, filler_lexicon, few-shots) |
| Evaluation | `eval/` (dataset, align, label_diffs, metrics, report, run_engine, compare, diag, rule_precision, baseline) |
| Tests and checks | `tests/test_qc_rules.py`, `scripts/check_spoken_safety.py`, `scripts/check_leakage.py`, `scripts/check_secrets.py` |
| Reports | `scripts/rule_table.py`, `scripts/qc_before_after.py`, `scripts/relabel_report.py`, `documents/history.md` |
| GT audit / engine2 | `gsheet_analysis/` (`gtfix/`, `engine2/`, `SOP_engine_report.md`), `data/gsheet/`; story in `documents/history.md` §8 |
| Experiments | `experiments/LOG.md` (every decision and iteration), `experiments/runs/<id>/report.md` |
| Data | `data/` (rows, labeled hunks, frozen splits; test is locked) |
