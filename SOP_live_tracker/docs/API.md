# API reference (v1)

Base URL: `http://<host>:8090`. JSON in and out, UTF-8. The interactive OpenAPI page is at `/docs`.

**Auth:** every `/v1/*` endpoint except `/v1/info` needs `Authorization: Bearer <SOP_TRACKER_API_KEY>`
(or `X-API-Key: <key>`). A missing or wrong key returns `401`.

| method | path | purpose |
|---|---|---|
| POST | `/v1/check` | check a submitted transcript (creates a *check*) |
| GET | `/v1/checks/{check_id}?wait_ms=` | the latest result of a check; long-polls while the AI tier runs |
| POST | `/v1/checks/{check_id}/decisions` | store the annotator's accept/reject choices; returns the final text |
| POST | `/v1/prefetch` | start the AI tier early (e.g. on "Draft saved"); nothing is stored |
| GET | `/v1/checks?chunk_id=&limit=` | list checks (newest first) |
| GET | `/v1/stats?since_hours=168` | acceptance per rule, check counts, runner state |
| GET | `/v1/info` | engine version, languages, whether the AI tier is on (no auth) |
| GET | `/healthz`, `/readyz` | liveness / readiness (no auth) |
| GET | `/ui` | reference review panel (no auth for the page; it asks for the key) |

---

## POST /v1/check

Request:

```json
{
  "text": "uh patient નો report normal છે . પછી sugar check કરાવ્યું, huh બસ. Rameshભાઈ એ  medicine લીધી.",
  "chunk_id": "CH-0006AD78703006811D1DB7F82B64DD73",
  "language": "auto",
  "annotator_id": "rohit",
  "round": "rework_1",
  "domain": "medical",
  "wait_ms": 1500
}
```

| field | | |
|---|---|---|
| `text` | required | the transcript exactly as the annotator submitted it (≤ 20 000 chars, else `413`) |
| `language` | optional | `gu`, `te` or `auto` (default; detected from the script, English-only text counts as `gu`) |
| `chunk_id`, `annotator_id`, `round`, `domain` | optional | stored with the check for tracking |
| `wait_ms` | optional | how long to wait for the AI result before answering with the code-rule result. Default `SOP_TRACKER_DEFAULT_WAIT_MS` (1500), max 30 000. Use `0` for the fastest possible first answer |

Response `200` (real output, shortened to 2 of the 8 issues):

```json
{
  "check_id": "chk_57429c7acc5240da8b3f",
  "chunk_id": "CH-0006AD78703006811D1DB7F82B64DD73",
  "status": "complete",
  "language": "gu",
  "language_detected": true,
  "supported": true,
  "tier": "full",
  "engine_version": "1e4529dd8e36",
  "original_text": "uh patient નો report normal છે . પછી sugar check કરાવ્યું, huh બસ. Rameshભાઈ એ  medicine લીધી.",
  "corrected_text": "uh patientનો report normal છે. પછી Sugar check કરાવ્યું, huh બસ. Ramesh ભાઈ એ medicine લીધી.",
  "verdict": "minor",
  "counts": {"total": 8, "fix": 5, "suggestion": 1, "listen": 2, "minor": 6, "check": 2},
  "llm": {"status": "ok"},
  "timings": {"full_s": 19.12, "llm_s": 18.63, "cost_usd": 0.02736},
  "issues": [
    {
      "id": "8fdecb81926e", "kind": "fix", "severity": "minor", "sv": "m",
      "category": "Combined word", "rule_id": "SUFFIX_JOIN_ENGLISH",
      "message": "suffix/postposition is written glued (QC A5/A6/B)",
      "start": 10, "end": 11, "replacement": "", "original": " ",
      "highlight_start": 3, "highlight_end": 13,
      "before_text": "patient નો", "after_text": "patientનો",
      "source": "code",
      "rule_text": "An approved suffix after an English word is always glued (no space). Gujarati: થી માં ને નો ની નું ના નાં …"
    },
    {
      "id": "4389a9c25732", "kind": "suggestion", "severity": "minor", "sv": "m",
      "category": "Filler error", "rule_id": "AFFIRMATION_NOT_FILLER",
      "message": "The word 'huh' in 'huh બસ' clearly means 'yes' (હા) in this context, which is an affirmation and not a filler.",
      "start": 59, "end": 63, "replacement": "હા ", "original": "huh ",
      "highlight_start": 48, "highlight_end": 66,
      "before_text": " કરાવ્યું, huh બસ.", "after_text": " કરાવ્યું, હા બસ.",
      "source": "llm",
      "rule_text": "A 'yes' is a word, not a filler: Gujarati 'yes' is always હા (never huh/ah), Telugu 'yes'/'okay' is ఆ."
    }
  ]
}
```

While the AI tier is still running, the response is the code-rule result with `"status": "pending"`,
`"tier": "code"`, `"llm": {"status": "pending"}` and `"poll_after_ms": 1500`. Poll `GET /v1/checks/{id}`.

### Result fields

| field | meaning |
|---|---|
| `status` | `complete` (final) or `pending` (AI tier still running: poll) |
| `tier` | `code` = deterministic rules only; `full` = rules + AI (`pulse_check`: one guarded LLM call; `engine`: AI stages + judge) |
| `llm.status` | `ok`, `pending`, `degraded` (some AI stage errored; result still valid), `failed`, `timeout`, `disabled` (AI off), `not_applicable` (unsupported language / empty text). `llm.errors` explains the non-ok ones |
| `corrected_text` | `original_text` with every `fix` applied: what "accept all fixes" gives |
| `verdict` | engine's SOP verdict on the fixes: `correct`, `minor`, `major` |
| `supported` | `false` for languages other than `gu`/`te` (then `issues` is empty) |
| `engine_version` | changes whenever the rules/prompts/code of the ruleset in use or the issue mapping change |
| `ruleset` | `pulse_check` (client ruleset document, default) or `engine` (older Pulse SOP engine) |
| `review_text` | the result as the ruleset document's reply: `Fix (N): …`, `Please confirm (N): …`, `Corrected transcript:`, or `✅ No issues found.` |
| `llm.added_issues`, `llm.rejected_by_guards` | (`pulse_check`, full tier) issues the LLM added after the guards, and LLM items the guards dropped |
| `counts` | number of issues per kind and per severity |

### Issue fields

| field | meaning |
|---|---|
| `id` | stable within a check, and the same for the same issue in the code and full tiers |
| `kind` | `fix` (in `corrected_text`), `suggestion`, `listen` (needs the audio), `flag` (verify, no automatic fix) |
| `severity` / `sv` | `major`/`M`, `minor`/`m`, `check`/`C` (same letters as the preview page) |
| `category`, `rule_id` | reviewer-style category and the rule. With `pulse_check`: the document's category ("Filler punctuation", "Joined words", "Double representation", …) and rule id (`P1`, `W3`, `D7`, …) |
| `message` | why: the engine's reason for this case, or the rule statement |
| `rule_text` | the SOP rule statement (for a tooltip or "learn more") |
| `start`, `end`, `replacement` | apply = replace `original_text[start:end]` with `replacement`. `start == end` is an insertion; `replacement == ""` is a deletion. All `null` when there is no automatic fix |
| `original` | `original_text[start:end]` (a check that you slice the same way) |
| `highlight_start`, `highlight_end` | whole-word span to underline (may be wider than start/end) |
| `before_text`, `after_text` | the highlighted words before → after, for display ("patient નો" → "patientનો") |
| `source` | `code` (deterministic rule) or `llm` (AI stage) |

**Positions are Unicode code points (Python string indices), not UTF-16 units.** Gujarati and Telugu are
in the Basic Multilingual Plane, so JavaScript indices happen to match. Emoji or other astral characters would shift
them, though, so slice with `Array.from(text)` as `web/review_panel.html` does.

### Applying decisions on the client (preview)

To show the final version live while the annotator clicks, apply the accepted issues to `original_text`
**right to left**. Skip an accepted issue that overlaps one already applied. This is the same rule the server
uses, so the preview and the stored final text always agree:

```js
function finalText(original, issues, accepted /* Set of ids */) {
  let out = Array.from(original), lo = Infinity;
  const acc = issues.filter(x => accepted.has(x.id) && x.replacement != null && x.start != null)
                    .sort((p, q) => q.start - p.start || q.end - p.end);
  for (const x of acc) {
    if ((x.end > lo && x.start !== x.end) || x.start > lo) continue;     // overlaps an applied one
    out = [...out.slice(0, x.start), ...Array.from(x.replacement), ...out.slice(x.end)];
    lo = x.start;
  }
  return out.join('');
}
```

---

## GET /v1/checks/{check_id}?wait_ms=10000

This returns the same shape as `POST /v1/check`, with the latest result. With `wait_ms`, the call returns as soon as the AI
result is ready, or after `wait_ms` (long-poll; max 30 000). If decisions were already stored, `decisions` and
`final_text` are added. A full result may contain issues the code tier did not have, and may lack a few the
code tier had (for example a Telugu `ah` that the AI judges as a reply). Keep the annotator's decisions for ids that are
still present, and show new ones as pending.

## POST /v1/checks/{check_id}/decisions

```json
{
  "decisions": {"8fdecb81926e": "accepted", "4389a9c25732": "rejected"},
  "final_text": null,
  "annotator_id": "rohit"
}
```

- `decisions`: issue id → `accepted` | `rejected`. Issues left out stay pending (not applied).
- `final_text`: send it **only if the annotator edited the text by hand**. It is then stored as the final text, and
  `hand_edited` is `true`. Otherwise the server computes the final text from the accepted issues.
- Calling it again replaces the earlier decisions for that check.
- Ids from the code-tier result are accepted even after the full result replaced it.

Response (for the decisions above; the ids are illustrative):

```json
{
  "check_id": "chk_57429c7acc5240da8b3f",
  "final_text": "uh patientનો report normal છે . પછી sugar check કરાવ્યું, huh બસ. Rameshભાઈ એ  medicine લીધી.",
  "computed_final_text": "uh patientનો report normal છે . પછી sugar check કરાવ્યું, huh બસ. Rameshભાઈ એ  medicine લીધી.",
  "hand_edited": false,
  "applied": ["8fdecb81926e"],
  "skipped_overlapping": [],
  "unknown_issue_ids": [],
  "pending_issue_ids": ["cf26a2307d53", "0c5c009df469", "3d61e0fb2084", "73b827944d76", "162f6a3b2dcb", "cabf9231dc91"],
  "tier_at_decision": "full"
}
```

**`final_text` is the text the platform should save as the annotator's submission.**

## POST /v1/prefetch → 202

`{"text": "...", "language": "auto", "chunk_id": "..."}` → `{"queued": true, "cached": false, "language": "gu"}`.

This starts the AI tier for this exact text so that a later `POST /v1/check` with the **same text** is instant. Call it
when the platform saves a draft (debounced, e.g. at most once every 10 s per chunk). It is cheap to call too often:
identical texts share one run, and finished ones are cached.

## GET /v1/stats?since_hours=168

```json
{"since_hours": 168, "checks": 412, "checks_decided": 398, "checks_with_llm_result": 405,
 "by_rule": [{"rule_id": "SUFFIX_JOIN_ENGLISH", "kind": "fix", "accepted": 120, "rejected": 9, "acceptance_rate": 0.93}, …],
 "runner": {"full_runs": 405, "full_failures": 0, "full_cache_hits": 77, "code_runs": 412, "in_flight": 2}}
```

Use it to see which rules annotators accept and which they ignore (feedback for the engine team).

## Errors

| code | when |
|---|---|
| 401 | missing or wrong API key |
| 404 | unknown `check_id` |
| 413 | text longer than `SOP_TRACKER_MAX_TEXT_CHARS` |
| 422 | malformed request (FastAPI validation message in `detail`) |
| 5xx | unexpected; the platform must then let the annotator submit without the review (see `INTEGRATION.md`) |
