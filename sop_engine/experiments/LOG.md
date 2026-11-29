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

## Phase 3/4 iterations

| iter | hypothesis | change (file + prompt version) | dev metrics delta | kept/reverted | cost |
|---|---|---|---|---|---|
