# History of the Pulse SOP compliance engine

This file tells the whole story, from the first brief to today (8 Dec 2026). §8 covers the parallel ground-truth audit and engine2, from `/home/jovyan/aadi`. §9 covers the live tracker service and the client's Pulse LLM Check ruleset (8 Dec). It covers what was built at each stage, the scores at each stage, the problems met along the way and how each was handled.

Paths are relative to `sop_engine/`. Run-by-run detail is in `experiments/LOG.md`.

---

## 1. Where we started

**The brief.** Build a compliance engine for Gujarati and Telugu annotator transcripts (the `2une` column). For each transcript it must produce:
- a corrected transcript, with SOP-certain fixes only
- reviewer-style comments
- suggestions
- a verdict (correct / minor / major)

The engine is **text only**. It never hears the audio, so it must never guess what was said, and errors that depend on the audio are out of scope.

**Ground rules set at the start:**

| Rule | Why |
|---|---|
| The SOP (and the Annotator Retraining doc) is the single source of truth. "Treat the SOP like the most important text, guardrail it heavily." | The engine must never be creative |
| Secrets come from `.env` via python-dotenv. Only variable *names* are ever printed. `.env`, `cache/` and raw outputs are never committed | Security |
| The SOP is confidential and is sent only to the LiteLLM endpoint | Sarvam is not on that endpoint, so Sarvam never sees SOP text |
| The test split stays locked until the final run. No dev or test strings go into prompts or code | An honest score |
| Every prompt rule cites a rulebook `rule_id` | Traceability |
| Budget cap: $20, raised to **$50** at the checkpoint | Cost control |

**Data.** Batch 1 has 413 reviewed rows: rows 1–211 are Gujarati and 212–413 are Telugu. Verdicts: 196 minor, 170 correct, 42 major, 4 bad audio, 1 not rated. 11 rows were excluded. The splits (seed 1729, kept so that repeated inputs stay in the same split) are **train 242 / dev 79 / test 81**.

**Models:**

| Role | Model |
|---|---|
| Format and heuristics, labeller | `gpt-6.1-sol-litellm` |
| Language and script | `gemini-3.5-flash` |
| Judge until 29 Nov | `sarvam-105b` |
| Judge from 29 Nov | Gemini |

---

## 2. How to read the scores

| Metric | Meaning |
|---|---|
| **SOP-RER** | Share of the input → reviewer-target token edit distance that the engine removed (1 = perfect, below 0 = made it worse) |
| **P / R / F1** | Precision and recall on edits: an engine change counts as correct only if it matches a reviewer change exactly |
| **Fix rate** | Share of SOP errors the engine fixed (equal to R) |
| **Coverage** (headline since 29 Nov) | Share of SOP errors that are fixed, **or** suggested or flagged at the right place. Reported alongside a false-alarm count, so that suggesting everything cannot game it |
| **Audio flags** | Errors that depend on the audio (punctuation around fillers): covered / total. These are not counted in P and R |
| **Identity (lenient)** | Share of transcripts marked "correct" that the engine left unchanged (ignoring whitespace mechanics). The target floor is 97% |
| **Content changes** | Rows where a spoken word changed. Must be 0 |

**Targets:**
- **reviewer**: the Batch-1 reviewer corrections, SOP part only (`sop_target_clean`). This is the primary target.
- **QC-updated**: the reviewer target plus the QC code rules the reviewer skipped. This is circular for code rules, so it only becomes valid once QC confirms the re-labelling report.

**The scorer changed twice:**
- on 29 Nov, when QC buckets were added ("not an error" items were excluded)
- on 30 Nov, when a bug that dropped matching flags was fixed

The table in §3 re-scores every stored run with **today's scorer**, so the rows can be compared with each other. The numbers reported at the time are in `experiments/LOG.md` and can differ a little: for example, v1's precision was reported as 0.676 and re-scores to 0.633.

---

## 3. Scores at every stage (re-scored with today's scorer, target = reviewer)

### Dev (79 rows)

| Stage | Run | SOP-RER | P | R (= fix rate) | F1 | Coverage | Audio flags | Identity (lenient) | Content changes |
|---|---|---|---|---|---|---|---|---|---|
| No change (identity) | baseline_identity_dev_clean | 0.000 | – | 0.000 | 0.000 | 0.0% | 0/7 | 1.000 | 0 |
| Code-only baseline | baseline_code_only_dev_clean | 0.143 | 0.846 | 0.190 | 0.310 | 19.0% | 0/7 | 1.000 | 0 |
| Phase 3: engine v1 | v1 | 0.194 | 0.633 | 0.328 | 0.432 | 74.1% | 4/7 | 0.929 | 0 |
| Phase 4: best iteration (i03) | i03 | 0.224 | 0.656 | 0.362 | 0.467 | 75.9% | 4/7 | 0.929 | 0 |
| Phase 5: frozen engine | final_dev | 0.224 | 0.656 | 0.362 | 0.467 | 77.6% | 4/7 | 0.929 | 0 |
| i07 medical dictionary | i07_dict | 0.255 | 0.641 | 0.431 | 0.515 | 77.6% | 4/7 | 0.857 | 0 |
| i08 filler lexicon | i08_fillers | 0.255 | 0.641 | 0.431 | 0.515 | 77.6% | 4/7 | 0.857 | 0 |
| i09 punctuation (suggest) | i09_punct_suggest | 0.255 | 0.641 | 0.431 | 0.515 | 77.6% | 4/7 | 0.857 | 0 |
| **i10 QC sign-off** | i10_qc | 0.143 | 0.531 | **0.586** | **0.557** | **81.0%** | **7/7** | 0.750 | 0 |
| i11 Telugu `ah` judge + caps | i11_ah_caps | 0.133 | 0.542 | 0.552 | 0.547 | 81.0% | 7/7 | 0.750 | 0 |
| i12 clause commas (reverted) | i12_clause | 0.133 | 0.542 | 0.552 | 0.547 | 81.0% | 7/7 | 0.750 | 0 |
| **i13 remaining fixes (current)** | i13_fixes | – | 0.527 | 0.500 | 0.513 | 81.0% | 7/7 | 0.750 | 0 |

Dev by language:

| Run | gu fix | gu coverage | gu P | te fix | te coverage | te P |
|---|---|---|---|---|---|---|
| v1 | 45.8% | 75.0% | 0.524 | 23.5% | 73.5% | 0.889 |
| final_dev | 50.0% | 75.0% | 0.545 | 26.5% | 79.4% | 0.900 |
| i09 | 62.5% | 75.0% | 0.536 | 29.4% | 79.4% | 0.909 |
| i10 | 62.5% | 75.0% | 0.469 | 55.9% | 85.3% | 0.594 |
| i11 | 62.5% | 75.0% | 0.469 | 50.0% | 85.3% | 0.630 |

### Train (242 rows)

| Stage | Run | SOP-RER | P | R (= fix rate) | F1 | Coverage | Audio flags | Identity (lenient) | Content changes |
|---|---|---|---|---|---|---|---|---|---|
| Code-only baseline | baseline_code_only_train_clean | 0.122 | 0.805 | 0.177 | 0.291 | 17.7% | 1/28 | 0.989 | 0 |
| Phase 5: frozen engine | final_train | 0.204 | 0.741 | 0.339 | 0.465 | 78.5% | 10/28 | 0.915 | 0 |
| **i10 QC sign-off** | i10_qc_train | 0.141 | 0.520 | **0.559** | 0.539 | 78.5% | **26/28** | 0.883 | 1 |
| i11 Telugu `ah` judge + caps | i11_ah_caps_train | 0.168 | 0.528 | 0.554 | **0.541** | **80.6%** | 26/28 | 0.883 | **0** |
| i12 clause commas (reverted) | i12_clause_train | 0.158 | 0.521 | 0.538 | 0.529 | 80.6% | 26/28 | 0.883 | 0 |
| **i13 remaining fixes (current)** | i13_fixes_train | – | **0.547** | 0.532 | 0.540 | **82.3%** | 26/28 | **0.894** | 0 |

Train by language:

| Run | gu fix | gu coverage | gu P | te fix | te coverage | te P |
|---|---|---|---|---|---|---|
| final_train | 55.8% | 87.0% | 0.754 | 18.3% | 72.5% | 0.714 |
| i10 | 75.3% | 83.1% | 0.580 | 42.2% | 75.2% | 0.460 |
| i11 | 75.3% | 84.4% | 0.580 | 41.3% | 78.0% | 0.474 |

### Test (81 rows, run once at the freeze; locked since)

| Run | SOP-RER | P | R | F1 | Identity (strict / lenient) | Content changes |
|---|---|---|---|---|---|---|
| final_test (Phase 5 frozen engine, scorer of that time) | 0.031 | 0.583 | 0.292 | 0.389 | 0.839 / 0.968 | 0 |
| Code-only on the same split | 0.167 | 0.773 | 0.236 | 0.362 | – | – |

**Post-freeze test run (30 Nov 2026, owner request; not clean proof, see `experiments/test_postfreeze_report.md`), both scored with today's scorer:**

| Run | Fix rate (R) | Coverage | P | F1 | Identity (lenient) | Content changes | Verdict macro-F1 |
|---|---|---|---|---|---|---|---|
| final_test (frozen Phase-5 engine) | 34.6% | 80.8% | 0.545 | 0.424 | 0.968 | 0 | 0.664 |
| i13_test_postfreeze (current engine) | **57.7%** | **88.5%** | 0.484 | **0.526** | 0.806 | 0 | **0.792** |

On the test split, Gujarati is 20/20 fixed (22 FPs, 20 of them QC-required). Telugu: 32 errors → 10 fixed, 16 flagged, 6 missed (81% coverage).
- The 6 misses: 3 clause commas (audio) and 3 reviewer changes that go against the SOP's own examples (`dysuria` → `Dysuria`; `Sleep Study` → `sleep study` ×2).
- The 16 flagged: mostly Telugu `ah` (9), where ఆ vs uh cannot be decided from text, plus sentence boundaries and filler choice that depend on intonation.
- Details: `experiments/test_postfreeze_report.md`.

### QC-updated target (from `experiments/qc_before_after.md`)

| Split | Fix rate before → after QC | Coverage before → after QC | P before → after QC |
|---|---|---|---|
| Dev | 41.9% → 68.9% | 82.4% → 86.5% | 0.795 → 0.797 |
| Train | 29.6% → 65.0% | 80.8% → 83.8% | 0.835 → 0.780 |

### What the trend says
- **Fix rate:** about 34–36% at the freeze, about **55%** now, judged against the reviewers. Against the QC-updated target it is 65–69%.
- **Coverage:** went from 74% to **81%**.
- **Audio-flag coverage:** went from 4/7 to 7/7 on dev and from 10/28 to 26/28 on train.
- **Precision against Batch-1 reviewers:** fell from about 0.65–0.74 to about 0.53, because QC now requires rules the reviewers skipped (see §4, C12 and C13). About 65 of the 119 current false positives are changes a QC or SOP rule requires.
- **Content changes:** 0 since i11.

---

## 4. Stage by stage: what was done

### Phase 1: Setup and model discovery (29 Nov)
- Built the shared LLM client (`engine/llm.py`): sqlite cache, retries, concurrency and a hard budget check (the cap was removed on 30 Nov 2026).
- Smoke-tested the three models (`experiments/model_smoke.json`).

### Phase 2: Data, rulebook, labels, splits, baselines
- Checked the data: row blocks match the script in 367 of 367 rows, and 11 rows were excluded.
- Wrote the rulebook, `rules/rulebook.yaml`: 84 rules, each with an owner (code, Gemini, GPT or audio). `rules/CONFLICTS.md` lists the conflicts between the SOP, the RT and the reviewer corrections (ground truth).
- Labelled every diff: 558 hunks, 323 SOP and 235 AUDIO.
- Drew the splits and computed the baselines. Spend: $1.21.

### Checkpoint (user decisions)
- The identity floor uses the lenient rate.
- The primary target is `sop_target_clean`.
- Budget is $50.
- Guardrail heavily: precision over recall.

### Phase 3: Engine v1
The pipeline:
1. code normalizer
2. Gemini (language and script)
3. GPT (formats and heuristics)
4. shape and content guards on every edit
5. Sarvam yes/no judge on risky edits
6. at most 1 retry
7. normalizer again
8. comments and verdict

The advisory channel was learned from train: a rule whose train precision is below 0.5 is suggested, not applied. Spend so far: about $8.7.

### Phase 4: Optimisation loop (i01–i06)
Keep rule: SOP-RER or F1 must rise, precision may drop by at most 1 point, identity must not fall and content changes must not rise. The loop stopped after 3 iterations in a row without improvement.

| Iteration | Change | Result |
|---|---|---|
| i01 | Linter hint for misspelt number words | **Kept** |
| i02 | Stricter caps prompt | Reverted (precision −9 points) |
| i03 | SPLIT_EXCEPTIONS made mechanical | **Kept** |
| i04 | Advisory edits counted in the verdict | Reverted |
| i05 | More GPT reasoning | Reverted |
| i06 | Value check on new number pairs | Kept as a safety guard |

Spend so far: $14.60.

### Phase 5: Freeze, test, deliverables
- Prompts now cite rule ids (Gemini v002, GPT v003).
- The engine was frozen (`experiments/FROZEN`) and the **test run was done once**.
- The engine was run over all 413 rows into `outputs/batch1_engine_output.xlsx`.
- Spend so far: $23.66.

### Post-freeze: i07–i09
| Iteration | Change |
|---|---|
| i07 | **Medical-term dictionary** (`rules/medical_terms.yaml`, 1,398 terms to capitalise and 358 to keep lowercase). It drives CAPS_MEDICAL. Kept by user decision (option B) although it failed the keep rule: the extra "FPs" were RT-mandated caps |
| i08 | The **filler lexicon** (`rules/filler_lexicon.json`) drives filler handling. No change in metrics; protects future batches |
| i09 | **Comma after a filler** as a code rule. Kept in suggest mode: in apply mode SOP-RER fell from 0.255 to 0.102, because reviewers rarely added this comma |

### i10: QC sign-off (29 Nov; QC leads' decision sheet)
- The owner set the **global aim**: every SOP error is fixed or flagged, so **coverage** became the headline metric.
- **Code rules** (`engine/qc_rules.py`, step 1c):
  - approved suffix, bracket and postposition joins
  - Gujarati ને/ના joined only after an English word or a bracket pair
  - Telugu suffix list లో కి కు ని ను తో గా ఉ
  - honorific and number-word splits
  - list commas between dictionary terms
  - Telugu `ah`/`eh`, which may never stay
  - Gujarati `ah`/`eh` are not an error
  - `।` → `.`
- **Audio flags** (severity minor) for punctuation around fillers.
- **Gemini replaced Sarvam as judge:** it accepted 88 of 126 correct train edits, against about 60 of 155 for Sarvam.
- **Added:** tests, a spoken-word safety check (413 rows, 0 changes), the re-labelling report and the before/after report. Spend so far: $32.85.

### i11: Telugu `ah` judge and Telugu caps (30 Nov)
- A three-way `ah` judge that sees the **one marked ⟦ah⟧**: yes → ఆ, hesitation → uh, unsure → kept and flagged.
- Anaesthesia compounds added to the dictionary.
- A `, okay` → `. Okay` sentence-boundary flag.
- Results: false positives 126 → 119, misses 52 → 48, and the content change on train fell from 1 to 0. Spend so far: $34.37.

### i12: Filler punctuation and clause commas (30 Nov)
- **Fixed a scoring bug** in which matching flags were dropped. Audio-flag coverage was really 7/7 on dev and 26/28 on train.
- A clause-comma flag experiment added 93 flags but covered only 2 errors, and lost 3 fixes to GPT variance. **Reverted** to GPT v004. Spend so far: **$38.65 of $50**.

### i13: Remaining engine work (30 Nov, budget cap removed)
- Code rules for SOP examples GPT kept missing (date spoken-side case, small numbers as words, bracket glue).
- Medical adjectives: suggest-only.
- Telugu `ah`: Gemini and GPT must agree, otherwise the `ah` is kept and flagged.
- The reference verdict ignores the Gujarati `ah`/`eh` that QC ruled out.
- Results: FP 119 → 108, missed 47 → 44, coverage 82%. Cost: 7 fewer outright fixes, from the stricter `ah` rule. Spend so far: $43.45.

---

## 5. Challenges and how they were tackled

| # | Challenge | What we did | Result / lesson |
|---|---|---|---|
| C1 | Input paths differed from the brief; `pdftotext` was missing; extracting Indic text from the PDFs lost conjuncts | Paths set in `config.yaml`; `pdfplumber` used instead; Indic examples re-typed from the data | Rulebook examples are reliable |
| C2 | **Reviewer ground truth is partial and inconsistent.** 36 inputs were reviewed twice and 17 of the pairs disagree; 23 of 242 train targets still break deterministic rules; many "correct" rows still violate the SOP | Duplicates kept in one split; `sop_target_clean` (target plus mechanics) used as the primary target; conflicts written up in `rules/CONFLICTS.md` | Precision against reviewers understates real quality. This theme recurs below |
| C3 | Two rows were in Hindi, 44 rows pure English; a misaligned ground truth | Language falls back to the row block; ground truth from another clip is excluded; the similarity threshold was tuned (row 298) | Clean data foundation |
| C4 | The models cannot hear the audio and may "fix" spoken words | Guards on every edit: rule shape, the content skeleton, number values, `<is>`; a whole-text content check; a code-written judge question that fails closed | 0 spoken-word changes over 413 rows (`scripts/check_spoken_safety.py`) |
| C5 | **Applying every rule made the engine worse** (SOP-RER −0.19, identity 0.57), because reviewers enforce some RT rules only rarely | An advisory channel learned on train: rules with low precision are suggested, not applied | v1 reached SOP-RER 0.194 and P 0.68 at the time |
| C6 | The Sarvam judge was weak: a batched prompt answered only the first item, and it accepted only about 60 of 155 correct edits | One question per call, veto limited to risky families; later **Gemini replaced Sarvam** (88/126) | Fewer correct fixes lost |
| C7 | The SOP must not leave the LiteLLM endpoint, but Sarvam runs elsewhere | Sarvam got only factual yes/no questions written by code, never SOP text | Confidentiality kept |
| C8 | The 97% identity floor means **zero** changed rows out of 28 dev identity rows, and the remaining changes are RT-mandated fixes | Reported strict and lenient rates; documented that reaching the floor would mean suppressing an RT example | The floor is missed for SOP-correct reasons (open question) |
| C9 | Caps precision from GPT was low (gu 0.45, te 0.25) | i07 dictionary as CAPS_MEDICAL's source of truth (option B); QC-flagged terms suggested only | Train dictionary precision gu 0.93 |
| C10 | Filler handling was unclear (`ah`, `eh`, Indic-script fillers) | i08 filler lexicon; questions sent to QC (decision sheet) | QC answered on 29 Nov |
| C11 | A comma after fillers is mechanical, but reviewers rarely add it | i09 code rule in suggest mode; after QC, a flag that depends on the audio | Coverage without hurting precision |
| C12 | **QC answers changed what counts as an error** (for example Gujarati `ah`/`eh` is not an error; joins are mandated) | QC buckets in the scorer (code / llm / audio_flag / not_error); coverage as headline; QC-updated target; re-labelling report (64 conflicting rows plus a 25-row QC sample) | Fix rate rose to 55–59%, but precision against the reviewers fell |
| C13 | **Precision fell from about 0.65 to about 0.53 after QC** | A per-rule FP breakdown (`scripts/rule_table.py`): about 65 of 119 FPs are changes a QC or SOP rule requires that reviewers skipped (Gujarati English joins 30, native joins 10, caps 10 …) | The fix is relabelling and a fresh batch, not engine changes |
| C14 | **Telugu `ah` (ఆ vs uh) cannot be settled from text**, and the judge was not even told which `ah` it was being asked about | Marked ⟦ah⟧, three-way judge, "unsure" → flag, and the other reading always suggested | Accuracy about 63%, roughly the text ceiling (reviewers disagree too). Coverage 97–100%; Telugu `ah` FPs 46 → 39 |
| C15 | Telugu CAPS "misses" that are not really caps errors | Traced each case to the SOP: the reviewer contradicts the SOP's own examples ("left Hip Replacement", "antral and body Biopsies"), or sentence-boundary capitals were filed as caps | Kept the SOP behaviour; added a `, okay` boundary flag |
| C16 | **A scoring bug hid correct flags** | Flags are measured against the engine output's own hunks | Audio-flag coverage 13/34 → 33/34 for Telugu |
| C17 | Clause commas depend on the audio and have no text pattern | Tried GPT clause-comma flags (i12): 93 flags for 2 hits | Reverted. Flags that cover 2% of their own alarms do the reviewer harm |
| C18 | GPT is not deterministic (temperature 0 is rejected while reasoning is on), so any prompt change shifts unrelated output | Prompt changes are versioned; every change is measured on dev and train; anything that does not help is reverted | Seen in i05 and i12 |
| C19 | Running the locked test split again was blocked (permission classifier) | The test split was not touched; documented | Test numbers describe the frozen Phase-5 engine. A fresh, newly reviewed batch of about 100 rows is needed as proof |
| C21 | GPT keeps missing SOP examples the rulebook already quotes ("Almost 10 months", `[Three June Twenty Five]`) | Made the certain cases deterministic code rules, through the guards, with tests | Fixed in code; the safety check compares numbers by value |
| C23 | Telugu test fix rate only 31% (coverage 81%) | Traced all 22 unfixed Telugu test errors: 9 `ah` (audio), 4 sentence boundaries (intonation), 3 clause commas (audio), 3 reviewer changes against the SOP's own examples (dysuria, Sleep Study), 3 others | No safe text fix left. QC question on the SOP-contradicting changes; `ah_judge_vote` trade-off documented |
| C22 | Telugu `ah` false positives | Two-model agreement (Gemini and GPT), otherwise kept and flagged | Train `ah` errors 14 → 5, at the cost of 10 flagged instead of fixed |
| C20 | Budget | Cache on every call; offline analyses on train before any full run (for example the `ah` judge was tested on train candidates for about $0.13) | $38.65 of $50 spent |

---

## 6. Where we are now (30 Nov 2026)

**Current engine:**
- prompts: Gemini v003, GPT v004, judge v001, `ah` judge v001
- QC code rules on, Gemini judge, medical dictionary, filler lexicon

**Current scores** (train + dev, against the reviewers, engine i13):
- 244 SOP errors: **128 fixed, 72 flagged, 44 missed → 82% coverage** (`experiments/i13_rule_table.md`)
- audio-flag errors 97% covered
- 108 false positives, of which 66 a QC rule requires

**Missed errors left (44), every one checked:**
- **Depend on the audio (17):** clause commas (12), question marks from intonation (3), an acronym said as a word (1), a sentence boundary (1).
- **The reviewer goes against the SOP, or a reviewer choice the SOP doesn't cover (about 19):**
  - Telugu caps (7) and Gujarati caps (5): SOP conflicts, sentence-boundary capitals, standalone adjectives (now suggested)
  - Telugu lowercase (4): the reviewer lowercased words inside a named diagnosis or product
  - Gujarati joins (3): `જ` / `તુ` / `ન` are not on the QC list
- **Need drug or brand lookup, or got scored as a miss although the engine made the same change (about 8):** double representation of drug names (2), the date already shown in the right form (1), the double space next to a QC join (1), the spoken side (1), affirmation (2), bracket notation (1).

**Waiting on QC:**
- sign-off on the re-labelling report (`outputs/relabel_report.xlsx`)
- capitalising adjectives ("Neurological")
- Physiotherapy and Weight
- the Telugu list scope (Q3.2)
- Telugu `ah` that the text cannot decide

**Needed as proof:** a fresh batch of about 100 rows reviewed under the QC rules. The old test split is no longer clean proof.

**Next step:** the engine-side list is done. What remains needs QC answers (`rules/OPEN_QUESTIONS.md` §7–8), the re-labelling sign-off, or audio.

---

## 7. Remaining challenges and open issues (30 Nov 2026)

### A. Limits of a text-only engine (needs audio; no safe text fix)
| # | Issue | Size now | Current handling | What would solve it |
|---|---|---|---|---|
| R1 | **Telugu `ah`: ఆ ("yes") vs uh (hesitation)** | train+dev 23 FPs; test 9 of 16 flagged Telugu errors | Gemini + GPT must agree, otherwise kept + audio flag; the other reading is always suggested | audio, or a QC rule by position. Text-only accuracy is about 63%, and reviewers disagree too |
| R2 | **Commas between clauses** | train+dev 12 missed, test 3 | not flagged (an i12 flag gave 93 false alarms for 2 hits) | audio |
| R3 | **Sentence boundaries and question marks from intonation** (`, okay` → `. Okay`, `don't` → `. Don't`, `?` on statements) | train+dev about 5, test 4 | `, okay` is flagged; the rest are left | audio |
| R4 | **Which filler was said** (`ah` → `hmm`, `umm` → `hmm`) | a few | never changed (AUDIO) | audio |

### B. The yardstick is noisy (reviewer labels vs SOP/QC rules)
| # | Issue | Size now | Current handling | What would solve it |
|---|---|---|---|---|
| R5 | **Reviewers skipped QC-required rules**, so correct engine fixes count as false positives | train+dev 66 of 108 FPs; test 22 of 32 | the QC-updated target reports this; re-labelling report (64 rows + a 25-row sample) | QC sign-off on `outputs/relabel_report.xlsx` |
| R6 | **Reviewer changes that contradict the SOP's own examples** (Dysuria, sleep study, Left Hip Replacement, Antral and Body, three june) | about 10 misses | the engine follows the SOP | QC confirmation (OPEN_QUESTIONS §8) |
| R7 | **Reviewers disagree with each other** (17 of 36 duplicate pairs have different verdicts) | – | duplicates kept in one split | clearer reviewer guidelines |
| R8 | **Exact-match scoring**: an engine fix that matches the reviewer's word but not the edit boundary counts as a miss plus an FP | about 8 cases | documented | optional word-level scoring (a measurement change only) |

### C. Waiting on QC answers (`rules/OPEN_QUESTIONS.md` §7–8)
- Capitalising standalone medical adjectives ("cardiac", "neurological"): suggest-only for now.
- Physiotherapy / Weight: the SOP says capitalise, reviewers are split; suggest-only.
- Gujarati joins outside the approved list (`જ`, `તુ`, `ન`, `માટે`).
- Telugu list-comma scope (Q3.2), filler at transcript start/end (Q2.3), honorifics (Q4.5).
- Whether a flagged Telugu `ah` may stay until a reviewer listens (QC said `ah` never stays).
- When Gujarati `ah`/`eh` may stay ("yes, sometimes", no condition given).

### D. Proof and process
| # | Issue | Status |
|---|---|---|
| R9 | **No clean held-out proof** for the current engine: the test split was used at the freeze and again post-freeze | a fresh batch of about 100 rows reviewed under the QC rules is needed; run once, report, no tuning |
| R10 | **Identity on "correct" rows** is below the 97% floor (dev 0.750, train 0.894, test 0.806) | every change found is a QC/SOP code rule the reviewers passed; the floor and the QC rules conflict until the labels are fixed |
| R11 | **GPT is not deterministic** (temperature 0 is rejected with reasoning on): any prompt change shifts unrelated output | prompts versioned; every change measured on train + dev; non-helping changes reverted |
| R12 | **Drug and brand formats** (`{Thioblis A-8}`, `{Amaryl M1}`) need a reference list | flag only (verify on 1mg/Apollo/Netmeds); a brand list would allow code rules |
| R13 | **Review-comment wording** (F1 about 0.40–0.46) and verdict (macro-F1 0.64–0.79) not tuned since Phase 3 | verdict variants tested in i13, current one best on train; comment wording untouched |
| R14 | **Dictionary maintenance**: `scripts/build_medical_terms.py` would overwrite the hand-added terms (anaesthesia, antral, medical adjectives) | re-add them after any rebuild, or move them into the build script |
| R15 | **Nothing committed since dc741d4** (i11–i13, scorer fixes, docs, cap removal, exports) | waiting for the owner |

---

## 8. Parallel workstream: ground-truth audit and the A/B/C formatting engine (30 Nov – 1 Dec; folder `/home/jovyan/aadi`, reviewed 3 Dec 2026)

This is a **second, separate engine ("engine2")**. It answers a different question: how much of the WER gap between 2une and the QC ground truth (GT) is formatting, and can that part be fixed? It shares only `engine/llm.py` and `config.yaml` with the Pulse engine (i01–i13). Sections 1–7 above are about the Pulse engine and are unchanged by it.

The scores are **not comparable** with §3: engine2 reports WER on the 244-row QC sheet; the Pulse engine reports fixed/flagged coverage on the 413-row Batch-1 file.

### 8.1 What is in the folder
`/home/jovyan/aadi` (80 files) is a cleaned copy of `gsheet_analysis/` plus what it needs to run. Every `gsheet_analysis` file present in both places is byte-identical. The exceptions and additions are:

| Item | Content |
|---|---|
| `HANDOFF.md` | full description of the workstream (3 Dec) |
| `docs/NEXT_STEPS_packed_llm_spec.md` | spec for the 54 h run (about 25,000 chunks) |
| `SOP/`, `trial_data/` | source PDFs and the older trial export |
| `sop_engine/data/gsheet/sheet.xlsx` | raw QC sheet, tabs Gujarati and Telugu |
| `sop_engine/gsheet_analysis/` | `gtfix/` (GT audit), `engine2/` (tiers A/B/C), `review/`, reports, workbooks |
| `sop_engine/cache/llm_cache.sqlite` | only the 924 Tier B v2 responses; our cache is the full one |
| `gtfix/review_tab_download.xlsx`, `tools/md_to_pdf.py` | exist only in `aadi` |

Left out of it on purpose: scratch scripts (`engine2/_*.py`), `adjudicate.py`, `score_existing_engine.py`, v1 outputs, agent input text, and the whole Pulse engine.

### 8.2 Timeline
| Date | What was done |
|---|---|
| 30 Nov 10:10–10:24 | QC sheet exported; `extract_pairs.py` → 244 pairs (GU 101, TE 143); `diff_classify.py` → diff hunks |
| 30 Nov 10:34–10:51 | Two independent sub-agent passes labelled every hunk: decidable from text or audio, and is the GT right |
| 30 Nov 10:55–11:38 | Rule prototypes (`rule_harness.py`); GT audit (proposers → code guards → verifiers → adversarial verifier) |
| 30 Nov 11:47–12:13 | engine2 built: Tier A, B, C; first full run (Tier B prompt v1); `adjudicate.py` tried, not used |
| 30 Nov 12:37 | `trial.md`: 10 sample statements checked against the SOP (4 fit, 6 do not) |
| 30 Nov 12:41–13:23 | Case audit → QC "no capital by sentence position" policy; Tier B v2 (`term_type`); final LLM run |
| 1 Dec 03:55–09:06 | GT workbooks, human review of a sample, "Doctor always capital" rule (A18), final rules-only WER, report |
| 1 Dec 09:55–14:06 | Worked WER examples; packed-run spec and `outputs/tierB_packed_handoff.zip` |
| 3 Dec | Folder `/home/jovyan/aadi` assembled with `HANDOFF.md` |

### 8.3 Stage 1: where the WER comes from (244 rows, sheet WER 11.65%)
| Hunk group | Hunks | Share of errors | WER if fixed |
|---|---|---|---|
| Decidable from text, GT right | 140 | 24% | 8.83% |
| Needs audio | 315 | **59%** | 4.77% |
| GT contradicts SOP/RT | 70 | **29%** | 8.31% |

The groups overlap, so the shares do not add up to 100%. The last row triggered the GT audit.

### 8.4 Stage 2: SOP-corrected ground truth
- 4 corrupt rows are excluded (GU-202, TE-009, TE-103, TE-136), leaving **240 usable rows** (GU 100, TE 140).
- 175 proposals went through the code guards, 5 verifier agents, and an adversarial check of the 34 riskiest (8 vetoed). **167 survived.**
- Policy pass: 3 reverted (30 Nov case policy), 15 `doctor` → `Doctor` added (1 Dec) → **179 fixes; 112/240 GT cells (47%) break the SOP** (GU 50, TE 62).
- Fixes by type: joins 47, case 32, spacing 31, revert to the RT form 28, comment not applied 14, end punctuation 9, RT word correction 7, notation 5, others 6.
- Sheet GT vs SOP-corrected GT differ by 3.00% raw / 1.39% lenient. 138 rows carry audio flags.
- **Human review of a sample:** 2 joins correct; **4 wrong, all word or filler identity changes made without audio** (TE-183, TE-034 ×2, GU-200). They were undone in `gt_reviewed.jsonl`.

### 8.5 Stage 3: the three tiers
- **Tier A:** 26 deterministic rules (A01–A27; A19 removed). An edit that changes the spoken projection (`spoken.py`) is blocked.
- **Tier B:** Gemini and GPT propose edits in 6 closed categories (CASE, QUESTION_MARK, LIST_COMMA, BRACKET_FORMAT, JOIN_SUFFIX, SENTENCE_BREAK). An edit is applied only if it passes the guards **and both models make the same token-level change**; otherwise it is a suggestion.
- **Tier C:** flags for a human with the audio. 1,248 flags: 397 possibly misheard, 147 question intonation, 115 standalone filler, 110 missing content, 110 ambiguous `ah`, and others.

Tier B (30 Nov, prompt v2, 244 rows × 2 sides = 488 runs):

| Outcome | 2une side | GT side |
|---|---|---|
| applied | 89 | 65 |
| suggested | 98 | 74 |
| blocked | 225 | 232 |

- 138 of the 154 applied edits are capitalisation. Of all applied edits, 90 match the SOP-corrected GT, 58 do not, 2 have no effect, and 4 are in excluded rows.
- Capitalisations that agree / disagree with the SOP-corrected GT: prompt v1 60 / 95, **v2 83 / 51**. In v2 the model classifies the term type and the code decides the direction.

### 8.6 WER results (240 rows, %)
With the LLM tier, reference = sheet GT (30 Nov):

| Comparison | Raw | Lenient | GU raw | TE raw |
|---|---|---|---|---|
| Baseline | 9.80 | 6.85 | 8.48 | 11.08 |
| Tier A on both sides | 8.47 | 5.95 | 6.53 | 10.34 |
| Tier A + B on both sides | **7.74** | **5.73** | 5.61 | 9.78 |

Rules only, current Tier A with Doctor rule (raw / lenient, broad definition):

| Reference | 2une vs GT | Rules on 2une only | Rules on both |
|---|---|---|---|
| Sheet GT | 9.80 / 6.17 | 10.22 / 6.47 | 8.47 / 5.45 |
| Sheet GT, review applied | 9.79 / 6.13 | 10.21 / 6.43 | **8.42 / 5.40** |
| SOP-corrected GT | 11.30 / 7.25 | 8.83 / 5.61 | 8.83 / 5.61 |
| SOP-corrected GT, review applied | 11.25 / 7.20 | 8.78 / 5.56 | **8.78 / 5.56** |

How to read these:
- **Formatting only 2une against the raw sheet GT raises WER** (9.80 → 10.22), because the GT does not follow the SOP. Their reporting protocol is therefore "rules on both sides".
- "On both sides" also edits the reference. It measures how much of the gap is formatting; it does not show that 2une alone improved.
- There are **two lenient definitions** (6.85 and 6.17 are the same baseline). `evaluate.py` strips sentence punctuation; `review_overrides.py` also strips brackets. Always say which one is used.

For reference, Pulse i13 on its own export, 2une only, against the literal GT (237 eligible rows with a GT, all splits including test; a different row set and target, so not comparable with the tables above): WER 10.73 → **10.17**, CER 4.44 → 4.10 (GU WER 8.41 → 7.89, TE 12.88 → 12.29). Script `scripts/compare_batch1_wer_cer.py`, workbook `outputs/batch1_i13_transcript_comparison.xlsx`.

### 8.7 Decisions recorded in that workstream
| Date | Decision | Where |
|---|---|---|
| 29 Nov | Punctuation around fillers is an audio decision: flag, never edit | all tiers (same as Pulse) |
| 30 Nov | Case never depends on sentence position; medical case follows the term type | A19 removed, Tier B v2, `policy_30nov.py` |
| 1 Dec | `Doctor` / `Doctors` always take a capital D | A18, `policy_30nov.py`; **not in Tier B** |
| 1 Dec | Word or filler identity never changes without audio | `review_overrides.py` |

### 8.8 Verified on 3 Dec (on a scratch copy; `aadi` not modified, no model calls)
| Check | Result |
|---|---|
| Rebuild `gt_fixed_pre_policy`, `gt_fixed`, `gt_reviewed`, `_wer_review.txt` | all byte-identical |
| Tier A on 244 × 2 texts | 0 spoken-projection changes, idempotent on all |
| `results.jsonl` (488 runs) | 0 spoken-projection changes; applied/suggested/blocked and 1,248 flags as reported |
| LLM spend | v2 $5.01 (as reported). **v1 cost another $4.50, not mentioned in `HANDOFF.md`**. Total project spend is now **$55.54** |
| API keys from `.env` inside `aadi`, `gsheet_analysis`, `outputs` files | none found (raw-byte search; zip contents not unpacked) |
| Packed run (spec T1–T6) | **not started**: no `tier_b_packed.py` or `run_packed.py` exists, Tier B is still v2 |

A later check from cache ($0): 460/488 runs complete with the same final text and applied edits, 441 identical in every field; the 28 Doctor runs need the API (`handoff.md` §7e).

Taken from the handoff and not re-run: latency and cost projections, and the agent verdicts.

### 8.9 Conflicts between the two engines (need a decision; nothing was changed)
| # | Topic | Pulse engine (i13) | engine2 | To decide |
|---|---|---|---|---|
| X1 | Capital at sentence start | SENT_START_CAP applies it (RT p5): `. tablet` → `. Tablet` | never (30 Nov policy) | does the 30 Nov policy replace RT p5? |
| X2 | `doctor` | in the keep-lowercase list of `medical_terms.yaml`; `doctor` and `Doctor` both left as typed in the code-only check. The 413-row export has 23 `doctor` and 3 `Doctor`, the same as the input | always `Doctor` (1 Dec) | confirm, then update the dictionary |
| X3 | Gujarati `ah` / `eh` | not an error (QC 29 Nov), left as typed | A13 `eh` → `uh`, A14 mid-sentence `ah` → `uh` | contradicts both QC 29 Nov and the review principle "no filler change without audio" |
| X4 | Telugu `ah` | judged, changed to ఆ/uh if two models agree | never changed, flag only; the reviewer marked `ah` → `ఆ` wrong (TE-183) | supports making R1 flag-only |
| X5 | `physiotherapy` | suggest-only | capitalised (drug class/therapy) | open QC question, §7 C |
| X6 | Laterality / anatomy in a name | follows the SOP examples ("Left Hip Replacement") | keep lowercase (`laterality`, `anatomy_in_procedure`) | confirm (R6) |

### 8.10 New challenges and open issues
| # | Issue | Status |
|---|---|---|
| R16 | **Test split exposed.** By exact 2une text, 47 of the 244 audit rows (GU 20, TE 27) are in our locked test split, and 49 are in dev; their GTs were read while building the rules and the corrected GT | engine2 numbers are in-sample. It removes any remaining held-out value of those test rows: a fresh batch is needed for both engines (R9) |
| R17 | **Confidentiality.** SOP/RT text was read by chat sub-agents, and SOP PDFs sit in `aadi/SOP` and `outputs/tierB_packed_handoff.zip` (world-readable file mode in `aadi`) | the brief allows the SOP only at the LiteLLM endpoint; the owner should confirm this was acceptable and not share the zip |
| R18 | **Not git-ignored:** `gsheet_analysis/docs/*.txt` (SOP/RT text), `data/gsheet/`, `pairs.jsonl` | untracked now; a `git add .` would commit them. Add to `.gitignore` before any commit |
| R19 | **Tier B would undo the Doctor rule** (prompt and guard still say lowercase); 28 of 488 runs affected | spec item T1 |
| R20 | **Mixed snapshot:** `results.jsonl` and `report.txt` are from before A18 while `gt_fixed` is after it. The `report.txt` baseline against the corrected GT is 11.15; the current one is 11.30 | re-run `run.py`, then `evaluate.py` |
| R21 | Report and handoff disagree: the report says Tier B was **dropped**, the handoff plans to **scale it to 54 h** (about $205, or $100 with the Batch API) | owner decision |
| R22 | 58 applied capitalisations disagree with the corrected GT; 28 RT reverts and 7 RT word corrections changed words without audio | human adjudication |
| R23 | Scaling: Gemini rate limit unknown; packing 20 chunks per call is unproven | acceptance test in spec §6 before the production run |
| R24 | Human review covered only 6 changes, so the 47% figure rests mainly on LLM agents plus guards | extend the review |

### 8.11 Suggested order of work
1. Get answers on X1–X4: they decide which rules are right in both engines.
2. Fix `.gitignore` (R18) before anything is committed.
3. Settle R21. If Tier B is scaled: T1, then the acceptance test, then the pilot.
4. Use the 179 GT fixes as input to the QC re-labelling (R5), after review.
5. Review a fresh batch as held-out proof (R9, R16).

---

## 9. The live tracker and the client's Pulse LLM Check ruleset (4–8 Dec 2026)

Paths in this section are relative to `SOP_live_tracker/` (the service next to `sop_engine/`). The full write-up is `SOP_live_tracker/docs/PULSE_CHECK.md`.

### 9.1 The live tracker (4 Dec)
- The engine was wrapped in a long-running FastAPI service. The platform calls it when an annotator submits a transcript. It returns issues the annotator accepts or rejects, a corrected text, and stores the decisions and the final text.
- There are two tiers. The **code tier** runs the deterministic rules in a process pool and answers in 0.14–0.5 s. The **full tier** adds the LLM stages in a thread pool. It de-duplicates checks already running and caches results in SQLite, keyed on `engine_version` + language + text. The full tier took 28 s (p50) and cost about $0.027 per check.
- Endpoints: `/v1/check`, `/v1/checks/{id}` (long-poll), `/v1/checks/{id}/decisions`, `/v1/prefetch`, `/v1/stats`, `/v1/info`, `/healthz`, `/readyz`, plus a reference review panel at `/ui`.
- The engine is vendored into `SOP_live_tracker/sop_engine/`. It shipped as `SOP_live_tracker_20261204.zip`, with no `.env` and no `data/`.

### 9.2 The client ruleset document (8 Dec)
The user added `example_shot_learning_examples/Pulse LLM Check.md`, the client's ruleset. It has:
- 60 numbered rules: C1–C12 capitalisation, P1–P8 punctuation, S1–S7 spelling, D1–D18 double representation and number formats, F1–F5 fillers, W1–W8 spacing/joins/script, T1–T2 tags;
- each rule rated Major, Minor or Check;
- a "Do NOT flag" list;
- a reply format (`Fix (N)` / `Please confirm (N)` / `Corrected transcript`) and a CSV batch mode;
- 39 worked examples.

**Decision:** the document is the authority for the live tracker. It is newer than the QC answers of 29 Nov, so it wins where they conflict (§9.6). The older engine is unchanged and can still be selected.

### 9.3 What was built (`service/pulse_check/`)
| file | what |
|---|---|
| `Pulse_LLM_Check.md` | run-time copy of the document; a test checks it matches the original |
| `ruledoc.py` | parses the rule tables (id, severity, category) and maps Check rules to `listen`/`flag`/`suggestion` |
| `numbers.py` | number words to digits (English, Gujarati 1–99 with variants, Telugu): "six fifty" → 650, "one forty by ninety" → 140/90, બે હજાર ઓગણીસ → 2019. If unsure it returns nothing, and the issue becomes a confirm item |
| `rules.py`, `lexicon.py` | code tier: one check per rule family, on the original text; protected spans (pairs, tags, URLs); word lists from the document, plus a few unambiguous additions |
| `core.py` | overlap resolution (Major before Minor, then rule priority, then text order), corrected text, API issues, `review_text` in the document's format |
| `llm_check.py` | LLM tier: the document + a JSON contract as the system prompt; the code tier's issues are sent as "already reported"; Gemini at temperature 0; prompt version `pulse_llm_check_v1_<doc hash>` |
| `examples.py`, `tests/test_pulse_check.py` | the 39 worked examples parsed into tests, plus idempotency, do-not-flag, guard and fake-LLM tests |
| `scripts/batch_check.py` | CSV batch mode from the document's §1b |

Wiring:
- `SOP_TRACKER_RULESET=pulse_check` (the default) or `engine`;
- `SOP_TRACKER_CHECK_MODEL` (default `gemini`);
- `engine_version` hashes `pulse_check/`;
- results gain `ruleset`, `review_text`, `llm.added_issues` and `llm.rejected_by_guards`;
- the API version is now 1.1.0.

**Guards on LLM fixes.** An LLM fix is dropped unless:
- the rule exists;
- its `before` text is found in the transcript;
- the spoken words are unchanged (only W7/W8 transliteration and S1–S3/S7 respelling are exempt);
- the change has the shape of its rule;
- it does not overlap a code-tier issue (the code wins).

Check rules are never applied. Confirm items that offer only a native-script spelling variant are dropped.

### 9.4 Results
| check | result |
|---|---|
| 39 worked examples, code tier | 38/39 exact (corrected text, counts, severities, categories). Example 35 (`રમેશ` → `Ramesh`) needs the LLM |
| 39 examples, code + LLM (live) | 39/39 exact; the LLM added only the Example 35 fix; $0.70 |
| 321 Batch-1 train+dev rows (test rows not used), code tier | 0 crashes; idempotent on every row; 0.5 ms mean, 6.5 ms max |
| 40 dev rows, code + LLM (live) | ≈ $0.017 per check; $0.70 |
| live service on a spare port, full tier | `complete`/`full`, `llm.status ok`, 1 guarded LLM fix added; no key-like strings in the log |
| tests | 107 passed, 1 skipped (Example 35), also from the unzipped package |

### 9.5 Problems met and how they were handled
| problem | fix |
|---|---|
| 34/321 rows not idempotent: when `ah` had no comma, the Major F1 fix (`ah`→`uh`) overlapped the Minor P1 comma, so the comma only came on a second pass | a single filler's comma became a zero-width insert after the word; a run of fillers (`ah ah`) is normalised and punctuated in one fix that takes precedence over F1 |
| `{23mm X 20mm X 20mm}`: only the first unit got its space | the "drug name before the dose" skip now needs a word of 3+ letters, so it no longer matches `mm` |
| `[two fifty]{250}unit` became `Unit` | a glued word is capitalised only when `{ }` holds capitals (`MR Angio`), not digits |
| `Thakkar ને` became only a Check, although the document joins a name + ને | a capitalised word mid-sentence that is not a known term counts as a name and is joined (W3); `sir ને` and `Diabetes ને` stay Checks (W5) |
| First live dev run: wrong LLM fixes got through (a Gujarati verb pulled into the MRI pair, a verb joined to ભઈ, `Hemoglobin` lowercased, W7 used for plain capitalisation) | rule-shape guards: capitalise rules only capitalise, C8–C10/F2 only lowercase, W7/W8 must remove native script, W4 needs an English-letter name, no rule may move native words into or out of a pair. Each of the four is now rejected |
| The engine LLM client read keys from its own env-file path | the batch script and the live tests set `llm.env` from the environment, as the service does; only variable names are printed |

### 9.6 Where the document overrides the QC answers of 29 Nov
| topic | Pulse LLM Check (tracker default) | engine / QC 29 Nov |
|---|---|---|
| name + honorific | joined: `Sufiyanભાઈ` (W4, "client update") | kept apart |
| `ah` / `eh` | → `uh` (F1, Major); after a question → Check for the yes-word | Gujarati `ah`/`eh` kept as fillers |
| first English word of a sentence | capital (C1) | not enforced |
| medical capitals | the document's lists; ambiguous words → Check (C7) | engine dictionary |
| `Dr.`, left/right, physiotherapy | `Doctor` (T2); lowercase mid-sentence (C9); Physiotherapy capital (C3) | see §8.9 X2, X5, X6 |

### 9.7 Deliverable, spend, open points
- **Deliverable:** `SOP_live_tracker_20261208.zip`, 82 files. It contains no `.env`, `data/`, `cache/` or `.sqlite`, and a check for API-key patterns passed. Nothing is committed.
- **Spend:** $1.40 for the live runs; the total is now about $56.94.
- **Open points:**
  1. Confirm with QC that the document replaces the conflicting 29 Nov answers (§9.6) everywhere, not only in the tracker.
  2. The code tier's medical lists are the document's lists plus a few additions. Anything else is left to the LLM, so the coverage of unlisted terms rests on the LLM and its guards.
  3. The LLM still makes some debatable calls that pass the guards (for example `irregular Period`, `{CT Scan}`). A larger dev review, or a fresh batch, is needed before quoting a precision figure.
  4. The local LLM cache `sop_engine/cache/llm_cache.sqlite` now holds dev transcripts from these runs. Keep it private (it is excluded from the zip).
  5. Keep the two copies of the document identical when the client updates it.

