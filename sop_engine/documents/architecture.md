# Architecture

This document has two parts:

1. **The build pipeline**: how the engine was made, evaluated and frozen (phases 1–5).
2. **The runtime engine**: what happens to one transcript.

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
        SM[scripts/smoke_test.py<br/>model discovery] --> LLM[engine/llm.py<br/>cache · retries · budget]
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
    X --> DS
    S --> EX
    E --> LLM
    RB --> LD
    LLM --> LD
    LD --> FS
    LD --> CAL
    ENG --> RUN
    LOG --> FR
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
    DV -->|optimisation loop only| OPT[iterations i01–i06]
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
    FL --> QC["①c QC code rules · engine/qc_rules.py (29 Nov 2026)<br/>suffix/bracket/postposition joins, honorific + number splits,<br/>dictionary list commas, Telugu ah → uh, Gujarati final filler '.'"]
    QC -- "reply-position ah / huh" --> QJ["Gemini judge: 'yes' reply?<br/>te: ఆ or uh · gu: હા or unchanged"]
    QJ --> QC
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
    N2 --> AF["⑦b audio flags · engine/qc_rules.py<br/>filler punctuation (QC D1-D3), clause commas<br/>never applied, severity minor"]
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
| code | 19: whitespace, brackets, decimals, X, units in braces, `ah`/`eh` → `uh` (gu), filler case, sentence caps, `।` → `.`, date/time braces, `<is>` format | always |
| Gemini | 17 language/script rules (+ Telugu `ah`) | only rules marked `apply` in the policy |
| GPT | 42 format/heuristic rules | only rules marked `apply`; DRUG_SPELLING is a flag only |
| judge (Gemini since the QC sign-off; Sarvam before) | none | never edits on its own; vetoes LLM edits and decides reply-position `ah`/`huh` |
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
| split (SPLIT_EXCEPTIONS) | insert spaces only |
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

### Outputs per row

```json
{"text": "...corrected...", "edits": [{"rule_id", "before", "after", "char_start", "stage"}],
 "review": ["combined word - દિવસથી"], "suggestions": ["Caps - Sugar (advisory)"],
 "suggestion_edits": [...], "flags": [{"drug", "reason"}], "verdict": "minor",
 "audio_flags": [{"rule_id", "before", "after", "severity": "minor", "reason"}], "audio_flag_lines": ["flag (audio, minor) - umm, కానీ: ..."],
 "guard_reverts": 3, "cost_usd": 0.022, "latency_s": 10.4,
 "log": {"rejected": [...], "judge": [...], "retry": [...]}}
```
