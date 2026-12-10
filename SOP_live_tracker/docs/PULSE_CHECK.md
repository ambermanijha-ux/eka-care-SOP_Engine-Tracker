# The Pulse LLM Check ruleset (default since 8 Dec 2026)

The tracker checks transcripts against the client's ruleset document **`Pulse LLM Check.md`**
(`example_shot_learning_examples/`). A copy of it, used at run time, is `service/pulse_check/Pulse_LLM_Check.md`.
That document is the authority. Every issue the tracker reports cites one of its rule ids (C1–C12, P1–P8, S1–S7,
D1–D18, F1–F5, W1–W8, T1–T2), and uses that rule's severity and category.

`SOP_TRACKER_RULESET=pulse_check` (default) selects it. `SOP_TRACKER_RULESET=engine` switches back to the
earlier Pulse SOP engine (`sop_engine/`), unchanged.

## How a transcript is checked

```mermaid
flowchart LR
    T[transcript] --> C["code tier<br/>service/pulse_check/rules.py<br/>~0.5 ms"]
    C -->|issues + corrected text| R1[first answer]
    T --> L["LLM tier (Gemini, temperature 0)<br/>system prompt = the ruleset document<br/>+ JSON contract + 'already reported' list"]
    C --> L
    L --> G{"guards<br/>llm_check.py"}
    G -->|passes| M[merge: code wins on overlap]
    G -->|fails| X["dropped<br/>(llm.rejected_by_guards)"]
    M --> R2[full answer]
```

1. **Code tier** (`rules.py`, word lists in `lexicon.py`, number words in `numbers.py`). It handles every rule the
   text alone decides: spacing, joins, fillers and their punctuation, tags, `Dr.`, capitalisation lists,
   number/date/unit formats, bracket structure, known misspellings, native-script English words and cities.
   Rules that need the meaning or the audio (C7, P4, P5, P7, W5, W6, D11, D14, F4, …) become **Please confirm**
   items, never fixes. A number the converter cannot read safely becomes a confirm item without a replacement.
2. **LLM tier** (`llm_check.py`). The whole document plus a JSON output contract is the system prompt. The
   model sees the code tier's issues as "already reported" and adds only what the code missed (mainly person names
   in native script, unlisted medical terms, run-on sentences).
3. **Guards.** An LLM fix is dropped unless all of these hold:
   - its rule id exists;
   - its `before` text occurs in the transcript;
   - the spoken words are unchanged (case, punctuation, spacing, the `{ }` side, tags and filler spelling
     ignored; numbers compared by value). W7/W8 are the only exception: native script may be written in English
     letters if it sounds the same, never translated. S1–S3/S7 may respell a Latin word of 4+ letters to a
     similar one;
   - the change has the shape of its rule. Capitalise rules only capitalise; C8–C10/F2 only lowercase; W7/W8 must
     remove native script; W4 needs an English-letter name; no rule may move native-script words into or out of a
     `[ ]{ }` pair;
   - it does not overlap a code-tier issue (the code wins).

   A Check rule is never applied: it becomes a confirm item. Confirm items that only offer a native-script spelling
   variant are dropped (doc §7 "Do NOT flag").
4. **Overlaps** between fixes: Major before Minor, then rule priority, then text order. `corrected_text` applies
   every kept fix. `review_text` renders the reply in the document's format (§1a: `Fix (N)` / `Please confirm (N)` /
   `Corrected transcript`, or `✅ No issues found.`).

Mapping to the API: Major/Minor → `kind: fix`. Check → `kind: suggestion`, or `listen` for audio-dependent rules
(P4, P5, P8, F4, S5) and `flag` for S6 (verify a drug name). Check items have `severity: check`.

## Batch mode (CSV, doc §1b)

```bash
python scripts/batch_check.py in.csv out.csv [--lang gu|te] [--full]
```

Only rows with Status = Approved are checked. Other statuses are reported as "Flagged". A Reject/Deferred row
that has text gets `[Major · File status]`. The script adds QC Review, Issue count, Highest severity and Issue types
after the transcript column, and writes `out.csv.summary.md`. `--full` adds the LLM tier: export the
LLM variables or set `SOP_TRACKER_ENV_FILE`.

## Results (8 Dec 2026)

| check | result |
|---|---|
| the document's 39 worked examples, code tier only | 38/39 exact (corrected text, number of fixes and checks, severities, categories). Example 35 (a person's name `રમેશ` in Gujarati script) needs the LLM |
| the 39 examples, code + LLM tier (live) | **39/39** corrected texts exact; the LLM added exactly one fix (Example 35) and nothing else; $0.70 |
| Batch-1 train + dev rows (321; test rows not used), code tier | 0 crashes; idempotent on every row (the corrected text gives no new fixes); 0.5 ms mean, 6.5 ms max |
| 40 dev rows, code + LLM tier (live) | about $0.017 per check. The first run showed wrong LLM fixes (a verb pulled into an MRI pair, a verb joined to ભઈ, `Hemoglobin` lowercased, W7 used for plain capitalisation); the shape guards were added and reject each of them |

`python -m pytest -q tests` runs the 39 examples (plus idempotency of each), the do-not-flag list, the guards and a
fake-LLM merge test, all without network.

## Where this ruleset differs from the older QC decisions

The client document is newer (8 Dec) and wins in the tracker. The older engine (`sop_engine/`, QC answers of
29 Nov) is unchanged and can still be selected.

| topic | Pulse LLM Check (tracker default) | older engine / QC 29 Nov |
|---|---|---|
| name + honorific | joined: `Sufiyanભાઈ` (W4, "client update") | kept apart |
| `ah` / `eh` | → `uh` (F1, Major); after a question → Check for the yes-word | Gujarati `ah`/`eh` kept as fillers |
| first English word of a sentence | capital (C1) | not enforced |
| medical capitals | the document's lists (C2–C6); ambiguous words → Check (C7) | engine dictionary |
| `doctor`, laterality, physiotherapy | `Doctor` (T2/W7); left/right lowercase mid-sentence (C9); Physiotherapy capital (C3) | see `sop_engine/documents/history.md` §8.9 |

## Files

| file | what |
|---|---|
| `service/pulse_check/Pulse_LLM_Check.md` | the ruleset (copy of the client document; a test checks it matches the original) |
| `ruledoc.py` | parses the rule tables (id, title, severity, category) |
| `rules.py`, `lexicon.py`, `numbers.py` | the code tier |
| `core.py` | overlap resolution, corrected text, API issues, `review_text` |
| `llm_check.py` | the LLM prompt, the JSON contract and the guards |
| `examples.py` | parses the worked examples (§9) into test cases |
| `tests/test_pulse_check.py` | tests |
| `scripts/batch_check.py` | CSV batch mode |

To update the ruleset, replace both copies of the document and run the tests. `engine_version` changes, so cached
results of the old version are no longer served, and the LLM prompt version changes with the document's hash.
