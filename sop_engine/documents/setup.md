# Setup and running

Sections 1–8 cover the Pulse engine. Section 9 covers the second engine, engine2. Section 10 covers the live tracker (`SOP_live_tracker/`) and its default ruleset, the client's Pulse LLM Check document.

## 1. Requirements

- Python **3.12**, tested with 3.12.13.
- Network access to the Iron LiteLLM proxy (used for GPT, Gemini and the judge). The Sarvam API is only needed if `judge_model: sarvam` is set again (the judge until 29 Nov 2026).
- About 50 MB of disk for the cache.

```bash
cd sop_engine
python -m venv .venv && source .venv/bin/activate      # optional
pip install -r requirements.txt
```

`requirements.txt` pins: openai 3.60.0, pandas 3.1.1, openpyxl 3.1.5, rapidfuzz 3.14.6, python-dotenv 1.2.4, PyYAML 6.0.3, pdfplumber 0.11.11, numpy 2.5.5.

## 2. Folder layout expected

```
eka-care_SOP_Tracker/
├── .env                      # secrets (never committed)
├── SOP/                      # Pulse SOP.pdf, Pulse_Annotator_Retraining.pdf (confidential, gitignored)
├── trial_data/               # Batch1_QC_reviews_GU_TE_clean.xlsx (only needed for evaluation)
└── sop_engine/               # this project; run every command from here
    ├── gsheet_analysis/      # engine2 (section 9)
    └── data/gsheet/sheet.xlsx  # QC sheet, engine2 input
SOP_live_tracker/             # live tracker service (section 10), next to sop_engine/
```

Paths are set in `config.yaml → paths`. Change them there if your files live elsewhere.

## 3. The `.env` file (at `eka-care_SOP_Tracker/.env`)

| variable | used for |
|---|---|
| `IRON_LLM_BASE_URL` | LiteLLM proxy base URL (GPT and Gemini) |
| `OPENAI_API_KEY` | key for GPT via the proxy |
| `IRON_GEMINI_API_KEY` | key for Gemini via the proxy |
| `IRON_GEMINI_MODEL` | Gemini model alias (resolves to `vertex_ai/gemini-3.5-flash`) |
| `SARVAM_API_BASE` | Sarvam API base URL |
| `SARVAM_API_KEY` | Sarvam key |
| `MAX_CONCURRENCY` | optional; parallel calls (default 8) |
| `REQUEST_TIMEOUT_S` | optional; per-call timeout (default 180) |

Rules:

- Never print or commit values.
- `.env`, `cache/`, `outputs/`, `SOP/` and `docs_txt/` are gitignored.
- **Not** gitignored yet: `gsheet_analysis/docs/` (SOP text) and `data/gsheet/`. Do not `git add .` until they are.
- Before committing, run `python scripts/check_secrets.py`. It prints only variable names.

## 4. Check the connection (about $0.01)

```bash
python scripts/smoke_test.py        # one call per model → experiments/model_smoke.json
```

## 5. Run the engine on a new batch (the normal use)

The input is any `.xlsx` with a column of annotator transcripts. No ground truth is needed.

```bash
python -m engine.pipeline --in /path/new_batch.xlsx --lang auto
# options:
#   --lang gu|te|auto   auto = from script; English-only rows inherit the previous row's language
#   --col NAME          transcript column (default 2une_transcripts)
#   --out PATH          default outputs/<input name>_engine.xlsx
```

The output workbook is the input plus these columns:

| column | content |
|---|---|
| `engine_lang` | language used |
| `engine_corrected` | corrected transcript (only SOP-certain fixes applied) |
| `engine_review` | reviewer-style comment lines (`Caps - Paralysis`, `flag - X (verify on 1mg/Apollo/Netmeds)`) |
| `engine_suggestions` | violations detected but **not** applied, ending in `(advisory)`, for a human to decide |
| `engine_audio_flags` | "listen here" lines: places where the fix depends on the audio (punctuation around fillers, clause commas, `, okay` boundaries, Telugu `ah` the judges disagree on). Never applied, severity minor |
| `engine_verdict` | correct / minor / major (from applied fixes only) |
| `engine_edits` | JSON list of every applied change: rule_id, before, after, stage |

Cost and speed: about **$0.02–0.03 per row** uncached (the Telugu `ah` second opinion adds a GPT call per reply-position `ah`) and about 10 s of model time per row, with 8 rows in parallel. 1,000 rows is roughly $20–30 and 20–25 minutes.

There is no budget cap (removed on 30 Nov 2026). The total spend is tracked in `cache/llm_cache.sqlite`, and calls already in the cache cost nothing. To see the spend:

```bash
python -c "import sqlite3;print(sqlite3.connect('cache/llm_cache.sqlite').execute('select sum(cost_usd) from spend').fetchone())"
```

Cached rows are free on a rerun.

## 6. Use it from Python

```python
from engine.llm import LLM, load_config
from engine.pipeline import process
cfg = load_config(); llm = LLM(cfg)
out = process("ચાર દિવસ થી તાવ આવે છે.", "gu", llm, cfg)
out["text"], out["review"], out["suggestions"], out["verdict"]
```

Useful `opts` (the third argument to `process`), with defaults:

- `lint_hints=True`
- `judge=True`
- `retry=True`
- `advisory=True`; set it to False to apply every guarded edit, which is less precise
- `verdict_includes_advisory=False` (tested again in i13: worse on train)
- `medical_dictionary=True` (dictionary casing, `rules/medical_terms.yaml`)
- `filler_lexicon=True` (`rules/filler_lexicon.json`)
- `qc_rules=True` (the QC code rules and audio flags, `engine/qc_rules.py`)
- `llm_stages=True`; set it to False for a code-only run with no model calls (used for the QC-updated target and the safety check)

## 7. Evaluation commands (only when you have reviewed data)

```bash
python -m eval.run_engine --split dev --run-id my_run     # writes experiments/runs/my_run/report.md
python -m eval.compare final_dev my_run                     # deltas + keep/revert per the keep rule
python -m eval.diag my_run fp                               # list false positives (fp | fn | id)
python -m eval.rule_precision my_run                        # precision per rule (train/dev only)
python scripts/check_leakage.py                             # must print OK before committing
python tests/test_qc_rules.py                               # unit tests for every QC code rule
python scripts/check_spoken_safety.py                       # code rules change 0 spoken words (413 rows)
python scripts/rule_table.py DEV_RUN TRAIN_RUN NAME         # per-rule fixed / flagged / missed / FP table
```

## 8. Troubleshooting

| symptom | cause / fix |
|---|---|
| GPT returns a 400 about `temperature` | keep `params: {reasoning_effort: low}` for GPT; the proxy rejects temperature 0 while reasoning is on |
| all rows `correct`, no edits | check `.env` values and the smoke test; failed calls return no edits (fail-safe) |
| `test split is locked` | intended; only `--final` together with `experiments/FROZEN` may run test |
| wrong language on English-only rows | pass `--lang gu` or `--lang te` explicitly |
| engine2: `errors` filled in `results.jsonl` | a model call failed (no key, no network); those runs have Tier A output only |
| engine2: WER differs from the report (9.01 vs 8.83) | `results.jsonl` is older than `gt_fixed.jsonl`; run `engine2/run.py` before `evaluate.py` |
| engine2: `extract_pairs.py` FileNotFoundError | it also needs `trial_data/` next to `sop_engine/` |
| tracker: `KeyError: 'IRON_GEMINI_MODEL'` in a script | the engine LLM client reads its own env file; set `llm.env` from the environment as `scripts/batch_check.py` does, or run with `SOP_TRACKER_ENV_FILE=../.env` |
| tracker: `test_document_parsed` fails | the two copies of `Pulse LLM Check.md` differ; copy the client's file over `service/pulse_check/Pulse_LLM_Check.md` |
| tracker: an LLM fix you expected is missing | look at `llm.rejected_by_guards` and the reasons in the full result; the guards drop anything that changes a spoken word or breaks its rule's shape |

## 9. engine2: ground-truth audit and WER (`gsheet_analysis/`)

What it is: `architecture.md` §3. Full rebuild steps: `handoff.md` §7e.

**Work in a copy**, because most scripts overwrite their outputs. The shipped folder keeps the right layout (`SOP/`, `trial_data/`, `sop_engine/` side by side):

```bash
cp -r /home/jovyan/aadi ~/engine2_work && cd ~/engine2_work
cp .env.example .env          # fill in; names only in the example, never commit it
pip install -r sop_engine/requirements.txt
pip install weasyprint markdown    # only for PDFs (needs Noto Gujarati/Telugu fonts)
cd sop_engine/gsheet_analysis
```

`.env` needs `IRON_LLM_BASE_URL`, `OPENAI_API_KEY`, `IRON_GEMINI_API_KEY` and `IRON_GEMINI_MODEL`; no Sarvam. `IRON_GEMINI_MODEL` is part of the cache key, so keep the value from `.env.example`, even for cached runs. `MAX_CONCURRENCY_PER_MODEL` in the example is for the planned packed run; the current code ignores it.

```bash
# free: formatting rules on one line
python -c "import sys; sys.path[:0]=['engine2','.']; from tier_a import run_tier_a; print(run_tier_a('part માં','Gujarati')[0])"
# free: rebuild the rules-only WER table
python gtfix/review_overrides.py gtfix/review_tab_download.xlsx
# rules + LLM; cached rows are free, 28 Doctor runs need the API (about $0.30)
python engine2/run.py --ids GU-002,TE-003 --out engine2/out/smoke.jsonl
python engine2/run.py --out engine2/out/new.jsonl
```

- `run.py` without `--out` **overwrites** `engine2/out/results.jsonl`. `evaluate.py` reads only that file, so to score a new run, back the old one up and let `run.py` write there.
- A full uncached run of 488 took about 16 minutes and $5.
- engine2 reads `pairs.jsonl` only. There is no command yet for a new batch or for the 54 h set (packed runner not built).
- The cache in `aadi` holds only Tier B v2 responses; the project's own `cache/llm_cache.sqlite` has everything.

## 10. Live tracker: the Pulse LLM Check ruleset (`SOP_live_tracker/`)

What it is: `SOP_live_tracker/docs/PULSE_CHECK.md` and `history.md` §9. Install and deployment: `SOP_live_tracker/docs/INSTALL.md`. Run every command from `SOP_live_tracker/`.

```bash
cd ../SOP_live_tracker
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env               # SOP_TRACKER_API_KEY + the four LLM variables; never commit or zip it
python -m pytest -q tests          # 107 passed, 1 skipped; no network
python -m service                  # http://localhost:8090  (/docs, /ui, /v1/info shows "ruleset")
```

Settings for the ruleset (in `.env` or the environment):
- `SOP_TRACKER_RULESET=pulse_check` (default) or `engine` (this engine, unchanged);
- `SOP_TRACKER_CHECK_MODEL=gemini`;
- `SOP_TRACKER_ENV_FILE` points to the env file. For local tests the repo-root file works: `SOP_TRACKER_ENV_FILE=../.env`.

Batch mode on a CSV (the document's §1b). Only rows with Status = Approved are checked:

```bash
python scripts/batch_check.py in.csv out.csv --lang gu            # code tier, free
SOP_TRACKER_ENV_FILE=../.env python scripts/batch_check.py in.csv out.csv --full   # + LLM, ≈ $0.017 per row
```

The output gets QC Review, Issue count, Highest severity and Issue types columns, plus `out.csv.summary.md`.

**One transcript from Python:**

```python
import sys; sys.path[:0] = [".", "sop_engine"]
from service.pulse_check import code_check
r = code_check("Okay. uh running વધારે કરતો હતો.", "gu")
print(r["text"]); print(r["review_text"])
```

**Packaging:** `bash scripts/package.sh` → `../SOP_live_tracker_YYYYMMDD.zip`. Before running it, copy `sop_engine/documents/history.md` to `SOP_live_tracker/docs/history.md`. The zip leaves out `.env`, `data/`, `cache/` and `*.sqlite`.

**Updating the ruleset document:** replace both copies of it, then run the tests. The worked examples are tests. `engine_version` and the prompt version both change, so old cached results are no longer served.

