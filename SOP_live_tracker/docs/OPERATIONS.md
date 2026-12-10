# Operating the SOP live tracker

## How it runs

There is one process (uvicorn + FastAPI) with:
- **code workers** (`SOP_TRACKER_CODE_PROCS` processes) for the instant code-rule answer. With the default
  `pulse_check` ruleset this is about 0.5 ms of CPU per transcript; with `SOP_TRACKER_RULESET=engine` it is about 25–100 ms;
- **full-tier threads** (`SOP_TRACKER_FULL_WORKERS`) that add the LLM. With `pulse_check` this is one guarded Gemini call
  with the ruleset document as the prompt (`docs/PULSE_CHECK.md`); with `engine` it is the engine's LLM stages and judge.
  Each run mostly waits on the LLM proxy. The engine's own client caps simultaneous LLM calls at `MAX_CONCURRENCY`;
- a SQLite database `tracker.sqlite` (checks, decisions, cached results) and `llm_cache.sqlite` (engine LLM
  cache) in `SOP_TRACKER_DATA_DIR`.

Keep it to **one process per data directory**. In-flight runs and waiting checks are held in memory. To
scale, raise `SOP_TRACKER_FULL_WORKERS` (LLM-bound) and `SOP_TRACKER_CODE_PROCS` (CPU-bound). If you ever need
several instances, give each its own data directory and route each chunk to one instance (hash on `chunk_id`).

## Health and monitoring

| check | expect |
|---|---|
| `GET /healthz` | `{"ok": true}`: process alive (Docker HEALTHCHECK uses it) |
| `GET /readyz` | `200` once the engine is loaded (about 5–10 s after start) |
| `GET /v1/info` | `llm_enabled: true`; if false, `llm_note` says why (missing keys, disabled) |
| `GET /v1/stats` | `runner.full_failures` should stay near 0; `in_flight` shows the AI queue |

Logs go to stdout/stderr (Docker/journald), or to `RUN_DIR/service.log` with `run_background.sh`. Secret values are
never logged.

## When something is wrong

| symptom | cause / action |
|---|---|
| `llm_enabled: false` | LLM keys missing in the env file. The service still answers with code rules only |
| many `llm.status: "degraded"` / `"failed"` | LLM proxy errors or rate limits: check the proxy, its keys and quota; lower `SOP_TRACKER_FULL_WORKERS` / `MAX_CONCURRENCY` |
| `llm.status: "timeout"` | AI tier slower than `SOP_TRACKER_FULL_TIMEOUT_S` (default 120 s); check proxy latency. The run still finishes in the background and is cached |
| first answer slow (> 1 s) | CPU saturated: raise `SOP_TRACKER_CODE_PROCS` |
| `401` from the platform | key mismatch between the platform config and `SOP_TRACKER_API_KEY` |

Ruleset-specific signs (`pulse_check`): a full result whose `llm.rejected_by_guards` is often high means the model is
proposing changes the guards refuse. This is safe, because nothing is applied, but look at the reasons in the stored
`result_json` and report them. A changed `engine_version` after an update is expected.

## Data, privacy, backups

- `tracker.sqlite` holds transcripts, annotator ids, decisions and final texts. `llm_cache.sqlite` holds LLM
  prompts and responses, which include transcripts. Treat both as patient data: restrict access, back them up (copy
  the files while the service is stopped, or use `sqlite3 tracker.sqlite ".backup backup.sqlite"` while it is
  running), and apply the project's retention policy. For example, delete old rows:
  `DELETE FROM checks WHERE created_at < strftime('%s','now','-180 days');` (same for `decisions`, `results`).
- Transcripts are sent to the configured LLM proxy (`IRON_LLM_BASE_URL`) and nowhere else.
- Useful queries:
  ```sql
  -- acceptance per rule, last 7 days
  SELECT rule_id, kind, SUM(decision='accepted') acc, SUM(decision='rejected') rej
  FROM decisions WHERE at > strftime('%s','now','-7 days') GROUP BY 1,2 ORDER BY acc+rej DESC;
  -- what was finally submitted for a chunk
  SELECT created_at, annotator_id, tier, verdict, final_text FROM checks WHERE chunk_id='CH-…' ORDER BY created_at;
  ```

## Cost

About **$0.017 per full check** with the default `pulse_check` ruleset (one Gemini call with the ruleset document as
the prompt), **$0.027** with `SOP_TRACKER_RULESET=engine` (GPT + Gemini through the proxy). An unchanged re-submit or a prefetched text costs
nothing extra (cached). `results.result_json` stores `timings.cost_usd` for each full run.

## Updating

- **Engine** (rules, prompts, code): `scripts/vendor_engine.sh <path to sop_engine>`, then run the tests and restart.
  `engine_version` changes, so old cached results are no longer served.
- **Ruleset document** (`pulse_check`): replace `example_shot_learning_examples/Pulse LLM Check.md` and
  `service/pulse_check/Pulse_LLM_Check.md` (same file), run the tests (the worked examples are tests), restart.
- **Service**: replace the files, run `python -m pytest -q tests`, restart. The database schema is created
  automatically and new versions only add to it.
