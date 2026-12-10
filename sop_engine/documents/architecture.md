# Architecture

This document has three parts. Parts 1 and 2 describe the Pulse engine; part 3 describes a separate engine.

1. **The build pipeline**: how the engine was made, evaluated and frozen (phases 1–5), then updated after the freeze to the QC sign-off (i07–i13).
2. **The runtime engine**: what happens to one transcript.
3. **engine2** (`gsheet_analysis/`): the ground-truth (GT) audit and the three-tier formatting engine, and how it relates to the Pulse engine.

The whole story, with the scores at every stage, is in `history.md` (engine2: §8).

All paths are relative to `sop_engine/`.

---

## 1. Overall workflow (build → run)

```mermaid
flowchart LR
    subgraph IN[Inputs]
        X[Batch-1 sheet<br/>trial_data/Batch1_QC_reviews_GU_TE_clean.xlsx<br/>2une_transcripts · ground_truth · reviewer_comment · verdict]
        S[SOP PDF + Retraining PDF<br/>SOP/]
        E[.env<br/>keys + endpoints]
    end
    subgraph P1[Phase 1 · setup]
        SM[scripts/smoke_test.py<br/>model discovery] --> LLM[engine/llm.py<br/>cache · retries · spend tracking]
    end
    subgraph P2[Phase 2 · data & rules]
        EX[scripts/extract_docs.py] --> RB[rules/rulebook.yaml<br/>84 rules + CONFLICTS.md]
        DS[eval/dataset.py<br/>rows, exclusions, splits 60/20/20] --> LD[eval/label_diffs.py<br/>SOP vs AUDIO hunks → sop_target]
        LD --> SEV[scripts/learn_severity.py<br/>rules/severity.yaml]
        LD --> BL[eval/baseline.py<br/>identity, code-only]
    end
    subgraph P3[Phase 3 · engine v1]
        FS[scripts/build_fewshots.py<br/>train few-shots] --> ENG[engine/pipeline.py]
        CAL[scripts/calibrate_judge.py<br/>judge veto list] --> ENG
        POL[scripts/learn_apply_policy.py<br/>rules/apply_policy.yaml] --> ENG
    end
    subgraph P4[Phase 4 · optimisation on dev]
        RUN[eval/run_engine.py] --> CMP[eval/compare.py<br/>keep rule] --> LOG[experiments/LOG.md]
        CMP -. one change .-> RUN
    end
    subgraph P5[Phase 5 · freeze & deliver]
        FR[experiments/FROZEN] --> TEST[test run once] --> XL[outputs/batch1_engine_output.xlsx]
    end
    subgraph P6[Post-freeze · QC sign-off i07–i13, train + dev only]
        QCS[QC decision sheet<br/>29 Nov 2026] --> QCR[engine/qc_rules.py<br/>rules/rulebook.yaml]
        QCR --> RT2[scripts/rule_table.py<br/>per-rule fixed / flagged / missed / FP]
        QCR --> BA[scripts/qc_before_after.py<br/>scripts/relabel_report.py]
        QCR --> SAFE[tests/test_qc_rules.py<br/>scripts/check_spoken_safety.py]
    end
    X --> DS
    S --> EX
    E --> LLM
    RB --> LD
    LLM --> LD
    LD --> FS
    LD --> CAL
    ENG --> RUN
    LOG --> FR
    FR --> QCS
```

### Data flow and the splits

```mermaid
flowchart TD
    A[413 rows] --> B{exclusions}
    B -->|bad_audio 4, not rated 1, empty input 1,<br/>no GT 4, GT of another clip 1| EXC[data/excluded.jsonl · 11]
    B --> C[402 scorable rows<br/>duplicates grouped]
    C -->|seed 1729, group-aware,<br/>stratified by language × verdict| TR[train 242]
    C --> DV[dev 79]
    C --> TS[test 81 · LOCKED]
    TR -->|few-shots, severity, apply policy,<br/>judge calibration, shape checks| ART[learned artefacts in rules/]
    DV -->|optimisation loop only| OPT[iterations i01–i06,<br/>post-freeze i07–i13]
    TS -->|once, after experiments/FROZEN| FIN[final_test]
```

Rules that keep the splits apart:

- The test split cannot run without `--final` plus `experiments/FROZEN`.
- `scripts/check_leakage.py` fails if any 6-gram of a dev or test transcript appears in `prompts/`, `rules/` or `engine/`.

### How the scoring target is built (Phase 2)

```mermaid
flowchart LR
    I[annotator input] --> AL[token alignment<br/>eval/align.py]
    G[reviewer ground truth] --> AL
    AL --> H[diff hunks]
    H --> HE{heuristics<br/>eval/label_diffs.py}
    HE -->|428 decided| L[labelled hunks]
    HE -->|130 unclear| GL[GPT labeler<br/>prompts/labeler_v001.md] --> L
    L -->|SOP| KEEP[apply reviewer change]
    L -->|AUDIO| REV[revert to annotator text]
    L -->|MIXED| SOPT[apply only SOP part]
    KEEP --> T[sop_target]
    REV --> T
    SOPT --> T
    T -->|+ whitespace/bracket code rules| TC[sop_target_clean<br/>primary target]
```

---

## 2. Runtime engine: one transcript

```mermaid
flowchart TD
    IN[2une transcript + language] --> N1["① code normalizer · engine/normalizer.py<br/>always applied, deterministic"]
    N1 --> FL["①a filler lexicon · engine/fillers.py<br/>①b medical dictionary · engine/medterms.py"]
    FL --> QC["①c QC code rules · engine/qc_rules.py (29 Nov 2026)<br/>suffix/bracket/postposition joins, honorific + number splits,<br/>dictionary list commas, Telugu ah/eh → uh, Gujarati final filler '.',<br/>date spoken-side case, small numbers as words, bracket glue"]
    QC -- "Telugu reply-position ah<br/>(one occurrence marked ⟦ah⟧)" --> QJ["ah judge · prompts/gemini_ah_judge_v001.md<br/>Gemini + GPT must agree (ah_judge_vote)<br/>yes → ఆ · hesitation → uh · else kept + audio flag"]
    QC -- "Gujarati reply-position ah / huh" --> QG["Gemini judge: 'yes' reply?<br/>yes → હા · else unchanged + suggestion"]
    QJ --> QC
    QG --> QC
    QC --> G["② Gemini · language & script<br/>prompts/gemini_lang_script_v003.md<br/>+ linter hints + train few-shots"]
    G --> GU1{"guards<br/>engine/guards.py + shapes.py"}
    GU1 --> PO1{"apply policy<br/>rules/apply_policy.yaml"}
    PO1 -- apply --> P["③ GPT · formats & heuristics<br/>prompts/gpt_format_heuristics_v004.md<br/>+ drug flags"]
    PO1 -- advisory --> SUG[(suggestions)]
    P --> GU2{guards}
    GU2 --> PO2{apply policy}
    PO2 -- advisory --> SUG
    PO2 -- apply --> J["④ Gemini judge (was Sarvam)<br/>yes/no check per vetoable edit<br/>prompts/sarvam_judge_v001.md"]
    J -- no / no answer --> DROP[(edit dropped)]
    J -- yes --> SC["judge scan: English words<br/>still in Indic script<br/>prompts/sarvam_scan_v001.md"]
    SC -- found --> RT["⑤ ≤1 retry of Gemini with those hints<br/>→ guards → policy → judge (no further scan)"]
    SC -- none --> WT
    RT --> WT["⑥ whole-text content check<br/>(drop LLM edits from the end until it passes)"]
    WT --> N2["⑦ code normalizer again"]
    N2 --> AF["⑦b audio flags · engine/qc_rules.py<br/>filler punctuation (QC D1-D3), judge-rejected list commas,<br/>', okay' sentence boundary, undecided Telugu ah<br/>never applied, severity minor"]
    AF --> OUT
    N2 --> RW["⑧ review_writer · engine/review_writer.py"]
    N2 --> VD["⑨ verdict · engine/verdict.py + rules/severity.yaml"]
    RW --> OUT[corrected text · review lines · suggestions · flags · verdict · edit log]
    VD --> OUT
    SUG --> OUT
```

### Who owns what

| owner | rules | can change text? |
|---|---|---|
| code | 19 code rules: whitespace, brackets, decimals, X, units in braces, filler case and spelling (`rules/filler_lexicon.json`), sentence caps, `।` → `.`, date/time braces, `<is>` format. Plus the QC code rules (`engine/qc_rules.py`): approved joins, honorific and number-word splits, dictionary list commas, Telugu `ah`/`eh` → `uh` mid-sentence, dictionary casing (`rules/medical_terms.yaml`), and the certain cases of DATE_SPOKEN_CASE, NUM_UNDER3_WORDS and BRACKET_PAIR_SPACING. Gujarati `ah`/`eh` are never touched (QC: not an error) | always, through the guards |
| Gemini | 17 language/script rules | only rules marked `apply` in the policy |
| GPT | 42 format/heuristic rules | only rules marked `apply`; DRUG_SPELLING is a flag only |
| judge (Gemini since the QC sign-off; Sarvam before) | none | never edits on its own; vetoes LLM edits. Telugu reply-position `ah`: Gemini and GPT must agree; Gujarati reply-position `ah`/`huh`: Gemini |
| audio | 6 | never (out of scope) |

### The guard chain (every LLM edit, in this order)

```mermaid
flowchart LR
    E[proposed edit<br/>rule_id · before · after · occurrence · confidence] --> A{valid JSON dict?}
    A --> B{rule_id in rulebook<br/>and owned by this stage?}
    B --> C{"confidence ≥ 0.6?"}
    C --> D{"before ≤ 120 chars, found,<br/>unambiguous, on word boundaries?"}
    D --> F{"rule shape OK?<br/>engine/shapes.py"}
    F --> S{"not lower-casing<br/>a sentence start?"}
    S --> K{"content preserved?<br/>Indic skeleton · numbers · &lt;is&gt;"}
    K --> OK[kept]
    A & B & C & D & F & S & K -. fail .-> R[rejected + reason logged]
```

What each rule family's shape check (`engine/shapes.py`) allows:

| family | allowed change |
|---|---|
| case (CAPS_*, LOWER_NON_MEDICAL, DATE_SPOKEN_CASE) | letter case only |
| joins (SUFFIX_JOIN_*, TELUGU_U_SUFFIX) | remove one space only. Native joins use only થી માં ને નો ની નું ના નાં. Name + honorific stays separate. Never glue English after Indic or a digit. |
| split (SPLIT_EXCEPTIONS, BRACKET_PAIR_SPACING) | insert spaces only |
| punctuation (COMMA_LIST, QUESTION_MARK, SENTENCE_BOUNDARY, FILLER_PUNCT) | punctuation only. COMMA_LIST may only insert commas, QUESTION_MARK may only add `?`, SENTENCE_BOUNDARY may only insert `.`. FILLER_PUNCT needs a filler in the span. |
| fillers | `ah`/`eh` → `uh`; non-SOP filler → its fixed SOP spelling; `ah`/`huh` → ఆ / હા / हां |
| script (ENGLISH_*, PROPER_NOUN_ENGLISH) | an Indic-typed word → Latin letters that **sound the same** (consonant-skeleton match ≥ 60), keeping any suffix. This blocks translation. |
| formats (bracket, number, date, units, DOUBLE_REP_*) | spoken words unchanged and brackets actually changed. A new `[spoken]{n}` must equal the value of the spoken number words (en/gu/te). |
| NUM_UNDER3_WORDS | digit → English word of the same value, only next to English context; or `[three]{3}` → `three` |
| spelling (SPOKEN_SIDE_VERBATIM, BRAND_FORMAT) | respell only inside its own bracket side: same first letter, similarity ≥ 70 (or `not` → `nought`) |
| constraint rules (keep dialect, keep repeats, no translation, DRUG_SPELLING, …) | never |

### Judge design

- Since the QC sign-off the judge is Gemini through the LiteLLM proxy (`config.yaml: judge_model`). Before that it was Sarvam, whose endpoint is **not** the LiteLLM proxy; the SOP may only be sent to LiteLLM, so the judge prompt never contains SOP or rulebook text either way. It only gets the transcript, the change, and a factual question written by code (`engine/stages.py::check_question`).
- One call per question; the answer comes back as `{"reason", "answer"}`. Asking for the reason first improves consistency.
- It fails closed: an unanswered check counts as a reject.
- Only the edits listed in `config.yaml: judge_veto_rules` are judged. These were chosen by calibrating on train.
- **Telugu `ah` judge** (`engine/stages.py::ask_ah`, `prompts/gemini_ah_judge_v001.md`): the one `ah` in question is marked ⟦ah⟧ in the transcript, so the judge knows which occurrence is meant. It answers `yes` / `hesitation` / `unsure`. Every model listed in `config.yaml: ah_judge_vote` (now Gemini and GPT) must give the same answer; otherwise the `ah` is kept as typed and returned as an audio flag offering both readings. On 40 train cases: Gemini alone 26 right / 14 wrong, both agreeing 16 right / 5 wrong / 19 flagged. When an `ah` is changed, the other reading is always added as a suggestion.
- Gujarati reply-position `ah`/`huh` uses the yes/no judge with the occurrence marked the same way.

### Outputs per row

```json
{"text": "...corrected...", "edits": [{"rule_id", "before", "after", "char_start", "stage"}],
 "review": ["combined word - દિવસથી"], "suggestions": ["Caps - Sugar (advisory)"],
 "suggestion_edits": [...], "flags": [{"drug", "reason"}], "verdict": "minor",
 "audio_flags": [{"rule_id", "before", "after", "severity": "minor", "reason"}], "audio_flag_lines": ["flag (audio, minor) - umm, కానీ: ..."],
 "guard_reverts": 3, "cost_usd": 0.022, "latency_s": 10.4,
 "log": {"rejected": [...], "judge": [...], "retry": [...]}}
```

### How the engine is scored (eval/metrics.py)

```mermaid
flowchart LR
    G[reviewer SOP hunks] --> B{QC bucket<br/>eval/metrics.py::bucket}
    B -->|code / llm| PR[precision · recall · fix rate]
    B -->|audio_flag| AFS[audio-flag coverage<br/>not in P/R]
    B -->|not_error<br/>gu ah/eh, honorific glue,<br/>undecided joins| X[ignored]
    E[engine output + suggestions + flags] --> CV{each error fixed,<br/>or suggested / flagged at its place?}
    PR --> CV
    AFS --> CV
    CV --> COV[coverage = headline metric<br/>+ false-alarm counts]
```

- A suggestion or flag counts by the change it adds on top of the engine output (fixed on 30 Nov 2026: a flag that proposed exactly the reviewer's change used to be dropped).
- The reference verdict ignores QC "not an error" items.
- Per-rule table: `python scripts/rule_table.py <dev_run> <train_run> <name>` → `experiments/<name>_rule_table.md`.

---

## 3. engine2: ground-truth audit and formatting tiers (`gsheet_analysis/`)

A clean copy with its own manual is in `/home/jovyan/aadi` (`HANDOFF.md`). Scores, checks and open issues: `history.md` §8. Paths in this part are relative to `gsheet_analysis/` unless they start with `engine/` or `data/`.

### How the two engines relate

```mermaid
flowchart LR
    SOP[Pulse SOP + Retraining doc] --> PE[Pulse engine<br/>engine/pipeline.py]
    SOP --> E2[engine2<br/>engine2/run.py]
    B1[Batch-1 file, 413 rows] --> PE
    GS[QC Google Sheet, 244 rows<br/>data/gsheet/sheet.xlsx] --> E2
    LC[engine/llm.py + config.yaml<br/>cache, retries, spend] --> PE
    LC --> E2
    PE --> PO[corrected text, comments,<br/>suggestions, audio flags, verdict]
    E2 --> EO[formatted text, suggestions,<br/>flags, WER]
    B1 -. "same 2une text for 239 of 244 rows<br/>(47 in our test split)" .- GS
```

| | Pulse engine (i13) | engine2 |
|---|---|---|
| Question | which SOP errors can be fixed or flagged | how much of the WER gap is formatting |
| Input | one 2une transcript | 2une **and** GT, each processed separately |
| Score | fixed / flagged coverage against reviewers | WER, engine on both sides |
| Rules | 84 rulebook rules, code and LLM | 26 code rules (Tier A) |
| LLM edits | Gemini then GPT, apply policy, Gemini judge | Gemini and GPT on the same text; applied only if both agree |
| Spoken-word guard | rule shapes, content skeleton, whole-text check (`engine/guards.py`) | spoken projection must not change (`spoken.py`) |
| Verdict and review comments | yes | no |

### Building the corrected ground truth

```mermaid
flowchart LR
    SH[data/gsheet/sheet.xlsx] --> XP[extract_pairs.py<br/>pairs.jsonl · 244 rows]
    XP --> DC[diff_classify.py<br/>hunks.jsonl]
    DC --> RV[2 agent review passes<br/>merge_reviews.py<br/>hunks_labelled.jsonl]
    XP --> RH[rule_harness.py<br/>rule prototypes → Tier A]
    RV --> BI[gtfix/build_inputs.py]
    BI --> PR[5 proposer agents<br/>175 edits]
    PR --> GD[gtfix/apply.py<br/>code guards]
    GD --> VF[5 verifier agents]
    VF --> AD[adversarial check<br/>34 riskiest, 8 vetoed]
    AD --> AF[apply.py --final<br/>167 changes<br/>gt_fixed_pre_policy.jsonl]
    AF --> PO[gtfix/policy_30nov.py<br/>3 reverted, 15 Doctor added]
    PO --> GF[gt_fixed.jsonl<br/>179 fixes]
    GF --> RO[gtfix/review_overrides.py<br/>4 human 'wrong' verdicts undone]
    RO --> GR[gt_reviewed.jsonl]
```

The agents were chat sub-agents: their inputs and outputs are saved, but the step itself is not scripted. 4 corrupt rows are excluded from WER (240 left).

### Runtime: one transcript

```mermaid
flowchart TD
    T[transcript<br/>2une or GT] --> A[Tier A · tier_a.py<br/>26 rules in fixed order]
    A --> AG{spoken projection<br/>unchanged?}
    AG -->|no| BL[edit blocked<br/>GUARD_BLOCKED flag]
    AG -->|yes| AT[Tier A text]
    AT --> GM[Gemini<br/>edits + flags]
    AT --> GP[GPT<br/>edits + flags]
    GM --> CK[check: closed category, unique span,<br/>projection, filler and case guards]
    GP --> CK
    CK -->|fail| RJ[b_rejected]
    CK -->|pass| TK[atoms: token-level changes]
    TK --> BO{both models made<br/>the identical change?}
    BO -->|no| SG[b_suggestions<br/>not applied]
    BO -->|yes| RC[projection re-check] --> FN[final text]
    FN --> TC[Tier C · tier_c.py<br/>code flags]
    GM --> FL[LLM flags]
    GP --> FL
    TC --> OUT[results.jsonl record]
    FL --> OUT
    BL --> OUT
    RJ --> OUT
    SG --> OUT
    FN --> OUT
```

- **Tier B categories (closed):** CASE, QUESTION_MARK, LIST_COMMA, BRACKET_FORMAT, JOIN_SUFFIX, SENTENCE_BREAK. For CASE the model names the term type and the **code** decides the direction. Prompt `engine2-tierB-v2`.
- **Record:** `id, lang, src, input, tierA, final, a_edits, a_blocked, b_edits, b_suggestions, b_rejected, flags, errors`.
- **Today:** one transcript per call, and the two models run one after the other.

### Scoring

```mermaid
flowchart LR
    R1[results.jsonl<br/>2une side] --> EV[engine2/evaluate.py]
    R2[results.jsonl<br/>GT side] --> EV
    GF[gt_fixed.jsonl] --> EV
    EV --> W[raw + lenient WER,<br/>per-rule effect, row WER]
    GR[sheet GT + gt_fixed<br/>± review overrides] --> RO[gtfix/review_overrides.py<br/>runs Tier A itself]
    RO --> WR[_wer_review.txt<br/>rules-only table]
```

The two scripts define lenient WER differently (the second also strips brackets). `results.jsonl` predates the 1 Dec Doctor rule, while `gt_fixed.jsonl` includes it: re-run `run.py` before `evaluate.py`.

### Planned, not built: packed run for 54 h (about 25,000 chunks)

```mermaid
flowchart LR
    C[chunks] --> A[Tier A, local] --> P[packs of 20<br/>one language each]
    P --> G[Gemini · 16 calls open]
    P --> O[GPT · 16 calls open]
    G --> M{every id returned?}
    O --> M
    M -->|no| F[single-chunk fallback<br/>for that model] --> AP
    M -->|yes| AP[same guards + agreement]
    AP --> TC[Tier C] --> OUT[results.jsonl<br/>resumable]
```

The spec is `/home/jovyan/aadi/docs/NEXT_STEPS_packed_llm_spec.md`. It changes the shared `engine/llm.py` (per-model limits, 429 handling), so the Pulse tests must be re-run if it is built. The report says Tier B was dropped, so scaling it needs an owner decision first.

### Where the engines disagree (undecided; nothing changed in either)

| Topic | Pulse engine | engine2 |
|---|---|---|
| Latin word at sentence start | capitalised (RT p5) | case never depends on position |
| `doctor` | left as typed | always `Doctor` (Tier A; Tier B still says lowercase) |
| Gujarati `ah` / `eh` | not an error, left | `eh` → `uh`, mid-sentence `ah` → `uh` |
| Telugu `ah` | changed if both judge models agree, else flagged | flag only |
| `physiotherapy` | suggest-only | capitalise |
| Laterality / anatomy in a name | follows the SOP examples | lowercase |

Do not chain the two engines until these are settled: they apply different rules, so the result would depend on the order.
