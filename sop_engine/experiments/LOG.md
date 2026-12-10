# Experiment log — Pulse SOP compliance engine

Running total LLM spend is tracked in `cache/llm_cache.sqlite` (table `spend`); budget cap is in `config.yaml`.

## Phase 1: Setup & model discovery (2026-11-29)

- Inputs live at `../trial_data/Batch1_QC_reviews_GU_TE_clean.xlsx` and `../SOP/*.pdf`, not the paths in the brief. Their paths are set in `config.yaml`; no files were moved.
- `pdftotext` is not installed. I used `pdfplumber` instead (text + tables, in `docs_txt/`, gitignored). Indic glyph extraction is lossy (missing conjuncts), so Indic examples in the rulebook were re-typed from the data where needed.
- `.env` variable names: OPENAI_API_KEY, IRON_LLM_BASE_URL, IRON_GEMINI_API_KEY, IRON_GEMINI_MODEL, SARVAM_API_KEY, SARVAM_API_BASE, OPENROUTER_API_KEY, VLLM_API_BASE, VLLM_API_KEY, MAX_CONCURRENCY, REQUEST_TIMEOUT_S, CACHE_DIR, ANTHROPIC_API_KEY (empty). Values were never printed.
- Models (`experiments/model_smoke.json`):

  | role | model | JSON mode | json_schema | smoke latency | max context | setting |
  |---|---|---|---|---|---|---|
  | GPT (format + heuristics, labeler) | `gpt-6.1-sol-litellm` (Iron LiteLLM proxy) | yes | yes | 2.3 s | 922,000 | `reasoning_effort=low`. temp=0 is rejected while reasoning is on, and `none`/`minimal` are unsupported, so low is the lowest available |
  | Gemini (language/script) | `IRON_GEMINI_MODEL` → `vertex_ai/gemini-3.5-flash` | yes | yes | 2.8 s | 1,048,576 | temp 0, `reasoning_effort=low` |
  | Sarvam (judge) | `sarvam-105b` (Sarvam API) | yes | yes | 0.4 s | 128,000 | temp 0 |

  The proxy returns `x-litellm-response-cost`, which is used for GPT/Gemini cost. Sarvam returns no cost header, so its cost is estimated from config prices (0.5/1.5 USD per Mtok, an ESTIMATE).
- Shared client `engine/llm.py`: sqlite cache keyed on sha256(model, prompt_version, params, messages); retries with exponential backoff; semaphore concurrency (MAX_CONCURRENCY=8); hard `budget_usd` check before every uncached call.

## Phase 2: Data, rulebook, labels, splits, baseline

### Data verification
- 413 rows. Verdicts: minor 196, correct 170, major 42, bad_audio 4, not rated 1 ✔.
- Language: wherever a row contains Gujarati/Telugu script, script and row block (1–211 gu / 212–413 te) **agree on 367/367 rows** (asserted). 44 rows are pure English and 2 are **Hindi** (Devanagari, rows 94 and 161, in the gu block); these fall back to the row block.
- Exclusions (11, `data/excluded.jsonl`): bad_audio 4, not rated 1, empty input 1 (row 214, major), minor/major with empty GT 4, GT from another clip 1 (row 219, similarity 21%).
- Problems found that the brief didn't mention:
  - **36 inputs were reviewed twice; the verdicts disagree in 17 of these pairs.** Duplicates are grouped and kept in one split. When the twin of a `correct` copy has a GT, the `correct` copy takes that GT as its target and leaves the identity set (14 rows).
  - `correct` rows with non-empty GT: in 312 and 345 the GT is another clip's text, so it is ignored (target = input). Rows 118, 191 and 239 have real edits, so target = GT and they are not in the identity set.
  - GTs are **partial SOP fixes**: 23/242 train targets still violate deterministic rules (14 double spaces). See CONFLICTS B6. Many `correct` rows also contain SOP violations (B9).
- Split (seed 1729, group-aware, stratified by lang × verdict): train 242 / dev 79 / test 81. Identity set: 94 / 28 / 31. **Test is locked.**
  - Disclosure: before the split was drawn I looked at some rows during data validation (first 110 chars of the pure-English rows, a few full rows). 10 of those rows are now in test: 2, 32, 245, 273, 274, 313, 314, 322, 364, 365. Two test reviewer-comment lines (245, 322) were also printed in a debug listing of unclassified comments. None of this went into prompts, rules or code. The final report gives test metrics with and without these rows.
  - Row 298 was first excluded as "misaligned" (similarity 48%). It is actually a genuine `<is>` replacement, so I lowered the threshold to 40%. Splits were frozen by then, so row 298 joined train and nothing was reshuffled.

### Rulebook
- `rules/rulebook.yaml`: 84 rules (gpt 42, code 19, gemini 17, audio 6). Several GPT rules bundle a family of SOP formats (e.g. OBGY_FORMATS, CAPS_MEDICAL). `rules/CONFLICTS.md` has 13 SOP-vs-RT conflicts, 11 GT-vs-RT conflicts and 3 conflicts inside the SOP.

### Diff labeling
- Tokeniser `engine/tokens.py`: exact round-trip on all 826 cells. Whitespace anomalies are visible tokens.
- 558 hunks: heuristics labelled 428, one cached GPT call per row labelled the other 130 (97 calls, $1.19). `apply_hunks` is verified: all-SOP reproduces GT and all-AUDIO reproduces the input on 402/402 rows.
- SOP 323 (incl. 25 MIXED) vs AUDIO 235. See `experiments/hunk_stats.md` and `experiments/spotcheck_25_hunks.md`.
- Normaliser policy decided from **train** data: Telugu `ah` is split between `uh` (~24) and `ఆ` (~22), so code converts `ah`→`uh` only in Gujarati and leaves Telugu to Gemini. `eh`→`uh` everywhere.

### Severity (`rules/severity.yaml`, train only)
- Major: Double Representation (6 major / 2 minor) and "SOP not followed" (small numbers as digits, 2/1). Everything else is minor (Caps 6/28, filler 3/41, punctuation 0/30, …). A row with only AUDIO issues gets `correct`.

### Baselines (train / dev): see `experiments/baseline_table.md`
- Code-only against the literal `sop_target`: dev SOP-RER 0.022, P 0.53, R 0.13. Against `sop_target_clean` (target plus whitespace/bracket mechanics only): dev SOP-RER 0.143, P 0.88, R 0.21. Every code-only "FP" against the literal target is an SOP fix the GT missed.
- Identity rate (strict, byte-identical) for code-only: train 0.915, dev 0.929 (2/28 dev rows changed, both double spaces). **This is below the 97% floor even though both edits are correct.**

Spend at the end of Phase 2: **$1.21**.

## Checkpoint decisions (user, 2026-11-29)
- The 97% identity floor applies to the **lenient** identity rate; the strict rate is reported alongside.
- Primary target: **sop_target_clean**; the literal sop_target is also reported.
- Budget raised from $20 to **$50**.
- "The SOP is the most important text, guardrail heavily": precision over recall.

## Phase 3: engine v1

Pipeline: `engine/pipeline.py`. Code normalizer → Gemini (language/script) → GPT (formats/heuristics) → guards on every edit → Sarvam verification judge → ≤1 retry → code normalizer again → review_writer → verdict.

**Guards** (`engine/guards.py`, `engine/shapes.py`). Every LLM edit must pass all of these checks or it is dropped:
- schema; rule id valid and owned by the stage; confidence ≥0.6
- `before` is an exact, unambiguous substring on word boundaries, at most 120 characters
- **rule shape**:
  - a case rule changes only case; a join rule only removes a space; native joins use only the listed Gujarati postpositions; honorifics stay separate
  - a punctuation rule changes only punctuation (commas only inserted, `?` only added)
  - a script rule only rewrites an Indic-typed word in Latin letters that *sound the same* (consonant-skeleton transliteration check, so no translation)
  - format rules keep the spoken words and touch brackets
  - number words must have the same value and sit next to English context
  - spelling rules only respell inside their own bracket side
  - constraint rules (keep dialect, keep repeats, …) and DRUG_SPELLING can never edit; DRUG_SPELLING is a flag only
- no lower-casing of a sentence start
- **content preservation** over the whole text: Indic skeleton, number values, `<is>`
- a whole-text check after all stages

**Judge: Sarvam does not go through the LiteLLM endpoint**, so to respect "SOP only to LiteLLM" it never receives SOP or rulebook text. It answers one factual yes/no check per risky edit, written by code (e.g. "is the `ah` here a hesitation rather than a 'yes' reply?"). It fails closed: no answer means reject. It also scans for English words still written in Indic script, which feeds the ≤1 retry.
- Calibration on train gold edits (`scripts/calibrate_judge.py`): a batched multi-edit judge prompt answered only the first item and made logic errors. One question per call was much better (6/8 on a probe; with reasoning on, 5/8). On 155 correct train edits the judge accepted only 59–63. A blanket veto would destroy correct fixes, so the veto is limited to semantic, risky families where it was reasonable (`judge_veto_rules` in config: AFFIRMATION, Telugu FILLER_AH_EH (19/24), LOWER_NON_MEDICAL (6/6), NUM_UNDER3_WORDS, SPOKEN_SIDE_VERBATIM, BRAND_FORMAT).

**Few-shots** (`scripts/build_fewshots.py`): train only. They are filtered so each example applies exactly one rule, and curated against the Retraining doc (honorific joins, intonation commas and multi-rule GT edits are dropped; the Omega 3 example is relabelled DRUG_LETTERS). There are also 15 train AUDIO examples shown as "never do".

**Advisory channel** (`scripts/learn_apply_policy.py` → `rules/apply_policy.yaml`, learned from a full *train* run `v1_train`, $5.06):
- Reviewers enforce several Retraining rules only rarely: on train, missing commas after mid-sentence fillers were fixed 32% of the time and English word + Gujarati suffix splits 29%. Telugu `ah` became uh 21 times, ఆ 13 times and was kept 5 times.
- Applying such rules made v1 (all rules applied) SOP-RER −0.19, P 0.36, identity 0.57.
- Per (rule, language), an LLM rule may change the text only if its train precision is ≥0.5 (n≥2). With less evidence, the mechanical bracket/number/spelling families apply and everything else is advisory.
- Advisory edits pass all guards but are **not applied**. They are returned as `suggestions` ("… (advisory)").
- Advisory now: CAPS_MEDICAL, FILLER_PUNCT, QUESTION_MARK, COMMA_LIST and SUFFIX_JOIN_ENGLISH (both languages), plus Telugu FILLER_AH_EH and ENGLISH_WORD_LATIN_SCRIPT.

**v1 on dev** (primary target clean; `experiments/runs/v1/report.md`). The first two rows are design runs on dev before the v1 freeze.

| run | SOP-RER | P | R | F1 | identity strict / lenient | content changes | verdict acc | cost/row |
|---|---|---|---|---|---|---|---|---|
| code-only baseline | 0.143 | 0.882 | 0.208 | 0.337 | 0.929 / 1.000 | 0 | 0.608 | 0 |
| all rules applied (design run) | −0.194 | 0.356 | 0.500 | 0.416 | 0.500 / 0.571 | 0 | 0.595 | 0.022 |
| + advisory policy (design run) | 0.173 | 0.657 | 0.319 | 0.430 | 0.821 / 0.893 | 0 | 0.608 | 0.022 |
| **v1** (+ native join = listed postpositions only) | **0.194** | **0.676** | **0.319** | **0.434** | 0.857 / **0.929** | 0 | 0.620 | 0.022 |

The literal target for v1: SOP-RER 0.075, P 0.50, R 0.25.
- The remaining v1 false positives are mostly fixes the Retraining doc requires but the GT skipped: `[ninty six]` → `[ninety six]` (the RT's own example), `[B P]{BP} ના` → `{BP}ના`, the Disperzyme CD pair. The two lenient-identity misses are of this kind (one each for SPOKEN_SIDE_VERBATIM and LOWER_NON_MEDICAL).
- With 28 dev identity rows, ≥97% means **zero** changed rows.

Spend at the end of Phase 3: about $8.7.

## Phase 4 iterations

Keep rule (`eval/compare.py`): SOP-RER or edit-F1 improves, precision drops ≤1 pt, lenient identity ≥ min(0.97, previous), content changes do not increase. Base = v1 (dev). One change per iteration. All decisions on dev; rule-policy evidence only from train runs.

| iter | hypothesis | change (file + prompt version) | dev metrics delta | kept/reverted | cost |
|---|---|---|---|---|---|
| i01 | GPT misses the RT respelling of number words on the spoken side (`not`→`nought`, `ninty`) | `engine/linter.py`: linter hint for misspelt English number words / `not` inside a numeric `[..]{..}` (fed to GPT as a hint) | SOP-RER 0.194→0.204, P 0.676→0.686, R 0.319→0.333, F1 0.434→0.449, id-lenient 0.929 (=) | **kept** | $0.25 |
| i02 | GPT over-capitalises generic nouns (train FPs: Test, Injection, Vaccine, Defect); stricter CAPS guidance raises precision enough to apply CAPS | `prompts/gpt_format_heuristics_v002.md` + CAPS_MEDICAL policy re-learned on train (`i02_train`: gu 0.45→0.61 → apply; te 0.25→0.38 → advisory) | SOP-RER 0.204→0.184, P 0.686→0.596, R +0.056, F1 +0.022, id-lenient 0.929→0.857 | **reverted** (precision −9 pt, identity ↓) | $3.99 (incl. train run) |
| (i03a) | CAPS edits that also pass a Sarvam "specific named medical entity?" check are precise enough to apply | train-only offline analysis of the v1_train CAPS edits (no dev run) | train precision with judge filter: gu 0.54 (3 identity-row hits), te 0.21 | not pursued (same failure mode as i02) | $0.01 |
| i03 | SPLIT_EXCEPTIONS (RT example `બેtime`→`બે time`; shape-certain: only a space inserted) is wrongly advisory because train had n=1 | `rules/apply_policy.yaml` + `scripts/learn_apply_policy.py`: SPLIT_EXCEPTIONS joins the mechanical apply-by-default family | SOP-RER 0.204→0.224, P 0.686→0.694, R 0.333→0.347, F1 0.449→0.463, id-lenient 0.929 (=) | **kept** | $0.01 |
| i04 | the verdict should count advisory detections (they are real violations reviewers often flag) | `engine/pipeline.py` opt `verdict_includes_advisory` | edit metrics =; verdict acc (SOP) 0.633→0.608, macro-F1 0.616→0.625; reviewer-verdict acc 0.494→0.557 | **reverted** (keep rule needs an edit-metric gain; noted as a trade-off for the user) | $0 |
| i05 | more GPT reasoning (`reasoning_effort` low→medium) finds more format violations | `config.yaml` gpt params | SOP-RER 0.224→0.194, P −2.8 pt, R −1.4 pt; 1 content-change flag (new `[બે]{2}` dose pairs) | **reverted** | $1.00 |
| i06 | i05 showed that a new `[spoken]{digits}` pair's value was never checked against the spoken number words | `engine/shapes.py`: `new_pairs_values_ok` (en/gu/te number words; unknown values are not blocked) | identical to i03 (safety-only) | **kept as a safety guard** (no metric effect; deviation from the keep rule, documented) | $0 |

**Stop**: 3 consecutive iterations without improvement (i04, i05, i06).

**Train check (every 5 iterations; final config, `final_train`)**: SOP-RER 0.204, P 0.747, R 0.295, F1 0.423, id-lenient 0.926, content changes 0. Code-only on train: 0.122 / 0.814 / 0.159 / 0.266. Dev (0.224 / 0.694 / 0.347 / 0.463) and train agree, so there is no sign of dev overfitting.

**Recall lost to guards on dev (i01 analysis)**: of 21 guard rejections, 0 were correct edits. The judge vetoed nothing correct on dev. Recall is lost to the advisory channel (CAPS 8/20 correct, Telugu ah→uh 6/14) and to edits that need audio.

**Remaining dev FPs (i03/i06)**: 11. Ten are fixes the RT requires that the GT skipped (bracket-suffix joins ×5, `ninty`→`ninety`, Disperzyme CD pair, `વર્ષ થી` join, code `ah`→`uh`, code sentence-start cap). One is debatable (`Falx`→`falx`). The lenient identity floor (97% of 28 dev rows means 0 changed rows) is missed by exactly the `ninety` and `Falx` rows; reaching it would require suppressing an RT example.

Spend at the end of Phase 4: **$14.60**.

## Phase 5: freeze, test, deliverables
- Before freezing, the Gemini and GPT prompts' "focus" bullets now cite their rulebook ids (brief: "every prompt rule must cite a rule_id"). The new versions are gemini v002 and gpt v003. Dev metrics are identical to i06 (`final_dev`), $1.76.
- Frozen in `experiments/FROZEN` (prompt versions, models, sha256 of config, rules, prompts, engine, few-shots) and committed before the test run.
- **Test, run once** (`final_test`, $1.77): clean target SOP-RER 0.031, P 0.583, R 0.292, F1 0.389, identity 0.839 / 0.968, content changes 0, verdict macro-F1 0.702.
  - Same split, code-only: 0.167 / 0.773 / 0.236 / 0.362.
  - The 71 never-seen rows: 0.058 / 0.625 / 0.303 / 0.408.
  - The drop against dev is in Gujarati: SOP-RER −0.119. Test reviewers mostly did not make the RT-mandated native-postposition joins (2/7 matched) or bracket-suffix joins (0/4). See CONFLICTS B5 and OPEN_QUESTIONS §6.
  - No tuning after the test run.
- All 413 rows → `outputs/batch1_engine_output.xlsx` (not committed; outputs/ is gitignored), $5.53. The train rows ran fresh under the frozen prompt versions. Engine verdicts: correct 309, minor 84, major 19, empty 1.
- README.md and rules/OPEN_QUESTIONS.md written.
- **Total spend: $23.66 of the $50 budget** (GPT $16.26, Gemini $7.21, Sarvam about $0.19 estimated).

## Post-freeze work (after the test run; not reflected in the reported test numbers)

| iter | hypothesis | change | dev metrics delta (vs final_dev) | decision | cost |
|---|---|---|---|---|---|
| i07 | A medical-term dictionary makes CAPS_MEDICAL precise enough to apply (GPT CAPS train precision was only 0.45 gu / 0.25 te) | `rules/medical_terms.yaml` (1,398 capitalise / 358 keep-lowercase; sources RT > SOP > train > GPT vocabulary; built by `scripts/build_medical_terms.py`), `engine/medterms.py` (longest match, never inside brackets, never lower-cases), pipeline step 1b (option B: the dictionary is CAPS_MEDICAL's source of truth; edits are applied through the guards after the code normalizer; the 8 QC-flagged terms and GPT's own CAPS ideas stay advisory) | SOP-RER 0.224→0.255, P 0.694→0.674, R 0.347→0.403, F1 0.463→0.504, review F1 0.338→0.371, Caps tp 1→5; id-lenient 0.929→0.857 | **fails the keep rule** (P −2 pt, identity ↓). **Kept by user decision (option B).** Of the 3 new FPs: `depression`→`Depression` is a scoring artefact (the GT also inserted a comma), `steroid`→`Steroid` is an RT example on a row passed as correct, and `opacity`→`Opacity` is debatable (a single train-sourced word). Switch off with opts `{"medical_dictionary": false}` | $0.13 build + $0.12 dev |

Offline dictionary evaluation (`scripts/eval_medterms.py`): train CAPS precision gu 0.93 (13/14), te 0.50 (9/18), recall 21/38 gold CAPS hunks. Most te "errors" are RT-mandated terms the GT left lowercase (Tumor, Heart Rate, Neurologist, Vitamin D). Dev: precision 6/8, recall 5/13. Dictionary lower-casing was unreliable (precision 0.21–0.50: words inside named terms such as Upper GI, Abductor), so it is left off.
| i08 | The user's filler lexicon (`rules/filler_lexicon.json`, the list annotators see on the platform) should drive filler handling | `engine/fillers.py` + pipeline step 1a. Unconditional SOP/QC_SHEET variant mappings (um/uhm→umm, hm/mm→hmm, mhm/umhmm→umhm, ahh/uhh→uh) are applied in code. PROPOSED and conditional ones (eh→uh, hmmm+/ummm+, Indic-script sounds, हम, అ) are suggested only. `ah` stays with FILLER_AH_EH until QC Q1.1. SOP exam-sound elongations collapse (aaaa→aa, ohhh→oh, ఆఆఆ→ఆ). Safety: `mm`/`hm` after a number or number word, or before Hg, is a unit and never mapped (code, guards and linter); uhuh never collapses; nothing inside brackets. The normalizer's eh→uh is now off (`eh_to_uh: False`) because the lexicon marks it PROPOSED. LLM FILLER_ALLOWED_SET edits must follow the lexicon map. | identical to i07 on dev (dev has no lexicon variants). Train+dev: 0 applied, 5 suggestions (eh ×4, అ ×1) | **kept** (lexicon is the SOP source of truth; no metric effect on Batch 1; protects future batches) | $0 |

Filler evidence from train (for QC): Telugu `ah` → uh 21, ఆ 13, kept 6. Telugu `eh` → uh 2, kept 2. `umm` → `hmm` 12 times: that is which filler was *said*, so it is AUDIO and out of scope. None of the QC_SHEET variants (um, hm, mm, mhm, ahh, uhh) occur in Batch-1 train.
| i09 | Comma after a filler that runs straight into a word (RT p1, FILLER_PUNCT) is mechanical, so code can do it more consistently than GPT (GPT FILLER_PUNCT train precision 0.11 te / 0.00 gu, almost all of them this same comma) | `engine/punctuation.py` + pipeline step 8 (runs on the final text, so LLM inputs and cache are unchanged). Canonical fillers only (`ah` pending Q1.1); never inside brackets/tags; next token must be a word or `[..]{..}`; in "hmm hmm X" only the last filler; applied edits go through the guards (FILLER_PUNCT shape). Mode in `config.yaml -> punctuation.filler_comma` (apply / suggest / off), default **suggest** pending QC Q2.1. When on, GPT's comma-after-filler suggestions are dropped as duplicates; GPT keeps the sentence-boundary cases (", hmm X" → ". hmm. X"). | suggest: identical to i08 (19 suggestions on dev). apply (`i09_punct_apply`): SOP-RER 0.255→0.102, P 0.674→0.467, R 0.403→0.389, F1 0.504→0.424, id-lenient 0.857→0.786, review F1 0.371→0.390. 19 commas in 12 rows, only 1 in the reviewer target | **kept as suggest**. Apply fails the keep rule only because Batch-1 reviewers rarely enforce the RT rule. Train: mid-sentence filler with no comma kept 14/16, dev 10/12. Flip to apply if QC answers Q2.1 "always" (then re-baseline on a QC-reviewed batch) | $0 |

Punctuation evidence (train, for QC): no other punctuation rule has a code-safe pattern. Tag-question words are already marked `?` by annotators where reviewers want it (Telugu yes/no `-ా` endings kept `.` 14/14). Every transcript already ends with punctuation. Commas in lists and question marks on statement-shaped questions need meaning, so they stay with GPT as advisory (QUESTION_MARK, COMMA_LIST, SENTENCE_BOUNDARY).

## QC sign-off (decision sheet answered 29 Nov 2026 by the Gujarati and Telugu QC leads), i10

Global aim (owner): every SOP error is either fixed or flagged. Headline metric = **coverage** (fixed, or suggested / flagged at the error), with a false-alarm count. QC answers override older SOP notes.

| iter | change | result | decision | cost |
|---|---|---|---|---|
| i10 | `engine/qc_rules.py` (pipeline step 1c): code rules for approved suffix/bracket/postposition joins (gu ને/ના only after an English word or bracket: native ને/ના were 52/52 and 32/32 the tag/"and" or the negation in train; owner-approved), honorific + number-word splits, dictionary list commas (drug+drug never), Telugu `ah` (mid-sentence → uh; reply position → Gemini judge ఆ/uh, plus the other reading as a suggestion), Telugu `eh` → uh, Gujarati `ah`/`eh` untouched, Gujarati reply-position "yes" → હા only when the judge confirms (else flagged), `।`/`॥` → `.`, Gujarati final filler `.`. Audio flags (severity minor) for filler punctuation (D1–D3) and judge-rejected list commas. Undecided joins (એ જ, X માટે) and વાળો-family suffixes: suggestions only. Gemini replaces Sarvam as the judge (train calibration 88/126 vs Sarvam ~60/155; the native-join question was fixed to ask about the glued pair). Rulebook updated to the QC answers; prompts gemini v003, gpt v004. Scoring: QC buckets (code / llm / audio_flag / not_error), coverage, secondary QC-updated target. Tests `tests/test_qc_rules.py` (10 groups pass) and `scripts/check_spoken_safety.py` (413 rows, 0 spoken-word changes). | see `experiments/qc_before_after.md`. Dev, reviewer target: fix rate 43.1% → 58.6%, coverage 77.6% → 81.0%, precision 0.641 → 0.531, audio flags covered 5/7. Train, reviewer target: fix rate 33.9% → 55.9%, coverage 78.5% → 78.0%, precision 0.741 → 0.520. QC-updated target: dev fix 41.9% → 68.9%, coverage 82.4% → 86.5%, P 0.795 → 0.797; train fix 29.6% → 65.0%, coverage 80.8% → 83.8% | **kept** (QC sign-off). Precision vs Batch-1 reviewers falls because reviewers skipped QC-mandated rules (re-labelling report: 64 conflicting rows in train+dev). Train has 1 content change: the judge chose ఆ ("yes") for 4 Telugu `ah` the reviewer wrote as `uh` (each now carries the `uh` alternative as a suggestion) | $8.91 (incl. calibration $0.33) |

- Audio flags are noisy by design (listen-check list): train 36/126 sit at a reviewer change.
- The test split was **not** re-run after the QC changes (locked); the reported test numbers remain the frozen Phase-5 ones. A fresh set of about 100 newly reviewed rows is needed as proof.
- Total spend: **$32.85 of $50**.

## i11 (30 Nov 2026): Telugu ah judge + Telugu CAPS_MEDICAL
- Telugu reply-position `ah`: new three-way judge `prompts/gemini_ah_judge_v001.md` (AFFIRMATION_NOT_FILLER / FILLER_AH_EH). The judge now sees the one marked ⟦ah⟧ (the old yes/no question never said which `ah`). yes -> ఆ, hesitation -> uh, unsure -> left as typed + audio flag. Gujarati `ah`/`huh` yes-check also marks the occurrence. Offline on train candidates: 24 right / 14 wrong / 2 unsure (old: 24 / 16). A v002 with a confidence field did not help (the judge said "high" almost always).
- Text-only ceiling: reviewer labels on train are inconsistent (e.g. `uh` right before అవును after a question), so judge accuracy stays about 63%.
- Dictionary: + General / Local / Spinal Anesthesia (procedure), + antral (keep lowercase, RT example).
- New audio flag SENTENCE_BOUNDARY: `, okay` -> `. Okay` (flag only; 3/11 train reviewers made it).
- Per-rule (train+dev vs reviewer): FP 126 -> 119, missed 52 -> 48, fixed 138 -> 135, coverage 79% -> 80%. Dev P 0.531 -> 0.542, train P 0.520 -> 0.528. Tables: experiments/i10_rule_table.md, experiments/i11_rule_table.md.

## i12 (30 Nov 2026): filler-punctuation coverage + clause commas
- Scoring bug fixed (eval/metrics.py, scripts/rule_table.py): a suggestion/flag that proposed exactly the reviewer's change was dropped, because its hunk key was in the excluded (audio-flag) set. Flags are now measured against the engine output's own hunks. Audio-flag coverage was under-reported: Telugu FILLER_PUNCT 13/34 -> 32/34 flagged (+1 fixed); dev audio flags 5/7 -> 7/7, train 8/28 -> 26/28. P/R unchanged.
- Clause commas (COMMA_LIST, audio-owned): GPT prompt v005 proposes clause commas marked `clause: true` -> audio flag, never applied. Result: gu COMMA_LIST 0/4 -> 2/4 covered, te 2/10 unchanged; +93 flags (2 at a comma error); GPT run-to-run variance lost 3 SPOKEN_SIDE_VERBATIM fixes. **Reverted** to gpt v004 (code path kept, dormant). Spend $4.28.

## i13 (30 Nov 2026): remaining engine work (budget cap removed by the owner)
- Code rules for RT examples GPT kept missing (`engine/qc_rules.py`, step 1c, through the guards):
  - DATE_SPOKEN_CASE: the spoken side of a date pair keeps only the month capitalised.
  - NUM_UNDER3_WORDS: a 1-2 digit duration/count between English words becomes English words.
  - BRACKET_PAIR_SPACING: a Latin word glued before `[` gets a space; glued after `}` is a suggestion.
  - Tests added; the safety check now compares numbers by value (0 spoken-word changes, 413 rows).
- Medical adjectives (cardiac, neurological, …): suggest-only dictionary terms (`needs_qc`); reviewers capitalised 5 of 7 in train.
- Telugu reply-position `ah`: Gemini and GPT must agree (`ah_judge_vote`), else kept + flagged. Train offline: Gemini alone 26 right / 14 wrong; agreement 16 / 5 (19 flagged).
- Reference verdict excludes QC not-error items (Gujarati ah/eh). Verdict variants with suggestions/flags were tested offline and were worse on train, so the verdict stays "applied edits only".
- New QC questions: `rules/OPEN_QUESTIONS.md` §8.
- Results (vs i11, today's scorer):
  - Train+dev per-rule: FP 119 -> 108, missed 47 -> 44, fixed 135 -> 128, coverage 81% -> 82%.
  - Train: P 0.528 -> 0.547, R 0.554 -> 0.532, coverage 80.6% -> 82.3%, identity (lenient) 0.883 -> 0.894.
  - Dev: P 0.542 -> 0.527, R 0.552 -> 0.500, coverage 81.0% (=).
  - The recall loss is the Telugu `ah` agreement rule; set `ah_judge_vote: [gemini]` to undo it.
  - Spend $4.62 (total $43.45, no cap).

## Test split, post-freeze run (30 Nov 2026, owner request)
- `i13_test_postfreeze` (81 rows, $0.02). **Not clean proof**: the engine changed after the freeze and the split was seen; nothing was tuned on it. Report: `experiments/test_postfreeze_report.md`, per-rule table `experiments/i13_test_rule_table.md`.
- vs `final_test`, both scored with today's scorer:
  - fix rate 34.6% -> 57.7%, coverage 80.8% -> 88.5%, F1 0.424 -> 0.526, verdict macro-F1 0.664 -> 0.792
  - P 0.545 -> 0.484, identity (lenient) 0.968 -> 0.806, content changes 0
- Gujarati 20/20 errors fixed; 20 of its 22 FPs are QC-required joins and caps.
- Also: the 413-row export was regenerated with the i13 engine (`outputs/batch1_engine_output.xlsx`; the old one is kept as `..._frozen_phase5.xlsx`), $2.55. Total spend $46.02.
