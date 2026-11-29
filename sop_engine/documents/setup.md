# Setup and running

## 1. Requirements

- Python **3.12**, tested with 3.12.13.
- Network access to the Iron LiteLLM proxy (used for GPT and Gemini) and to the Sarvam API.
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
| `engine_verdict` | correct / minor / major (from applied fixes only) |
| `engine_edits` | JSON list of every applied change: rule_id, before, after, stage |

Cost and speed: about **$0.022 per row** and about 10 s of model time per row, with 8 rows in parallel. 1,000 rows is about $22 and 20–25 minutes.

Spending stops at `budget_usd` in `config.yaml` (currently 50). The total is tracked in `cache/llm_cache.sqlite`, and calls already in the cache cost nothing. To see the spend:

```bash
python -c "import sqlite3;print(sqlite3.connect('cache/llm_cache.sqlite').execute('select sum(cost_usd) from spend').fetchone())"
```

If the cap is reached, the run raises `BudgetExceeded`. Raise `budget_usd` and rerun; cached rows are free.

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
- `verdict_includes_advisory=False`

## 7. Evaluation commands (only when you have reviewed data)

```bash
python -m eval.run_engine --split dev --run-id my_run     # writes experiments/runs/my_run/report.md
python -m eval.compare final_dev my_run                     # deltas + keep/revert per the keep rule
python -m eval.diag my_run fp                               # list false positives (fp | fn | id)
python -m eval.rule_precision my_run                        # precision per rule (train/dev only)
python scripts/check_leakage.py                             # must print OK before committing
```

## 8. Troubleshooting

| symptom | cause / fix |
|---|---|
| `BudgetExceeded` | raise `budget_usd` in `config.yaml` |
| GPT returns a 400 about `temperature` | keep `params: {reasoning_effort: low}` for GPT; the proxy rejects temperature 0 while reasoning is on |
| all rows `correct`, no edits | check `.env` values and the smoke test; failed calls return no edits (fail-safe) |
| `test split is locked` | intended; only `--final` together with `experiments/FROZEN` may run test |
| wrong language on English-only rows | pass `--lang gu` or `--lang te` explicitly |
