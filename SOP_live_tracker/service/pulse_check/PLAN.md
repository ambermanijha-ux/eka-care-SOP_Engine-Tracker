**Status 8 Dec 2026: all steps done.** See docs/PULSE_CHECK.md for the result.

# Pulse LLM Check ruleset – implementation plan (work in progress, 8 Dec 2026)

Source of truth: `example_shot_learning_examples/Pulse LLM Check.md` (rule IDs C1–C12, P1–P8, S1–S7, D1–D18,
F1–F5, W1–W8, T1–T2; do-not-flag list §7; 39 worked examples §9). It is the client's latest ruleset and overrides
the older engine where they conflict (e.g. W4 joins name + honorific, F1 `ah` → `uh`, C1 sentence-start capitals).

## Done
- `numbers.py`: number words → digits for English, Gujarati (1–100 + સો/હજાર/લાખ/કરોડ, checked against Batch-1
  pairs) and Telugu; BP readings ("one forty by ninety" → 140/90); shorthand "six fifty" → 650. Unsure → None.

## To do
1. `rules.py`: deterministic checks on the ORIGINAL text, one finding = (rule, start, end, replacement, quote span,
   kind fix|confirm). Text rules skip bracket pairs, `<is>`, URLs. Overlaps: Major before Minor, first wins.
   Code-owned: W1–W6, T1, T2, F1, F2, F4, F5, P1–P5, C1–C12 (doc lists only, not the engine dictionary),
   S1–S3, S7 (known lists), D1–D18 (except P1L1A1 obstetric). LLM-only: P8, S4, S5, S6, W8 person names.
2. `llm_check.py`: system prompt = the doc + a JSON output contract; Gemini, temperature 0, cached.
   Guards: `before` must be in the text; the spoken projection must stay the same (case, punctuation, spacing,
   joins and number value are ignored). The only exceptions are W7/W8, where native → Latin is allowed, and
   S1–S3/S7, where Latin → Latin is allowed if similar. Code issues win any overlap; native-script variant
   suggestions are dropped (§7).
3. Map to tracker issues: Major/Minor → `fix`; Check → `suggestion`, `listen` (P4 P5 F4 S5) or `flag` (S6).
   Add `review_text` in format §1a.
4. `runner.py`: `SOP_TRACKER_RULESET=pulse_check` (default) | `engine`; include `pulse_check/` in `engine_version`.
5. Tests: parse the 39 doc examples → corrected text + fix/confirm counts; LLM guard tests with mocked replies;
   keep `test_api.py` green.
6. `scripts/batch_check.py`: CSV mode §1b (Status, Flagged, File status, summary columns).
7. Evaluate code tier on Batch-1 train+dev rows (not test): crashes, idempotency, spoken-word safety, FP sample.
8. Docs (README, API, INSTALL) + `scripts/package.sh` → `SOP_live_tracker_YYYYMMDD.zip`.
