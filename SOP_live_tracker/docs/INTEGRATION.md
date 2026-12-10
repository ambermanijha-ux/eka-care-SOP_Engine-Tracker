# Integrating the tracker into the Pulse platform

This guide is for the platform engineer. It covers what to call, when to call it, and what the annotator should see.

## Today vs target

- **Today** (`preview_docs/WhatsApp Image 2026-12-04 at 17.13.03.jpeg`): the rework page has an "LLM hints"
  side panel (possible misheard, one-model-only hints with an Apply button). Approve submits the text.
- **Target** (`preview_docs/Pulse QC Review (offline) (4).html`; open it in a browser). When the annotator presses
  Approve/Submit, the transcript is checked against the SOP before it is saved. The annotator then sees:
  - their transcript with the problem spots underlined (red = major, amber = minor, blue = check);
  - a list of issues, each with ✓ accept / ✕ reject and the proposed change ("`patient નો` → `patientનો`");
  - the **final version** next to it, updating live, with inserted text highlighted and removed text struck through;
  - "Accept all fixes", "Edit text" (a hand edit wins), and "Confirm".
- **Working reference:** `http://<tracker>:8090/ui` (`web/review_panel.html`) implements this flow against the live
  API in about 200 lines of plain JS. Copy its logic: `finalText`, `markOrig`, `diff` and the poll loop.

**Ruleset:** by default the issues come from the client's Pulse LLM Check document (`docs/PULSE_CHECK.md`). Each
check also carries `review_text`, the same result written in that document's reviewer format, which can be shown
as-is (e.g. in a QC export or a tooltip).

## Call flow

```
Annotator edits ──(draft saved, debounced)──► platform backend ──► POST /v1/prefetch        (optional)
Annotator presses Submit / Approve
   platform backend ──► POST /v1/check {text, chunk_id, language, annotator_id, round, wait_ms: 1500}
   ◄── check (status complete | pending)
   show review panel with check.issues
   if status == pending:
        GET /v1/checks/{id}?wait_ms=10000   (repeat while pending; merge new issues, keep decisions)
Annotator decides, presses Confirm
   platform backend ──► POST /v1/checks/{id}/decisions {decisions, final_text only if hand-edited}
   ◄── {final_text}
   platform saves final_text as the submission (as today's Approve does)
```

### Rules for the platform

1. **Call the tracker from the platform backend, not from the browser.** The API key stays on the server,
   and the tracker does not need to be reachable from annotators' machines. (If you must call it from the browser,
   set `SOP_TRACKER_CORS_ORIGINS` and put a proxy in front. Do not ship the key to browsers.)
2. **Never block the submission on the tracker.** Use a client timeout of about 5 s on `POST /v1/check`. On a timeout, a
   connection error or a 5xx, save the text as today and log it. Treat `"supported": false` the same way (another
   language).
3. **Show results immediately.** With `wait_ms: 1500` most submits that were prefetched (or were re-submitted
   unchanged) come back `complete`. The others come back in under 0.5 s with the code-rule issues and
   `status: pending`. Show those at once with a small "AI checks running…" note, and long-poll for the rest (typically
   10–30 s). New issues appear; existing decisions stay.
4. **What "Confirm" sends:** every decided issue id → `accepted`/`rejected`. If the annotator typed in the final
   text by hand, also send `final_text`. Save the `final_text` the tracker returns as the submission.
5. **No silent changes.** Nothing is applied unless the annotator accepts it. "Accept all fixes" = accept every
   `kind: "fix"` issue (= `corrected_text`). `listen` issues should say "listen to the audio at this spot" (and could seek
   the player to it, if the platform has word timings). Their fix is only right if that is what was heard.
6. **Prefetch on draft save** (the page already shows "Draft saved"): call `POST /v1/prefetch` with the current text,
   debounced (for example after 3 s without typing, at most every 10 s). This is what makes Submit instant.
7. **Language:** send `gu`/`te` from the task metadata when you have it. `auto` also works.

### Mapping to the preview's data

The preview page stores issues as `{sv, c, m, a, b, r, hs, he, id}`. The tracker's fields map one to one:
`sv`→`sv`, `c`→`category`, `m`→`message`, `a`/`b`/`r`→`start`/`end`/`replacement`,
`hs`/`he`→`highlight_start`/`highlight_end`, `id`→`id`. The preview's "Check" severity is the tracker's `check`,
used for `listen` and `flag` issues.

### Suggested UI copy

| kind | group title | line under the issue |
|---|---|---|
| fix | "Fixes (SOP)" | `before_text` → `after_text` |
| suggestion | "Suggestions" | `before_text` → `after_text` · "accept only if correct" |
| listen | "Listen to the audio" | `before_text` → `after_text` · "only if that is what you hear" |
| flag | "Verify" | `message` (no ✓ button: there is nothing to apply) |

## Testing the integration

1. `GET /v1/info` → `llm_enabled: true`.
2. `scripts/smoke_test.sh` against the deployed URL.
3. Open `/ui`, paste a real Gujarati or Telugu transcript, Submit, accept a few issues, Confirm. Compare the
   final text with what your UI produces for the same clicks.
4. After a day of real use, `GET /v1/stats`: rules with a very low acceptance rate are worth reporting to the engine
   team.
