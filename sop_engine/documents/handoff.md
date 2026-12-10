# Handoff manual: reproducing the whole pipeline

This manual lets someone new rebuild, re-evaluate and extend the Pulse SOP compliance engine. The second engine (engine2) is in §7e. The live tracker service and its default ruleset, the client's Pulse LLM Check document (8 Dec 2026), are in §7f. Every step names its command, inputs, outputs, the settings it uses and the numbers you should see. Run all commands from `sop_engine/`. Install and `.env` setup are in `setup.md`.

There are two ways to reproduce:

- **A. Fast path.** Use the committed artefacts (rulebook, splits, labels, few-shots, policy, severity, prompts) and only run the engine and evaluation. Needs about $2 per dev or test run.
- **B. Full rebuild.** Regenerate every artefact from the raw sheet and PDFs, in the order below. Needs about $25.

> **About exact numbers.** GPT runs at `reasoning_effort=low` with the proxy's default temperature (1). The proxy rejects 0, so fresh calls are not byte-deterministic. The original numbers come from `cache/llm_cache.sqlite`.
> - **To reproduce them exactly, copy that cache file along with the repo.** It is gitignored because it holds transcripts and model outputs; send it by a private channel.
> - Without it, expect small differences (± a few hunks). In our own re-runs with fresh calls (for example `final_dev` against `i06`), the metrics were identical.

---

## 0. Ground rules that must be kept

| rule | how it is enforced |
|---|---|
| Never print, log or commit secret values; print only variable names | `engine/llm.py` reads `.env` with `dotenv_values`; `scripts/check_secrets.py` (exit 1 on hit) |
| The SOP goes only to the LiteLLM endpoint | Gemini and GPT prompts contain rulebook text; the Sarvam prompts never do (`prompts/sarvam_*`). Exception on record: the engine2 GT audit let chat sub-agents read SOP text (`history.md` R17) |
| The test split is not read until the final run | `eval/run_engine.py` refuses `--split test` unless `--final` and `experiments/FROZEN` |
| No dev or test strings in prompts, rules or code | `scripts/check_leakage.py` (6-gram check; exit 1 on hit) |
| Few-shots only from train | `scripts/build_fewshots.py` reads only `split == "train"` |
| Learned settings only from train | `learn_severity.py`, `learn_apply_policy.py` and `calibrate_judge.py` assert train |
| AUDIO errors are out of scope; never guess what was said | AUDIO hunks are reverted in the target; guards block content changes |
| Commit after each phase | the git history has one commit per phase |

---

## 1. Configuration reference (`config.yaml`)

| key | value | why |
|---|---|---|
| `paths.env_file` | `../.env` | secrets live outside the project |
| `paths.dataset` | `../trial_data/Batch1_QC_reviews_GU_TE_clean.xlsx` | 413 rows; columns `2une_transcripts, ground_truth, reviewer_comment, verdict` |
| `paths.sop_pdf` / `retraining_pdf` | `../SOP/Pulse SOP.pdf`, `../SOP/Pulse_Annotator_Retraining.pdf` | the authority; the Retraining doc overrides the SOP |
| `paths.cache_db` | `cache/llm_cache.sqlite` | cache plus spend ledger |
| (no `budget_usd`) | – | no budget cap: removed by the owner on 30 Nov 2026 (was 20, then 50). Spend is still tracked |
| `seed` | `1729` | split shuffling |
| `max_concurrency` | `8` | thread pool and semaphore (`.env MAX_CONCURRENCY` overrides) |
| `request_timeout_s` | `180` | per call |
| `models.gpt` | `id: gpt-6.1-sol-litellm`, keys `IRON_LLM_BASE_URL` + `OPENAI_API_KEY`, `params: {reasoning_effort: low}`, `response_format: json_object` | lowest allowed setting: temperature 0 is rejected with reasoning on, and `none`/`minimal` are unsupported. `reasoning_effort: medium` was tried in i05 and was worse |
| `models.gemini` | `id_env: IRON_GEMINI_MODEL` (= `vertex_ai/gemini-3.5-flash`), key `IRON_GEMINI_API_KEY`, `params: {temperature: 0, reasoning_effort: low}` | |
| `models.sarvam` | `id: sarvam-105b`, `SARVAM_API_BASE` + `SARVAM_API_KEY`, `params: {temperature: 0}` | reasoning made the judge worse (5/8 vs 6/8 on a probe) |
| `price_per_mtok` | gpt 2/10, gemini 1.5/9, sarvam 0.5/1.5 | fallback only; the proxy's `x-litellm-response-cost` header is used when present. Sarvam has no header, so its cost is an estimate |
| `prompt_versions` | `gemini: v003, gpt: v004, judge: v001, ah_judge: v001, labeler: v001` | v002/v003 are the frozen test versions (`experiments/FROZEN`); v003/v004 align the focus bullets with the QC sign-off (i10). gpt v005 (clause-comma flags) was tried in i12 and reverted. `ah_judge` = the Telugu `ah` prompt (i11) |
| `splits` | `train 0.6, dev 0.2, test 0.2` | |
| `fillers.apply_sources` / `suggest_sources` | `[SOP, QC_SHEET]` / `[PROPOSED]` | which filler-lexicon mappings (`rules/filler_lexicon.json`) are applied vs only suggested |
| `punctuation.filler_comma` | `suggest` | only used when opts `qc_rules` is off; with the QC rules on, punctuation around fillers is an audio flag |
| `judge_model` | `gemini` | QC sign-off (i10): Gemini replaces Sarvam as the verification judge (train calibration 88/126 correct edits accepted vs Sarvam ~60/155) |
| `ah_judge_vote` | `[gemini, gpt]` | Telugu reply-position `ah`: every listed model must give the same label (yes → ఆ, hesitation → uh), else the `ah` is kept and flagged. Train: Gemini alone 26 right / 14 wrong; agreement 16 / 5 (19 flagged). `[gemini]` = the i11 behaviour |
| `judge_veto_rules` | `AFFIRMATION_NOT_FILLER, SUFFIX_JOIN_NATIVE, FILLER_AH_EH, LOWER_NON_MEDICAL, NUM_UNDER3_WORDS, SPOKEN_SIDE_VERBATIM, BRAND_FORMAT` | from judge calibration on train (step 3.3); SUFFIX_JOIN_NATIVE added at the QC sign-off (LLM ને/ના joins need a justification) |

Constants in code:

| where | constant | value |
|---|---|---|
| `engine/stages.py` | `MIN_CONF` | 0.6 for both stages |
| `engine/guards.py` | `MAX_BEFORE_CHARS` | 120 |
| `engine/shapes.py` | transliteration match (`sounds_same`) | consonant-skeleton `fuzz.ratio` ≥ 60 (exact match if a skeleton is ≤ 2 characters) |
| `engine/shapes.py` | respelling | same first letter, `fuzz.ratio` ≥ 70, plus `RT_RESPELL = {not/naught → nought}` |
| `engine/shapes.py` | `GU_POSTPOSITIONS` / `GU_UNDECIDED_JOIN` | થી માં ને નો ની નું ના નાં / જ માટે (suggestion only) |
| `engine/qc_rules.py` | `GU_JOIN_ALWAYS`, `GU_JOIN_AFTER_ENGLISH`, `TE_SUFFIXES` | થી માં નો ની નું નાં (always, also after a Gujarati word); ને ના (only after an English word / bracket, not before `?`/`,`, ના not before a verb); లో కి కు ని ను తో గా ఉ |
| `engine/qc_rules.py` | `HONORIFICS`, `NUM_WORDS`, `GU_NEG_VERBS`, `LIST_CATS` | split exceptions, negation guard, list-comma dictionary categories (drug + drug pairs never split) |
| `engine/linter.py` | number-word misspelling hint | `fuzz.ratio` ≥ 80 to an English number word (or `not`/`naught`) |
| `engine/normalizer.py` | `ah_policy` | `none` since the QC sign-off: Gujarati `ah`/`eh` stay; Telugu `ah`/`eh` are resolved in `engine/qc_rules.py` (mid-sentence → uh in code, reply position → `ah` judge: ఆ / uh / kept + flagged) |
| `engine/qc_rules.py` | `_DUR`, dose words | NUM_UNDER3_WORDS code case: duration/count nouns (years, months, weeks, days, hours, times) after a Latin word; never after tablet/tab/capsule/cap/mg/ml/dose/number/no/page/room/bed |
| `rules/medical_terms.yaml` | `medical_adjective` | 15 standalone medical adjectives (Cardiac, Neurological, …), all in `needs_qc`: suggested, never applied (OPEN_QUESTIONS §8) |
| `engine/normalizer.py` | `sent_start_cap` | on after `. ? !` |
| `engine/normalizer.py` | `sent_start_cap_text_start` | off |
| `eval/dataset.py` | misaligned ground truth | `fuzz.ratio(input, gt) < 40` |
| `scripts/build_fewshots.py` | `K_POS, K_NEG, CTX` | 3, 2, 2 (3 negatives per AUDIO rule) |
| `scripts/learn_severity.py` | `MIN_SUPPORT, MAJOR_P` | 3, 0.5 |
| `scripts/learn_apply_policy.py` | `MIN_N, MIN_PREC` | 2, 0.5 |
| `eval/compare.py` (keep rule) | | SOP-RER or F1 up; precision drop ≤ 1 pt; lenient identity ≥ min(0.97, base); content changes not up |

---

## 2. Phase 1: setup and model discovery

1. **Install the packages:** `pip install -r requirements.txt` (Python 3.12).
2. **Create `../.env`** with the variables listed in `setup.md §3`.
3. **Smoke test:** `python scripts/smoke_test.py` → `experiments/model_smoke.json`.
   - It checks JSON mode, json_schema support, latency and max context: GPT 922k, Gemini 1,048,576, Sarvam 128,000.
   - The Sarvam context was corrected by hand to 128000, because the error-message parser misread it.
4. **The shared client** is `engine/llm.py` → `LLM.chat_json(role, messages, prompt_version, tag)`. It:
   - caches on sha256(model, prompt_version, params, messages), storing only parseable JSON;
   - retries 5 times with exponential backoff, except that a 400 that isn't a context error is not retried;
   - limits concurrency with a semaphore and protects sqlite with a lock;
   - records the spend of every uncached call (no cap since 30 Nov 2026);
   - uses `max_completion_tokens` for GPT and `max_tokens` for the others.
5. **Commit.**

## 3. Phase 2: data, rulebook, labels, splits, baselines

### 3.1 Extract the docs
`python scripts/extract_docs.py` → `docs_txt/Pulse_SOP.txt`, `docs_txt/Pulse_Annotator_Retraining.txt` (gitignored, confidential). It uses pdfplumber, with tables appended per page. Indic glyphs come out lossy.

### 3.2 Rulebook (hand-built, committed)
`rules/rulebook.yaml` holds 84 rules; each has `id, source (doc + page/section), owner, statement, examples [{wrong, right}]`.

| owner | rules |
|---|---|
| code | 19 |
| gemini | 17 |
| gpt | 42 |
| audio | 6 |

Rules for building it:

- The Retraining doc overrides the SOP.
- Every conflict goes in `rules/CONFLICTS.md`: section A is SOP vs RT (13), B is GT vs RT (11), C is conflicts inside the SOP (3).
- Indic examples are re-typed from the data where extraction broke conjuncts.
- The ownership design is fixed:
  - code: whitespace, punctuation spacing, brackets, decimals, X, units in braces, `ah`/`eh` → `uh`, filler lowercase, sentence-start cap, `।` → `.`, date/time braces;
  - gemini: language and script;
  - gpt: formats and heuristics;
  - sarvam: judge only.

### 3.3 Rows, exclusions, splits
`python -m eval.dataset` writes `data/rows.jsonl`, `data/splits/{train,dev,test}.txt` and `data/excluded.jsonl`.

- **Language** comes from the row block (rows 1–211 gu, 212–413 te). Script is asserted to agree on every Gujarati/Telugu row: 367/367. 44 rows are English-only and 2 are Hindi (rows 94 and 161).
- **Exclusions (11):** bad_audio 4, not rated 1, empty input 1 (row 214), minor/major without GT 4, GT belonging to another clip 1 (row 219).
- **`correct` rows:**
  - Target = input (the identity set), unless the GT really differs; then target = GT.
  - GTs belonging to other clips are ignored (rows 312, 345).
  - If a duplicate twin has a GT, the twin's GT becomes the target (flag `dup_conflict`; 14 rows).
- **Duplicates:** 36 pairs, grouped and kept in one split.
- **Split:** group-aware, stratified by language × worst verdict, seed 1729 → **train 242, dev 79, test 81** (identity sets 94 / 28 / 31).
- **Splits are frozen once written.** A rerun keeps them, and newly scorable rows go to train. Row 298 was added this way after the misalignment threshold changed from 70 to 40.

### 3.4 Diff labelling → `sop_target`
`python -m eval.label_diffs` (pass `--no-llm` to run the heuristics only).

- **Tokenizer** (`engine/tokens.py`): round-trips exactly on all 826 cells. A bracket pair plus any glued suffix is one token. Whitespace anomalies are visible keys: `␣` space before punctuation, `␣␣` double space, `⁀` word glued after punctuation, `⏎` newline, `^` leading, `␣$` trailing.
- **Alignment:** Levenshtein opcodes over token keys (`eval/align.py`).
- **Labelling:**
  - Heuristics label 428 hunks: `<is>` → AUDIO; whitespace → SOP; join/split; insertions and deletions → AUDIO; pairwise rules (case, fillers, digits, brackets, native change → AUDIO); punctuation.
  - The other 130 go to one GPT call per row (`prompts/labeler_v001.md`, 97 calls, $1.19), which returns SOP / AUDIO / MIXED (+ `sop_text`) and splits the reviewer comment.
- **Totals:** 558 hunks; SOP 323 (including 25 MIXED), AUDIO 235.
- **Targets:**
  - `sop_target` = GT with AUDIO hunks reverted; MIXED hunks use their `sop_text`.
  - `sop_target_clean` = `sop_target` plus the code rules in `normalizer.TARGET_CLEAN_RULES` (whitespace, brackets, `।`, `<is>`). **This is the primary target.**
- **Verification:** `apply_hunks` rebuilds the GT (all-SOP) and the input (all-AUDIO) exactly on 402/402 rows.
- **Outputs:** `data/labeled/{hunks, rows_labeled, comments}.jsonl`.
- **Stats:** `python scripts/hunk_stats.py` → `experiments/hunk_stats.md`, `experiments/spotcheck_25_hunks.md`.

### 3.5 Severity (train only)
`python scripts/learn_severity.py` → `rules/severity.yaml`.

- A category is major if support ≥ 3 and the share of major ≥ 0.5.
- Result: **major** = Double Representation, "SOP not followed" (small numbers as digits). Everything else is minor.
- AUDIO-only rows → `correct`. DRUG_SPELLING never affects the verdict.

### 3.6 Baselines
`python -m eval.baseline` → `experiments/baselines.json`, `experiments/runs/baseline_*`.

| run | SOP-RER | P | R | lenient identity |
|---|---|---|---|---|
| dev, code-only, clean target | 0.143 | 0.882 | 0.208 | 1.000 (strict 0.929) |

### 3.7 Checkpoint (stop and show the owner)
Show: model IDs and cost per dev run (about $1.7–3.7 uncached), rulebook counts and CONFLICTS, the hunk table and 25-hunk spot-check, and the baseline table. Decisions taken at our checkpoint:

- The identity floor applies to the **lenient** rate.
- The primary target is `sop_target_clean`.
- The budget was $50; the cap was removed on 30 Nov 2026 (spend is still tracked).
- "Treat the SOP as the most important text; guardrail heavily."

**Commit.**

---

## 4. Phase 3: engine v1

### 4.1 Few-shots (train only)
`python scripts/build_fewshots.py` writes:

| file | examples |
|---|---|
| `rules/fewshot/gemini.jsonl` | 18 |
| `rules/fewshot/gpt.jsonl` | 24 |
| `rules/fewshot/negatives.jsonl` | 15 (AUDIO, shown as "never do") |

- Up to 3 examples per rule, balanced across languages; context is ±2 tokens.
- An example is skipped if:
  - another hunk is within its window, or the context differs on either side;
  - it is a duplicate review;
  - it is on the curated-out list (`CURATED_OUT`: GT edits that contradict the RT, such as honorific joins, emphatic જ, intonation commas, multi-rule edits);
  - it fails `example_ok`: honorific glue, `" ,"`, double spaces, rules that change more than one token, a join that is not a single space removal, a split that is not space insertion, a case rule that changes letters, lowercasing inside a "disease/syndrome" name;
  - the rule is in `NO_POSITIVES` (COMMA_LIST).
- The Omega 3 example is relabelled as DOUBLE_REP_DRUG_LETTERS.
- Telugu `ah` → `uh` examples go to Gemini.

### 4.2 Prompts

| file | used by | notes |
|---|---|---|
| `prompts/gemini_lang_script_v002.md` | Gemini | shared template with `{{STAGE_NAME}} {{LANG_NAME}} {{RULES}} {{OTHER_RULES}} {{FEWSHOTS}} {{NEGATIVES}} {{HINTS}} {{LANG}} {{TEXT}} {{EXTRA_SCHEMA}}` and a stage-specific "Your focus" section |
| `prompts/gpt_format_heuristics_v003.md` | GPT | same template; also returns `flags` |
| `prompts/sarvam_judge_v001.md` | the judge (Sarvam until 29 Nov 2026, Gemini since) | one yes/no question; placeholders `{{LANG_NAME}} {{TEXT}} {{BEFORE}} {{AFTER}} {{QUESTION}}`; output `{"reason","answer"}`, with the reason first |
| `prompts/sarvam_scan_v001.md` | the judge | lists English words still in Indic script |
| `prompts/gemini_ah_judge_v001.md` | Gemini + GPT (i11/i13) | Telugu reply-position `ah`, the one occurrence marked ⟦ah⟧; output `{"reason","label": yes/hesitation/unsure}`. v002 (with a confidence field) was not better and is unused |

- The template states 5 absolute rules (no audio, never change what was said, one owned rule id per edit, minimal exact `before`, when in doubt don't edit).
- `{{RULES}}` is filled from the rulebook (statement + examples) for the stage's own rules. Telugu adds FILLER_AH_EH to Gemini's rules.
- Every focus bullet cites rule ids in `[...]`.
- `{{HINTS}}` = up to 25 linter findings for the stage's own rules (`engine/linter.py`).
- Output: `{"edits":[{rule_id, before, after, occurrence, confidence, reason}]}`.

### 4.3 Guards
`engine/guards.py::apply_guarded_edits` and `engine/shapes.py::shape_ok`. The order and each family's allowed shape are in `architecture.md`. To check them on train hunks: `python scripts/check_shapes.py`. Of the 18 audio-only hunks we tested, 16 fail every LLM rule shape.

### 4.4 Judge calibration (train only)
`python scripts/calibrate_judge.py`

- It asks the judge the verification question for every correct train edit owned by an LLM stage.
- Our result: only 59–63 of 155 accepted. By family: FILLER_AH_EH (te) 19/24, LOWER_NON_MEDICAL 6/6, NUM_UNDER3_WORDS 3/4, SPOKEN_SIDE_VERBATIM 3/4; AFFIRMATION 1/20 (kept as a veto, so ah → ఆ effectively needs audio).
- Write the chosen families into `config.yaml: judge_veto_rules`.
- Lessons: one question per call (a batched prompt answered only item 0); reason before answer; temperature 0 and no reasoning; show the proposed change; fail closed.

### 4.5 Apply policy (train only)
1. Run the engine on train with advisory off, so every guarded edit is applied: `python -m eval.run_engine --split train --run-id v1_train --opts '{"advisory": false}'`. This is about $5. Our `v1_train` was produced before the advisory channel existed, which is equivalent.
2. Learn the policy: `python scripts/learn_apply_policy.py v1_train` → `rules/apply_policy.yaml`.
   - Per (rule, language): apply iff precision ≥ 0.5 over n ≥ 2 guard-surviving proposals.
   - An edit counts as correct if its `after` is in `sop_target_clean` and its `before` is not, or occurs fewer times.
   - With less evidence, the `DEFAULT_APPLY` family applies: bracket/number/date/spelling formats, NUM_UNDER3_WORDS, DATE_SPOKEN_CASE, CAPS_MONTH, DR_TO_DOCTOR, SUFFIX_JOIN_BRACKET, FILLER_ALLOWED_SET, SPLIT_EXCEPTIONS. Everything else is advisory.
   - `hi` and `en` rows use the gu policy.
   - To update only some rules: `python scripts/learn_apply_policy.py <run> RULE1,RULE2`.
3. Our learned advisory set:
   - **both languages:** CAPS_MEDICAL, FILLER_PUNCT, QUESTION_MARK, COMMA_LIST, SUFFIX_JOIN_ENGLISH, SENTENCE_BOUNDARY, ENGLISH_* / PROPER_NOUN_ENGLISH, TELUGU_U_SUFFIX, AFFIRMATION, FILLER_AH_EH (te), and all constraint rules;
   - **Telugu only:** LOWER_NON_MEDICAL, SUFFIX_JOIN_NATIVE.

### 4.6 Smoke and v1 on dev
- `python scripts/smoke_pipeline.py 3 9 223 228 41 26 395 16 301` runs on train rows only and prints full traces.
- `python -m eval.run_engine --split dev --run-id v1`:

| run | SOP-RER | P | R | F1 | identity strict / lenient |
|---|---|---|---|---|---|
| v1 (dev) | 0.194 | 0.676 | 0.319 | 0.434 | 0.857 / 0.929 |

- `python scripts/check_leakage.py` → OK. **Commit.**

---

## 5. Phase 4: optimisation loop (dev only)

The loop, one change per iteration:

1. Run on dev: `python -m eval.run_engine --split dev --run-id iNN`.
2. Inspect the errors:
   - `python -m eval.diag iNN fp|fn|id`
   - `python -m eval.rule_precision iNN`
   - `experiments/runs/iNN/report.md`
3. Make one change.
4. Compare: `python -m eval.compare <base> iNN`, which prints KEEP or REVERT.
5. Log it in `experiments/LOG.md`.
6. Every 5 iterations, also run on train.
7. Stop after 3 non-improvements in a row, after 20 iterations, (the budget cap that also stopped it was removed on 30 Nov 2026).

Our iterations (rerun them to verify):

| iter | change | result |
|---|---|---|
| i01 | linter hint for misspelt number words / `not` inside numeric `[..]{..}` | kept (SOP-RER 0.194 → 0.204) |
| i02 | stricter CAPS prompt (gpt v002) + CAPS policy re-learned on train | reverted (P −9 pt, identity ↓) |
| i03 | SPLIT_EXCEPTIONS joins `DEFAULT_APPLY` | kept (0.204 → 0.224) |
| i04 | verdict counts advisory detections | reverted (edit metrics =, SOP-verdict acc ↓) |
| i05 | GPT `reasoning_effort: medium` | reverted (worse; exposed the number-value gap) |
| i06 | guard: new `[spoken]{n}` must match the spoken number value | kept as a safety guard (metrics =) |

Stop: 3 non-improvements. Train check (`final_train`): SOP-RER 0.204, P 0.747, R 0.295, so there is no overfitting. **Commit.**

---

## 6. Phase 5: freeze, test, deliverables

1. Make sure the prompts cite rule ids (gemini v002, gpt v003), then rerun dev (`final_dev`): identical to i06.
2. **Freeze.** Write `experiments/FROZEN`: prompt versions, models, and a sha256 of config, rules, prompts, engine and few-shots. **Commit before testing.**
3. **Test, once:** `python -m eval.run_engine --split test --run-id final_test --final`.

| test run | SOP-RER | P | R | F1 | identity lenient | content changes | verdict macro-F1 |
|---|---|---|---|---|---|---|---|
| final_test, all 81 rows | 0.031 | 0.583 | 0.292 | 0.389 | 0.968 | 0 | 0.702 |
| final_test, the 71 rows never seen | 0.058 | 0.625 | 0.303 | 0.408 | 0.963 | 0 | – |

   Code-only on test scores 0.167 / 0.773 / 0.236 / 0.362. The gap comes from Gujarati joins that the RT requires but the test GT mostly skipped. **Do not tune after this.**
4. **Full export:** `python scripts/export_batch1.py` → `outputs/batch1_engine_output.xlsx`, 413 rows, about $5.5 uncached. Columns:
   - `language, 2une_transcripts, engine_transcript, engine_review, engine_verdict, ground_truth, sop_target, reviewer_comment, verdict, edits_json, judge_notes`
   - plus `engine_suggestions, row, split, excluded`
5. Write the README and `rules/OPEN_QUESTIONS.md`.
6. Run `check_leakage` and `check_secrets`, then **commit**.

**Spend** for the whole project: $23.66.

| model | spend |
|---|---|
| GPT | $16.26 |
| Gemini | $7.21 |
| Sarvam | about $0.19 (estimated) |

---

## 7. Extending or re-tuning

- **A new reviewed batch:**
  1. Append the rows; keep the frozen splits, or start a new split with a new seed if you want a fresh test set.
  2. Rerun `eval.dataset` → `eval.label_diffs` → `learn_severity`.
  3. Run train with advisory off, then `learn_apply_policy`.
  4. Re-evaluate.
- **QC answers an open question** (`rules/OPEN_QUESTIONS.md`):
  1. Update the rule in `rules/rulebook.yaml` and the matching shape in `engine/shapes.py`.
  2. If QC makes it mandatory, set `apply: true` in `rules/apply_policy.yaml`.
  3. Bump the prompt version (new file plus `config.yaml`), so the cache doesn't serve old answers.
- **A new rule:**
  1. Add it to `rulebook.yaml` (owner, source, statement, examples) and to `engine/categories.py::RULE_CATEGORY`.
  2. Add a shape to `engine/shapes.py`. Without one, `shape_ok` returns `no_shape_defined` and the edit is rejected.
  3. Optionally add a linter check and a judge question (`engine/stages.py::check_question`).
- **A new language:**
  1. Add the script range in `engine/tokens.py`, `LANG_NAME` in `stages.py`, and the number words in `shapes._INDIC_NUM`.
  2. Add an affirmation word to `shapes.AFFIRM`.
  3. Add few-shots and a policy section.
- **Changing models:** edit `config.yaml → models`, rerun `scripts/smoke_test.py`, recalibrate the judge if Sarvam changes, and re-learn the apply policy.
- **Before every commit:** `python scripts/check_leakage.py && python scripts/check_secrets.py`.

## 7b. Post-freeze additions (dev-only evidence; not in the reported test numbers)
- **Medical-term dictionary** (`rules/medical_terms.yaml`, built by `scripts/build_medical_terms.py`, evaluated by `scripts/eval_medterms.py`).
  - Pipeline step 1b applies it as the source of truth for CAPS_MEDICAL.
  - QC-flagged terms are only suggested.
  - Switch it off with opts `{"medical_dictionary": false}`.
- **Filler lexicon** (`rules/filler_lexicon.json`, maintained with the annotation platform). Pipeline step 1a, `engine/fillers.py`.
  - Edit the JSON to change mappings.
  - Move `PROPOSED` into `fillers.apply_sources` once QC approves.
  - Switch it off with opts `{"filler_lexicon": false}`.
- **Punctuation code rules** (`engine/punctuation.py`, pipeline step 8, after the final normalizer).
  - `filler_comma`: "umm కానీ" → "umm, కానీ". Mode set in `config.yaml -> punctuation`; default `suggest` until QC answers Q2.1.
  - Try a mode without editing config: opts `{"punctuation_modes": {"filler_comma": "apply"}}`.
  - Switch the step off with opts `{"punctuation": false}`.

## 7c. QC sign-off (decision sheet 29 Nov 2026, i10)
The QC leads' answers (Gujarati and Telugu) are the source of truth over older SOP notes. Every rule is in one bucket:
**code rule** (applied), **audio flag** (never applied, `audio_flags` output, own score bucket) or **not an error / undecided** (never edited, not counted).
- **Code rules**, `engine/qc_rules.py`, pipeline step 1c, applied right to left through the guards (owner set `qc_owner`):
  - English word / bracket pair + approved suffix → glued (gu: થી માં ને નો ની નું ના નાં; te: లో కి కు ని ను తో గా ఉ).
  - Gujarati word + થી માં નો ની નું નાં → glued. Gujarati ને / ના after a Gujarati word are mostly the tag "right?"/"and" and the negation "no/not" (train: 52/52 and 32/32 left spaced), so they go to Gemini (SUFFIX_JOIN_NATIVE, judge-vetoed). Owner-approved.
  - Name + honorific and number word + English noun → split (`Dineshભાઈ`, `બેtime`). Dialect forms kept.
  - Telugu `ah`: mid-sentence → `uh` in code; reply position → judge ("yes/okay" → ఆ, else `uh`); `eh` → `uh`. `ah` never stays. Gujarati `ah`/`eh`: untouched.
  - Gujarati "yes": reply-position `ah`/`huh` → `હા` only when the judge says yes (its reason is the justification).
  - List commas between 2+ adjacent dictionary medical terms (drug + drug never split: one name). Clause commas never.
  - `।`/`॥` → `.`; Gujarati transcript ending in a filler → `.`; Mansi's spacing = the existing WS rules.
- **Audio flags** (severity minor): comma after a mid-sentence filler (D1), filler between sentences (D2), filler at start/end (D3; Telugu always flag), LLM list commas the judge calls clause commas (gu: QC B; te: Q3.2 open).
- **Judge**: Gemini (`judge_model: gemini`), same yes/no prompt (no SOP text). Train calibration `scripts/calibrate_judge.py`: 88/126 correct edits accepted (Sarvam ~60/155).
- **Scoring** (`eval/metrics.py`): gold hunks are bucketed `code | llm | audio_flag | not_error`; audio flags and not-errors are excluded from P/R; coverage = fixed, or suggested/flagged at the error (flags ±1 token: they sit on the filler). A secondary target `sop_target_qc` = reviewer target + QC code rules (circular for code rules; confirm with the re-labelling report).
- **Checks**: `python tests/test_qc_rules.py` (all code rules, both languages, positive + negative), `python scripts/check_spoken_safety.py` (413 rows: zero spoken-word changes).
- **Reports**: `python scripts/qc_before_after.py dev:i09_punct_suggest:i10_qc train:final_train:i10_qc_train` → `experiments/qc_before_after.md`; `python scripts/relabel_report.py` → `experiments/relabel_report.md` + `outputs/relabel_report.xlsx` (conflicts + 25-row QC sample).
- **Test split**: not re-run after the QC changes (it is locked); a fresh set of about 100 newly reviewed rows is needed as proof.

## 7d. After the QC sign-off: i11–i13 (30 Nov 2026)
- **Telugu `ah` judge** (`engine/stages.py::ask_ah`): the `ah` in question is marked ⟦ah⟧ (the old question never said which `ah` was meant). Three labels; `config.yaml: ah_judge_vote` models must agree; otherwise the `ah` is kept and returned as an audio flag ("write ఆ if it is a yes/okay reply, uh if it is a hesitation"). Gujarati reply-position `ah`/`huh` is marked the same way for the yes/no judge.
- **More code rules** (`engine/qc_rules.py`, step 1c, each through the guards): DATE_SPOKEN_CASE (spoken side of a date pair: only the month capitalised), NUM_UNDER3_WORDS (`Almost 10 months` → `Almost ten months`, English context only, never after a dose word), BRACKET_PAIR_SPACING (Latin word glued before `[` → space; glued after `}` → suggestion). `BRACKET_PAIR_SPACING` joined the space-insertion shape family in `engine/shapes.py`.
- **Audio flags added:** `, okay` → `. Okay` (SENTENCE_BOUNDARY) and undecided Telugu `ah`.
- **Dictionary:** + General / Local / Spinal Anesthesia, + `antral` (keep lowercase), + 15 suggest-only medical adjectives.
- **Scoring fixes** (`eval/metrics.py`): a suggestion/flag that proposes exactly the reviewer's change now counts as covering it (it used to be dropped); the reference verdict ignores QC "not an error" items.
- **Safety check** compares numbers by value, so `10` → `ten` is not a spoken-word change.
- **Tried and reverted:** gpt v005 clause-comma flags (i12: 93 flags for 2 hits, and 3 fixes lost to GPT variance).
- **Per-rule table:** `python scripts/rule_table.py i13_fixes i13_fixes_train i13` → `experiments/i13_rule_table.md`.
- **Results (i13, train + dev):** 244 SOP errors → 128 fixed, 72 suggested/flagged, 44 missed (82% coverage); 108 false positives, 66 of them required by a QC/SOP rule. The budget cap was removed (spend to date $43.45). Full story: `documents/history.md`.

## 7e. Second engine: engine2 (`gsheet_analysis/`, clean copy in `/home/jovyan/aadi`)

engine2 audits the ground truth (GT) of the 244-row QC sheet and measures how much WER is formatting. Diagrams: `architecture.md` §3. Scores, checks and open issues: `history.md` §8. Its own manual: `/home/jovyan/aadi/HANDOFF.md`. Install and first run: `setup.md` §9.

It shares only `engine/llm.py` and `config.yaml` (models, concurrency) with the Pulse engine. **Run it in a copy**: most scripts overwrite their outputs in place.

### Settings
| where | setting | value |
|---|---|---|
| `engine2/tier_b.py` | `PROMPT_VERSION` | `engine2-tierB-v2` (part of the cache key) |
| `engine2/tier_b.py` | categories | CASE, QUESTION_MARK, LIST_COMMA, BRACKET_FORMAT, JOIN_SUFFIX, SENTENCE_BREAK |
| `engine2/tier_b.py` | apply rule | both models make the identical token-level change, and every guard passes |
| `engine2/tier_b.py` | models | gemini and gpt, same settings as `config.yaml`; Sarvam is not used |
| `engine2/tier_a.py` | rules | 26 (A01–A27, A19 removed) |
| `spoken.py` | spoken projection | the guard for every edit |
| `rule_harness.py`, `gtfix/review_overrides.py`, `gtfix/add_llm_results.py` | `EXCLUDE` | TE-009, TE-103, TE-136, GU-202 (corrupt GT) |

### Rebuild steps (from `sop_engine/gsheet_analysis/`)
| # | Command | Output | Expect |
|---|---|---|---|
| 1 | `python extract_pairs.py` | `pairs.jsonl` | 244 rows (GU 101, TE 143); also needs `trial_data/` |
| 2 | `python diff_classify.py` | `hunks.jsonl`, `summary.json` | |
| 3 | `python rule_harness.py` | `rule_results.json` | |
| 4 | `python merge_reviews.py` | `hunks_labelled.jsonl`, `merged_report.json` | sheet WER 11.65% |
| 5 | `python gtfix/build_inputs.py` | agent inputs | agent outputs are saved in `gtfix/prop_*`, `verdicts_*`; that step is manual |
| 6 | `python gtfix/apply.py` | `candidates.jsonl` | 175 proposals |
| 7 | `python gtfix/apply.py --final` | `gt_fixed.jsonl` | 167 changes, 107 rows |
| 8 | `cp gtfix/gt_fixed.jsonl gtfix/gt_fixed_pre_policy.jsonl` | | only when rebuilding from scratch; **always run step 9 after step 7**, which overwrites the final GT |
| 9 | `python gtfix/policy_30nov.py` | `gt_fixed.jsonl` | 3 reverted, 15 Doctor, 179 total |
| 10 | `python gtfix/review_overrides.py gtfix/review_tab_download.xlsx` | `gt_reviewed.jsonl`, `_wer_review.txt` | 8.42 / 5.40 (240 rows, rules on both, review applied). The xlsx is only in `aadi` |
| 11 | `python gtfix/export_gt_sheet.py` | `gt_sop_corrections.xlsx` | |
| 12 | `python engine2/run.py --out <path>` | results | 488 runs; about $5 uncached |
| 13 | `python engine2/evaluate.py` | WER files in `engine2/out/` | always reads `engine2/out/results.jsonl` |
| 14 | `python engine2/build_excel.py`, `python gtfix/add_llm_results.py gt_sop_corrections_gsheet_download.xlsx` | workbooks | |

### Reproduction check (3 Dec, scratch copy, dummy keys, $0)
- Steps 1–5, 7, 9–11, 13–14 run. `pairs`, `hunks`, `hunks_labelled`, `merged_report`, the GT files and `_wer_review.txt` are byte-identical to the shipped ones.
- Step 12 from cache: **460 of 488 runs complete** with the same final text and the same applied edits; **441 match the saved record in every field**. The other 19 differ in details only (edit explanations, rejected edits or flags). So "reproduced exactly" in `HANDOFF.md` holds for the text, not for every field.
- The other 28 runs changed at Tier A (Doctor rule) and need API calls. With no API they are returned with `errors` filled in and are **not** complete: check `errors` before using the output.
- Step 13 on the shipped files gives **9.01%** for "Engine A(original) vs GT_fixed" instead of 8.83%: old results, new GT. Run step 12 first.

### Must hold for any change
- No edit may change the spoken projection; word and filler identity never change without audio.
- Report WER as raw + lenient, say which lenient definition, and say which sides were formatted.
- 47 of the 244 rows are in the Pulse test split and 49 in dev: engine2 is in-sample on them. Never copy its strings into Pulse prompts or rules.
- Any new prompt text gets a new `PROMPT_VERSION`.

### To do next (in order)
1. QC/owner answers on the engine conflicts (`history.md` §8.9, X1–X6).
2. Add to `.gitignore` before any commit: `sop_engine/gsheet_analysis/docs/` (SOP text) and `sop_engine/data/gsheet/`. Decide on the transcript files in `gsheet_analysis/` too. None of them is ignored today.
3. Owner decision: the report drops Tier B, the spec scales it to 54 h. If scaled, do T1 (Doctor in Tier B) and the acceptance test first; spec in `/home/jovyan/aadi/docs/NEXT_STEPS_packed_llm_spec.md`. **Nothing of it is built.**
4. Spec item T4 edits the shared `engine/llm.py`: re-run `tests/test_qc_rules.py`, `check_spoken_safety.py` and a Pulse dev run afterwards.
5. Keep the SOP PDFs in `aadi/SOP` and `outputs/tierB_packed_handoff.zip` private.

Spend to date, both engines: **$55.54** (engine2: $4.50 prompt v1 + $5.01 prompt v2). With the Pulse LLM Check runs of 8 Dec (§7f) the total is **about $56.94**.

## 7f. Live tracker: the Pulse LLM Check ruleset (`SOP_live_tracker/`, 8 Dec 2026)

The live tracker (FastAPI, built 4 Dec) checks each submitted transcript. Since 8 Dec its default ruleset is the client document `SOP_live_tracker/example_shot_learning_examples/Pulse LLM Check.md`. The rules, the guards, the results and the conflicts with the 29 Nov QC answers are in `SOP_live_tracker/docs/PULSE_CHECK.md` and `history.md` §9. Run the commands below from `SOP_live_tracker/`.

### Settings
| setting | value | where |
|---|---|---|
| ruleset | `SOP_TRACKER_RULESET=pulse_check` (default); `engine` = this engine, unchanged | `.env` / environment |
| LLM role | `SOP_TRACKER_CHECK_MODEL=gemini` (temperature 0, from `sop_engine/config.yaml`) | `.env` / environment |
| prompt | the document + the JSON contract in `llm_check.py`; version `pulse_llm_check_v1_<doc sha256[:10]>` | `service/pulse_check/` |
| `engine_version` | hash of the ruleset name + every `.py`/`.md` in `service/pulse_check/` | `service/runner.py` |
| keys | `IRON_LLM_BASE_URL`, `OPENAI_API_KEY`, `IRON_GEMINI_API_KEY`, `IRON_GEMINI_MODEL`, read from the service env (`SOP_TRACKER_ENV_FILE`), not from `sop_engine/../.env` | `service/settings.py` |

### Rebuild and check, with expected results
1. `python -m pytest -q tests` → **107 passed, 1 skipped** (Example 35 needs the LLM). Free, no network.
2. Code tier on the 39 worked examples → 38/39 exact. This is covered by step 1.
3. Code tier on Batch-1 train+dev (321 rows), filtering rows by `data/splits/{train,dev}.txt` **before** reading any text (never test) → 0 crashes, 0 non-idempotent rows, about 0.5 ms per row.
4. Live LLM, 39 examples, with `SOP_TRACKER_ENV_FILE=../.env` → 39/39 exact, about $0.70. Print variable names only, never values.
5. Live LLM, 40 dev rows → about $0.017 per check. Read through what the LLM added and what the guards rejected.
6. Service smoke test: start `python -m service` on a spare port with a scratch `SOP_TRACKER_DATA_DIR`, then call `POST /v1/check` with `wait_ms` → `status complete`, `tier full`, `llm.status ok`. Grep the log for key patterns.
7. `bash scripts/package.sh` → `../SOP_live_tracker_YYYYMMDD.zip` (83 files on 8 Dec). The script fails if a key-like string is found.

### Must hold for any change
- The document is the authority. Every issue cites its rule id, severity and category, and the 39 worked examples stay green.
- Keep the two copies identical: `example_shot_learning_examples/Pulse LLM Check.md` and `service/pulse_check/Pulse_LLM_Check.md`. A test checks this.
- Check rules are never applied (they are confirm items). An LLM fix must pass every guard in `llm_check.py`: no spoken word changed, the rule's own shape of change, no overlap with a code-tier issue.
- A new word in `lexicon.py` must not break an example. Ambiguous terms go to C7 (confirm), never to an automatic fix.
- Live runs: train/dev rows only. `sop_engine/cache/llm_cache.sqlite` now holds dev transcripts: keep it private and out of zips (`package.sh` excludes it).
- `SOP_live_tracker/docs/history.md` is a copy of this folder's `history.md`. Copy it again before packaging.

### To do next
1. QC confirmation that the document replaces the conflicting 29 Nov answers (`history.md` §9.6).
2. A larger dev review, or a fresh batch, before quoting a precision figure for LLM-added fixes. Debatable calls still pass the guards, for example `irregular Period` and `{CT Scan}`.
3. Not built yet: when the client updates the document, the new version has to be copied in by hand and tested.

## 8. Where everything is recorded
- `experiments/LOG.md`: every decision, finding, iteration and cost, in order.
- `experiments/runs/<run_id>/`:
  - `report.md`: tables, per-category results, the 15 worst rows;
  - `metrics.json`;
  - `outputs.jsonl`: per-row text, edits, suggestions and logs;
  - `summary.json`.
- `rules/CONFLICTS.md`, `rules/OPEN_QUESTIONS.md`: what QC needs to decide.
- `documents/history.md`: the whole story; §8 is engine2, §9 the live tracker and the Pulse LLM Check ruleset.
- Live tracker: `SOP_live_tracker/docs/PULSE_CHECK.md` (ruleset, guards, results), `docs/API.md`, `docs/INSTALL.md`, `service/pulse_check/PLAN.md`.
- engine2: `gsheet_analysis/SOP_engine_report.md`, `gsheet_analysis/engine2/out/`, `gsheet_analysis/gtfix/`, and `/home/jovyan/aadi/HANDOFF.md`.
