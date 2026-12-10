# SOP Ground-Truth Audit and Formatting Engine: Report

**Scope:** Batch-1 QC sheet, 244 chunks (Gujarati 101, Telugu 143). Each chunk has the 2une ASR transcript (*2une*) and the annotator-corrected transcript (*sheet GT*).
**Date:** 1 December 2026

### Terms used in this report

| Term | Meaning |
|---|---|
| **2une** | The ASR model's transcript of a chunk. This is the hypothesis being scored. |
| **GT** (ground truth) | The reference transcript that 2une is scored against. |
| **Sheet GT** | The GT exactly as the annotators delivered it in the QC sheet, with no changes by us. |
| **SOP-corrected GT** (`gt_fixed`) | The sheet GT after we fixed its SOP violations (section 3). Only formatting and RT-documented corrections; spoken content is unchanged. |
| **Review applied** | The 4 edits that the human reviewer marked wrong (section 6) are undone, so the original 2une word is restored in the GT. |
| **Baseline** | 2une scored against the sheet GT, with nothing changed on either side. This is the starting WER. |
| **Rules / SOP formatting / Tier A** | The 26 deterministic formatting rules taken from the SOP, such as joins, spacing, fillers and numbers (section 4.1). They change how words are written, never which words were spoken. |
| **Rules(x)** | Text x after Tier A has been run on it. For example, Rules(2une) is the formatted 2une transcript. |
| **Rules on both** | Tier A is run on both 2une and the GT before scoring, so both follow the same formatting conventions. |
| **Tier B / Tier C** | B: LLM formatting suggestions (tested, not used in the final numbers). C: flags for a human with audio. |
| **RT** | The annotator retraining document. Its worked examples count as rules. |
| **Raw WER** | Word error rate on the text exactly as written: case, punctuation and joins all count. |
| **Lenient WER** | WER after lowercasing and removing punctuation. It only measures the words. |

---

## 1. Objective

1. Check every sheet-GT cell against the Pulse SOP (`Pulse_SOP.txt`) and the annotator retraining document (`Pulse_Annotator_Retraining.txt`, "RT").
2. Produce an SOP-corrected ground truth, recording what changed and why.
3. Build a formatting engine with three tiers:
   - **A** – deterministic rules.
   - **B** – LLM suggestions.
   - **C** – flags for human review.
4. Measure WER before and after the engine, on both the 2une transcript and the ground truth.

## 2. Data preparation

- All sheet rows were extracted and aligned into `pairs.jsonl`, one record per chunk with: id, language, clip/chunk id, 2une transcript, sheet GT and reviewer comments.
- **4 chunks are excluded as corrupt** because their GT does not belong to the clip:

  | Chunk | Problem |
  |---|---|
  | GU-202 | GT truncated |
  | TE-009 | GT is TE-010's transcript |
  | TE-103 | GT is TE-101's transcript |
  | TE-136 | GT is TE-137's transcript |

- Results are given for all 244 chunks and for the **240 usable chunks** (Gujarati 100, Telugu 140).

## 3. Ground-truth audit (SOP correction)

### 3.1 Method

- **Proposer pass.** Sub-agents reviewed every row against the SOP, the RT document and the QC reviewer's comment. Each proposed edit carried:
  - an exact before → after span;
  - a category;
  - the SOP/RT reference.
- **Verification pass.** Fresh sub-agents checked every proposal adversarially and dropped anything not supported by a written rule.
- **Text-only edits.** Only changes decidable from the text were applied. Issues needing audio became flags instead (138 rows carry audio-only flags).
- **QC capitalisation decisions** were applied afterwards:
  - **30 November:** no capitalisation based on sentence position. This reverted 3 edits (GU-123 "Tablet", TE-180 "Last" and "So what").
  - **1 December:** "Doctor/Doctors" always takes a capital D. This replaces the 30 November "doctor lowercase unless a name follows" rule. The TE-056 "Doctor" → "doctor" edit was reverted, and 15 lowercase "doctor" occurrences in the GT were capitalised.

### 3.2 Findings

**112 of the 240 usable GT cells (47%) violate the SOP.** By language: Gujarati 50/100, Telugu 62/140. Including the 4 corrupt rows, 116 of 244. In total, **179 verified fixes** were made, all confined to the GT column.

| Error type | Fixes | Rows |
|---|---|---|
| Wrongly split, should be joined (e.g. `Ultrasound లో` → `Ultrasoundలో`) | 47 | 31 |
| Capitalisation (15 of them "doctor" → "Doctor") | 32 | 24 |
| Spacing (double spaces, space before punctuation) | 31 | 24 |
| Reviewer edit that the RT marks wrong, reverted | 28 | 26 |
| Reviewer comment not applied in GT | 14 | 10 |
| Missing end punctuation | 9 | 9 |
| Word corrected per RT example | 7 | 7 |
| Notation (numbers/units) | 5 | 5 |
| Question mark / filler form / list comma / wrong join | 2 / 2 / 1 / 1 | 2 / 1 / 1 / 1 |

- **Sheet GT vs SOP-corrected GT:** 3.00% raw WER, 1.39% lenient.
- **Deliverable:** `gt_sop_corrections.xlsx`.
  - Wrong GT cells are filled light red.
  - The next column holds the SOP-corrected GT.
  - A further column gives a short "what was wrong and why" for every fix.

## 4. The formatting engine

### 4.1 Tier A – deterministic rules (26 rules)

Every rule cites its SOP/RT source. A safety guard rejects any edit that would change the spoken content: words inside `[spoken]{written}` pairs are compared before and after each edit.

| Group | Rules |
|---|---|
| Spacing | Collapse whitespace; no space before punctuation; space after punctuation; no inner space in braces |
| Bracket pairs | Pair junction, pair separation, broken brackets, identical sides, segment words |
| Joining | English word + Indic suffix (`partમાં`); bracket pair + suffix; Gujarati word + postposition (`દિવસમાં`) |
| Splitting | Native/Latin split (`બે time`); name + honorific (`Sufiyan ભાઈ`) |
| Fillers | Fillers lowercase; `eh` → `uh`; Gujarati mid-sentence `ah` → `uh` |
| Case | `Doctor`/`Doctors` always with a capital D; month capitalised in spoken dates |
| Numbers | `nought`; spelling (`ninth`, `forty`); small counts as words; dimensions `X`; leading decimal zero; `DD/MM/YYYY` |
| End of clip | Final full stop |

The position-based capitalisation rules were **removed** under the 30 November policy.

### 4.2 Tier B – LLM suggestions (Gemini + GPT)

*Tier B was dropped after this trial, so its numbers below come from the 30 November run, made before the Doctor decision.*

- **What the models did.** Both models read every transcript after Tier A, on both the 2une and the GT side (488 runs, $4.87). They could propose formatting edits only: mainly capitalisation, plus question marks, list commas, bracket format and sentence breaks.
- **Capitalisation policy (30 November):**
  - **Capitalised:** diagnoses, findings, drugs, drug classes/therapies, tests, procedures, specialist titles, vitals, brands.
  - **Lowercase:** body parts, laterality, symptoms, exam methods, anatomy in procedures, everyday words.
  - Every proposed case edit had to carry a term type. The code rejects any capitalisation whose type does not allow it.
- **When an edit is applied.** Only if both models propose it and it passes the guards. If only one model proposes it, it is a suggestion; if a guard rejects it, it is blocked.

| Outcome | 2une | Sheet GT |
|---|---|---|
| Applied (both models agreed) | 89 | 65 |
| Suggested (one model only, not applied) | 98 | 74 |
| Blocked by guards | 225 | 232 |

- **Of the 154 applied edits:** 138 were capitalisation of medical terms. Measured against the SOP-corrected GT, 90 matched it, 58 did not and 2 had no effect (4 fell in excluded rows). Many of the 58 are medical terms that the corrected GT still has in lowercase, because it was never re-checked under the "capitalise every medical term" policy, so they need a human decision.
- **Capitalisation quality, before vs after the policy rewrite (measured against the SOP-corrected GT):**

  | Prompt version | Agree | Disagree |
  |---|---|---|
  | v1 | 60 | 95 |
  | v2 | 83 | 51 |

- **Blocked edits:** 387 were the models trying to lowercase a sentence-initial word, which the guard prevents.

### 4.3 Tier C – flags for human review

1,248 flags were raised (GPT 561, rules 471, Gemini 113, both models 103). The main types:

| Flag | Count |
|---|---|
| Possibly misheard word | 397 |
| Question intonation | 147 |
| Stand-alone filler | 115 |
| Missing content | 110 |
| Ambiguous "ah" | 110 |
| Filler comma / filler at clip edge | 96 / 86 |
| Number format | 47 |

These are never auto-applied.

- **Deliverable:** `gt_sop_corrections_with_llm.xlsx`. It adds the following to the audit sheet:
  - per-row engine outputs;
  - applied LLM edits and suggestions;
  - flags;
  - row WER;
  - a WER summary tab;
  - a tab listing every LLM output with its status and reason.

## 5. Results with Tier A + B (240 usable chunks, 30 November run)

| Comparison (reference = sheet GT) | Raw WER | Lenient WER* |
|---|---|---|
| Baseline: 2une vs sheet GT | 9.80 | 6.85 |
| Rules on both sides | 8.47 | 5.95 |
| Rules + LLM on both sides | **7.74** | **5.73** |

\* In this table, lenient means lowercased with sentence punctuation (`. , ? ! ; : "` and `।`) removed; brackets are kept.

- **Rules + LLM on both sides by language:**

  | Language | Before (raw) | After (raw) |
  |---|---|---|
  | Gujarati | 8.48 | 5.61 |
  | Telugu | 11.08 | 9.78 |

- **The LLM tier added about 0.7 points** on top of the rules, at $4.87 per full run.
- **Chunks reaching zero errors with rules on both sides** (vs sheet GT):
  - 18/240 raw. 6 were already at zero; 12 were brought to zero by the rules. With the review applied, 19/240.
  - 58/240 lenient (44 at baseline).

## 6. Human review of the corrections

A reviewer checked a sample of the 706 atomic 2une → SOP-GT changes (sheet `1VJE…`, "review" tab).

| Verdict | Chunk | Change | Reviewer's reason |
|---|---|---|---|
| Correct | TE-010 | `Ultrasound లో` → `Ultrasoundలో` | — (Tier A join rule confirmed) |
| Correct | TE-010 | `Slow గా` → `Slowగా` | — (Tier A join rule confirmed) |
| Wrong | TE-183 | `ah` → `ఆ` | "How can you decide without hearing" |
| Wrong | TE-034 | `అయిపోద్ది` → `అయిపోతది` | Both forms are valid; the SOP only allows a change if the audio supports it |
| Wrong | TE-034 | `ఇంద్` → `హిందీ` | Same as above |
| Wrong | GU-200 | `bone` → `બઉં` | "How can you decide without hearing" |

**Interpretation:**

- The only rule reviewed was confirmed correct twice.
- All 4 "wrong" items are **word/filler identity changes in the ground truth itself**. They come from the annotator or QC comments, and in GU-200 also from an RT example. None was made by the rules.
- The principle the reviewer states is that **a word or filler identity must not be changed without audio evidence**.
- **Action taken:** the 2une form was restored in both the sheet GT and the SOP-corrected GT (`gtfix/review_overrides.py` → `gt_reviewed.jsonl`). The Tier A rules were left unchanged.
  - The two filler-form rules (`eh` → `uh`, Gujarati `ah` → `uh`) were kept, because the annotators' GT agrees with them in all 7 places they fire.
  - The script stops with an error if the review tab gains new "Wrong" rows that have not been mapped.

## 7. Final WER – rules only (no LLM), every reference variation

Shown as raw / lenient**.

- **Rows** are the reference used as GT (see Terms).
- **Columns** say which side the Tier A rules were run on:
  - **2une vs GT:** neither side. In the first row this is the baseline.
  - **Rules(2une) vs GT:** only the 2une transcript.
  - **2une vs Rules(GT):** only the GT.
  - **Rules on both:** both sides.

**All 244 chunks**

| Reference (GT) | 2une vs GT | Rules(2une) vs GT | 2une vs Rules(GT) | Rules on both |
|---|---|---|---|---|
| Sheet GT (as delivered) | 11.65 / 8.11 | 12.08 / 8.41 | 12.77 / 9.00 | 10.36 / 7.39 |
| Sheet GT (review applied) | 11.63 / 8.07 | 12.07 / 8.36 | 12.72 / 8.96 | **10.31 / 7.34** |
| SOP-corrected GT | 13.13 / 9.17 | 10.73 / 7.56 | 13.11 / 9.15 | 10.71 / 7.54 |
| SOP-corrected GT (review applied) | 13.08 / 9.13 | 10.68 / 7.52 | 13.06 / 9.11 | **10.66 / 7.49** |

**240 usable chunks**

| Reference (GT) | 2une vs GT | Rules(2une) vs GT | 2une vs Rules(GT) | Rules on both |
|---|---|---|---|---|
| Sheet GT (as delivered) | 9.80 / 6.17 | 10.22 / 6.47 | 10.95 / 7.10 | 8.47 / 5.45 |
| Sheet GT (review applied) | 9.79 / 6.13 | 10.21 / 6.43 | 10.90 / 7.05 | **8.42 / 5.40** |
| SOP-corrected GT | 11.30 / 7.25 | 8.83 / 5.61 | 11.30 / 7.25 | 8.83 / 5.61 |
| SOP-corrected GT (review applied) | 11.25 / 7.20 | 8.78 / 5.56 | 11.25 / 7.20 | **8.78 / 5.56** |

**Language split, sheet GT with review applied (raw)**

| Language | 2une vs GT (244) | Rules on both (244) | 2une vs GT (240) | Rules on both (240) |
|---|---|---|---|---|
| Gujarati | 8.90 | 7.01 | 8.45 | 6.50 |
| Telugu | 14.19 | 13.37 | 11.08 | 10.27 |

\*\* Section 7 strips all punctuation, including brackets, for the lenient score, so its lenient numbers are slightly lower than section 5's on the same comparison (6.17 vs 6.85). The raw numbers are identical.

**How to read this:**

1. **Apply the rules to both sides, or to neither.** Formatting only the 2une side moves it away from an unformatted GT and raises WER (11.63 → 12.07). Formatting only the GT side does the same in reverse (11.63 → 12.72).
2. **The SOP-corrected GT is already SOP-formatted.** Applying the rules to it changes almost nothing (10.73 → 10.71). Scoring raw 2une against it is harsher than the baseline (13.13 vs 11.65), because 2une does not follow the SOP formatting (for example, "doctor" vs "Doctor").
3. **The review overrides lower WER slightly but consistently** (about 0.02–0.05 points). They remove errors that were wrongly charged to 2une.
4. **Gujarati benefits most from the rules** (about −1.9 points). Telugu gains less (about −0.8), because its remaining errors are mainly word-level and need audio.

## 8. Conclusions and next steps

**Conclusions**

- **The ground truth itself is not SOP-clean.** 47% of usable GT cells needed at least one fix, mostly joins, spacing and reverting reviewer edits that the RT document marks wrong.
- **Deterministic rules are reliable and cheap.** Applied to both sides, they cut WER by about 1.3 points (all 244 chunks) and 1.4 points (240 usable).
- **The LLM tier adds a further ~0.7 points.** It is useful only under the strict guards and dual-model agreement, and its capitalisation edits still need human adjudication.
- **Word and filler identity changes need the audio.** This is confirmed by the human review, and such cases belong in Tier C, never in automatic fixes.

**Next steps**

1. Extend the human review beyond the 6 sampled changes, particularly:
   - the 28 "revert to RT" edits;
   - the 7 RT word corrections;
   - the 58 LLM capitalisation edits that disagree with the corrected GT.
2. Turn word and filler identity corrections in the GT (including the RT-example transfers) into audio-check flags, following the reviewer's principle.
3. Adopt "rules on both sides" as the standard WER protocol for reporting.

---

**Files** (under `sop_engine/gsheet_analysis/`):

| File | Contents |
|---|---|
| `pairs.jsonl` | Aligned sheet rows |
| `gtfix/gt_fixed.jsonl` | SOP-corrected GT |
| `gtfix/gt_reviewed.jsonl` | Review overrides applied |
| `engine2/tier_a.py`, `engine2/tier_b.py` | Engine |
| `engine2/out/results.jsonl` | Engine outputs |
| `engine2/out/report.txt`, `engine2/out/_wer_review.txt` | WER |
| `gt_sop_corrections.xlsx`, `gt_sop_corrections_with_llm.xlsx` | Workbooks |
