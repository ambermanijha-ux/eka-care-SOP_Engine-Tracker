# Installing the SOP live tracker

There are three ways to run it. Pick one. Each runs **one** service process on port 8090 (configurable).

| option | when |
|---|---|
| A. Docker / docker compose | you deploy containers |
| B. systemd | a plain Linux VM |
| C. `scripts/run_background.sh` | a server without root/systemd (how the current test instance runs) |

## Requirements

- Linux, **Python 3.12** (tested with 3.12.13), 2+ CPU cores, ~300 MB RAM plus ~60 MB per code worker process.
- Outbound HTTPS to the **LiteLLM proxy** (`IRON_LLM_BASE_URL`) with keys for `gpt-6.1-sol-litellm` and the
  Gemini model (`IRON_GEMINI_MODEL`). Without them the service still runs, but uses the code rules only
  (`llm_enabled: false`).
- Inbound access to the port from the **platform backend only**. Annotators' browsers should talk to the platform,
  not to this service (see `INTEGRATION.md`).

## 1. Configure

```bash
cp .env.example .env
python3 -c "import secrets; print(secrets.token_hex(24))"   # -> SOP_TRACKER_API_KEY
```

Fill in `.env`:

| variable | required | notes |
|---|---|---|
| `SOP_TRACKER_API_KEY` | yes (production) | shared secret; the platform sends `Authorization: Bearer <key>` |
| `IRON_LLM_BASE_URL`, `OPENAI_API_KEY`, `IRON_GEMINI_API_KEY`, `IRON_GEMINI_MODEL` | for the AI tier | LiteLLM proxy endpoint and keys |
| `SOP_TRACKER_DATA_DIR` | no (default `./data`) | SQLite tracker DB + LLM cache; persistent, private, backed up |
| `SOP_TRACKER_PORT` / `SOP_TRACKER_HOST` | no | default `0.0.0.0:8090` |
| `SOP_TRACKER_FULL_WORKERS` | no (8) | transcripts in the AI tier at the same time |
| `SOP_TRACKER_CODE_PROCS` | no (4) | worker processes for the instant code-rule answer |
| `SOP_TRACKER_DEFAULT_WAIT_MS` | no (1500) | how long `POST /v1/check` waits for the AI result by default |
| `SOP_TRACKER_FULL_TIMEOUT_S` | no (120) | after this a pending AI result is given up for that check |
| `SOP_TRACKER_RULESET` | no (`pulse_check`) | `pulse_check` = client ruleset document (`docs/PULSE_CHECK.md`); `engine` = older Pulse SOP engine |
| `SOP_TRACKER_CHECK_MODEL` | no (`gemini`) | model role (in `sop_engine/config.yaml`) used by the `pulse_check` LLM tier |

All the variables are documented in `.env.example`. Real environment variables override the file.
`SOP_TRACKER_ENV_FILE` can point to one file, or to several separated by commas (for example, keys and settings kept in separate files).

**Never put `.env` in git or in a zip.** `scripts/package.sh` builds a zip without it.

## A. Docker

```bash
docker compose up -d --build          # uses ./.env, data in the named volume sop_tracker_data
docker compose logs -f
curl -s localhost:8090/healthz
```

Without compose:

```bash
docker build -t sop-live-tracker .
docker run -d --name sop-live-tracker --restart unless-stopped -p 8090:8090 \
  --env-file .env -v sop_tracker_data:/data sop-live-tracker
```

> The Dockerfile has not been built on the machine this was developed on (no Docker there).
> Options B and C have been run.

## B. systemd

```bash
sudo useradd -r -m -d /opt/sop_live_tracker sop-tracker
sudo cp -r . /opt/sop_live_tracker && sudo chown -R sop-tracker /opt/sop_live_tracker
cd /opt/sop_live_tracker
sudo -u sop-tracker python3.12 -m venv .venv
sudo -u sop-tracker .venv/bin/pip install -r requirements.txt
sudo mkdir -p /etc/sop-tracker && sudo cp .env /etc/sop-tracker/sop-tracker.env && sudo chmod 600 /etc/sop-tracker/sop-tracker.env
# set SOP_TRACKER_DATA_DIR=/var/lib/sop-tracker in that file, then:
sudo mkdir -p /var/lib/sop-tracker && sudo chown sop-tracker /var/lib/sop-tracker
sudo cp deploy/sop-tracker.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now sop-tracker
journalctl -u sop-tracker -f
```

## C. Background script (no root)

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHON=$PWD/.venv/bin/python SOP_TRACKER_ENV_FILE=$PWD/.env RUN_DIR=$PWD/data/run scripts/run_background.sh
scripts/stop.sh     # same RUN_DIR
```

The script restarts the service if it crashes. It does **not** start it again after a reboot: add it to cron
`@reboot` or use option A or B for that.

## 2. Verify

```bash
python -m pytest -q tests                                   # 16 passed, no network
curl -s localhost:8090/v1/info                              # llm_enabled should be true
BASE=http://localhost:8090 API_KEY=<key> scripts/smoke_test.sh   # real gu + te checks, end to end
```

`smoke_test.sh` prints the time to the first answer, waits for the full (AI) result and submits decisions. It ends with
`smoke test OK`. Open `http://<host>:8090/ui` for the reference review panel (enter the API key when asked).
The interactive API documentation is at `/docs`.

## Updating the engine

The engine lives in its own repository. When its rules or prompts change, re-copy its runtime part and restart:

```bash
scripts/vendor_engine.sh /path/to/eka-care_SOP_Tracker/sop_engine
python -m pytest -q tests && <restart the service>
```

`engine_version` in `/v1/info` changes with every engine (or issue-mapping) change. Cached results from the old
version are then no longer used.
