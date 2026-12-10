# Pulse SOP live tracker

When an annotator submits a transcript on the Pulse platform, this service checks it against the client's
**Pulse LLM Check** ruleset (default since 8 Dec 2026; see `docs/PULSE_CHECK.md`), or, if configured, against the
older Pulse SOP engine. It returns the problems it finds as **issues the annotator accepts or rejects**,
plus a **corrected version**. The service then records what the annotator chose and the final text.

It is a long-running background microservice (HTTP/JSON). The SOP engine, its rule tables and its LLM
connections are loaded once and kept warm, so each request does only the work for that transcript.

```mermaid
sequenceDiagram
    participant A as Annotator (browser)
    participant P as Platform backend
    participant T as SOP live tracker (this service)
    participant L as LLM proxy (GPT / Gemini)
    A->>P: Draft saved
    P-)T: POST /v1/prefetch  (optional, makes Submit instant)
    T-)L: full check runs in the background
    A->>P: Submit
    P->>T: POST /v1/check
    T-->>P: issues (code rules, < 0.5 s) + status pending | complete
    P-->>A: review panel: marks, ✓ / ✕ per issue, final version
    loop while status = pending
        P->>T: GET /v1/checks/{id}?wait_ms=10000
        T-->>P: full result (rules + AI) when ready
    end
    A->>P: Confirm (accepted / rejected per issue)
    P->>T: POST /v1/checks/{id}/decisions
    T-->>P: final_text (stored in the tracker)
```

## What the annotator gets

Each issue has a **kind**:

| kind | meaning | in `corrected_text`? |
|---|---|---|
| `fix` | SOP-certain correction (spacing, joins, capitalisation, number formats, …) | yes |
| `suggestion` | probable SOP problem; the annotator decides | no |
| `listen` | the right answer depends on the audio (filler punctuation, sentence boundary, `ah` vs `ఆ`) | no |
| `flag` | check something (e.g. a drug-name spelling on 1mg/Apollo/Netmeds); no automatic fix | no |

With the Pulse LLM Check ruleset, `fix` = the document's Major/Minor items and `suggestion`/`listen`/`flag` = its
"Please confirm" (Check) items. Each result also has `review_text`: the reply in the document's own format
(`Fix (N)` / `Please confirm (N)` / `Corrected transcript`).

Each issue also has a **severity**: `major`, `minor` or `check`. It has a category, a message and its
position in the annotator's text. When it can be fixed automatically, it also has the replacement text.
Nothing is changed without the annotator: they accept or reject each issue, or "accept all fixes" to take
`corrected_text`. The look to aim for is `preview_docs/Pulse QC Review (offline) (4).html`; a working
reference that reads from the live API is served at **`/ui`** (`web/review_panel.html`).

## Speed

These figures were measured on the deployment server on 4 Dec 2026, with GPT/Gemini through the LiteLLM proxy:

| | time |
|---|---|
| first answer (code rules), one submit | 0.14–0.5 s |
| first answer, 20 submits at the same moment | 0.9 s p50, 1.1 s max |
| full result (rules + AI), 20 at once | 28 s p50, 51 s max |
| re-submit of an already checked text / submit after a draft prefetch | 30–260 ms |
| LLM cost per full check | ≈ $0.027 (engine ruleset); ≈ $0.017 (Pulse LLM Check, one Gemini call) |
| first answer, Pulse LLM Check code tier | 0.5 ms mean, 6.5 ms max of CPU per transcript (321 Batch-1 rows) |

Submitting is never blocked by the AI. If the LLM is slow or unreachable, the code-rule issues stay valid and
`llm.status` says why (`timeout`, `failed`, `degraded`, `disabled`).

## Folder map

| path | what |
|---|---|
| `service/` | the API (`app.py`), engine runner (`runner.py`), engine → issue mapping (`adapter.py`), tracker DB (`store.py`), settings |
| `service/pulse_check/` | the Pulse LLM Check ruleset: the client document, code tier, guarded LLM tier (`docs/PULSE_CHECK.md`) |
| `sop_engine/` | runtime copy of the Pulse SOP engine: code, rules, prompts, config (see `sop_engine/VENDORED.json`) |
| `web/review_panel.html` | reference review UI, served at `/ui` |
| `tests/` | `pytest` tests (no network needed) |
| `scripts/` | `run_background.sh`, `stop.sh`, `smoke_test.sh`, `package.sh`, `vendor_engine.sh`, `batch_check.py` (CSV batch mode) |
| `example_shot_learning_examples/` | the client's ruleset document `Pulse LLM Check.md` |
| `Dockerfile`, `docker-compose.yml`, `deploy/sop-tracker.service` | deployment |
| `.env.example` | every setting, documented |
| `docs/` | `INSTALL.md`, `API.md`, `INTEGRATION.md`, `OPERATIONS.md`, `PULSE_CHECK.md`, `history.md` (project history; copy of `sop_engine/documents/history.md`, paths there are relative to the engine repo) |
| `preview_docs/` | target look (offline QC review page) and a screenshot of the current platform |

## Quick start

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill in SOP_TRACKER_API_KEY and the LLM proxy keys
python -m pytest -q tests       # 108 tests (incl. the ruleset's 39 worked examples), no network
python -m service               # http://localhost:8090  (/docs = OpenAPI, /ui = reference panel)
```

The full guide is in `docs/INSTALL.md`. Wiring it into the platform is covered in `docs/INTEGRATION.md`.

## Scope and limits

- **Languages:** Gujarati (`gu`) and Telugu (`te`), the languages the engine was built and evaluated on. Other
  languages get `supported: false` and no issues.
- **Text only:** the engine never hears the audio. Anything that depends on the audio is a `listen` issue,
  never an automatic fix.
- **Pulse LLM Check quality:** 38/39 of the document's worked examples from the code tier alone, 39/39 with the LLM
  tier; LLM fixes pass code guards (no spoken word changed, the rule's own kind of change only). Details and the
  differences from the older QC decisions are in `docs/PULSE_CHECK.md`.
- **Engine quality (`SOP_TRACKER_RULESET=engine`):** the engine's evaluation is in the engine repository (`sop_engine/documents/README.md`). On
  the dev and train sets it fixes or flags about 81% of SOP errors, and it makes 0 content changes.
- **Patient data:** the tracker database (`data/`) holds transcripts and the LLM proxy receives them. Keep `data/`
  private and back it up. Never zip it (`scripts/package.sh` leaves it out).
