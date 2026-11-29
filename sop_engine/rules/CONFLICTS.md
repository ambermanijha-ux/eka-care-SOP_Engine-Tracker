# Rule conflicts

Precedence: **Retraining (RT, Nov 27 2026, from QC) > SOP**. The Batch-1 ground truth (GT) is the
scoring target, so where GT disagrees with RT the engine follows RT and this costs it score. Each
such case is listed so the effect can be quantified.

## A. SOP vs Retraining (doc vs doc)

| # | Topic | SOP says | RT says | Engine follows |
|---|---|---|---|---|
| A1 | Filler set | p6 lists 7 (hmm, umhm, uhuh, huh, tch, uh, umm); **p9 lists only 6 (no `umm`)** | exactly 7 incl. `umm`; `ah`/`eh` → `uh` | RT: 7 sounds |
| A2 | Filler case | silent | always lowercase (`Umm.` → `umm.`) | RT (code: FILLER_LOWERCASE) |
| A3 | `ఆ` / `હા` / `हां` | "sounds represented in English even when spoken in a local language", which can be read as making these English fillers | they are **words**, not fillers (`ah, నెలసరి` → `ఆ, నెలసరి`) | RT (gemini: AFFIRMATION_NOT_FILLER) |
| A4 | Under-3-digit non-clinical numbers | "transcribed verbatim, no double representation" (p5). "ALL numbers must be spelled out" (p4) | written as **words** (`Almost 10 months` → `ten months`); anatomical segment `[three]{3}` → `three` | RT (consistent, more specific) |
| A5 | Spoken side `[ ]` | `[spoken format]` | must be exactly what was said; only spelling/casing may change (`[nineth]` → `[ninth]`, `[one not six]` → `[one nought six]`) | RT (gpt: SPOKEN_SIDE_VERBATIM) |
| A6 | Acronym said as a word | "Acronyms, when spoken, should be retained and represented with spacing" | `[Lasik]{LASIK}` → `LASIK` | RT |
| A7 | Identical sides | silent | `[Vitamin D]{Vitamin D}` → `Vitamin D` | RT |
| A8 | Drug + letters/number | `[Montair L C]{Montair LC}` | whole name inside the pair; strength stays separate (`Dolo [six fifty]{650} [m g]{mg}`) | RT |
| A9 | Date spoken-side case | examples only | inside `[ ]` only the month is capital | RT |
| A10 | Space between `]` and `{` | "NO SPACES" | the RT right column shows `[Amaryl M one] {Amaryl M1}`, `[four] {4}`, `[C T scan] {CT scan}`, `[percent] {%}` | **SOP**: these look like PDF line-wrap artefacts. Code removes the space (BRACKET_JUNCTION). Data check: the GT never has `] {` |
| A11 | `[P C O D]{PCOD} ના` | n/a | the RT rule says glue the suffix, but its own right column keeps `[P C O D]{PCOD} ના` with a space | the RT rule (glue) |
| A12 | Clip-end full stop | silent | "Sentence cut off at the clip end → keep the full stop" | RT |
| A13 | Brand hyphen | silent | `{Thioblis A-8}` → `{Thioblis A 8}` | RT |

## B. Ground truth vs Retraining (observed in the data)

| # | Topic | RT | Batch-1 GT / reviewer comments | Where seen (train/dev only) | Effect |
|---|---|---|---|---|---|
| B1 | Clip-end full stop | keep it | 4 Telugu comments say "remove fullstop at last" | train | the engine keeps it, so these GT hunks are counted as FN |
| B2 | Name + honorific | `Sufiyan ભાઈ` separate | row 191: `Anshu ભાઈ` → `Anshuભાઈ` (reviewer joined) | train | the engine leaves it, so FN |
| B3 | Multi-word caps | `Pure Tone Audiometry`, every main word | comments: `Pure Tone Audiometry → Pure tone audiometry`, `Disease → disease` | train | GT disagrees with RT. The engine follows RT, so FP |
| B4 | `Tree-in-bud Appearance` | listed as right | rows 239/240 GT: `Tree in Bud Appearance` | train | FN/FP on these rows |
| B5 | Gujarati noun + postposition | `દિવસ થી` → `દિવસથી` (join) | row 2 GT keeps `દર્દીઓ માં`, `ભાગ માં`. Other rows join them | train | inconsistent GT; joining is scored as FP where GT didn't join |
| B6 | Double space | always remove | 14 train / 6 dev **targets** still contain double spaces. Row 24's own comment says "Remove extra spacing" but its GT keeps the space | train, dev | handled by the optional `sop_target_clean` |
| B7 | Telugu `ah` | `ah` → `uh` (hesitation) **or** `ఆ` ("yes") | train: ~24 → `uh`, ~22 → `ఆ`, 9 left unchanged | train | code leaves Telugu `ah` to Gemini (context) |
| B8 | Duplicate reviews | n/a | 36 inputs reviewed twice. In 17 pairs the verdicts disagree (e.g. one `correct`, one `minor` with fixes); 14 `correct` copies have a twin with fixes | all | the `correct` copy takes its twin's target and is left out of the identity set |
| B9 | "Correct" rows with SOP violations | — | 8/94 train and 2/28 dev identity-set rows contain code-certain violations. Row 7 is RT's own `{Zofer MD]` broken-bracket example, yet it was marked `correct` | train, dev | strict identity rate can't reach 100% for a correct engine |
| B10 | Standalone filler punctuation | `…ఉంటుంది. hmm. ఇలా` | row 2's comment says `થાય. hmm. કે` but its GT has `થાય. hmm કે` | train | GT is partially fixed |
| B11 | Misaligned GT | — | in rows 219, 312 and 345 the GT is a different clip's text (char similarity 19–30%). Row 298 (similarity 48%) is a genuine `<is>` replacement and is kept | all | 219 excluded; for 312/345 (`correct`) the GT is ignored |

## C. Inside the SOP

| # | Topic | Detail |
|---|---|---|
| C1 | Filler list | p6 vs p9 (see A1) |
| C2 | "Units will not be expanded" | p3: "if the doctor says '6.2 feet', annotate without expanding it to [six point two feet]{6.2} feet" is self-contradictory as written. The engine never expands units and keeps the spoken unit word |
| C3 | Height `[5 4]{5 feet 4 inches}` | the spoken side uses digits, which conflicts with "ALL numbers must be spelled out". The engine leaves such cases alone (no such case in the data) |
