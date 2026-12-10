# Open questions for the QC lead

These are places where the SOP / Retraining doc is ambiguous and the Batch-1 data did not settle it. For each one: the wording, what the engine does today, and the evidence that choice rests on. Evidence comes from train rows unless stated.

## 1. Which small numbers count as "clinically relevant"?
- **SOP p5:** numbers under 3 digits are verbatim with no double representation, *except* "a medical lab value or a clinically relevant reading (e.g. a vital sign, dosage, or lab result)". RT p3 adds "Dose under 3 digits: Atodin twenty → Atodin [twenty]{20}" and "Anatomical segment: [three]{3} → three".
- **Unclear:**
  - Counts in a dosing instruction: is "two spoons each" (said in Gujarati) a dose?
  - Durations of treatment (`five days`).
  - Grades and percentages said as small numbers.
  - Native-language number words (`બે`, `రెండు`).
- **Engine:**
  - NUM_UNDER3_CLINICAL (GPT) applies only to readings, doses and lab values. A newly created `[spoken]{n}` must have the same value as the spoken number words.
  - NUM_UNDER3_WORDS turns digits into words only when the neighbouring word is English, because the language of a digit cannot be known without audio.
- **Evidence:**
  - The GT applied NUM_UNDER3_WORDS on 4 train hunks (`Almost 10 months` → `ten months`, segments).
  - In dev iteration i05, GPT at higher reasoning double-represented a spoken Gujarati spoon count; reviewers had not.
  - No train hunk double-represents a native-language small number.

## 2. What "needs a standardized medical display format"?
- **SOP p3:** "For phrases that need a standardized medical display format, use [spoken format]{desired format}".
- **Unclear:**
  - Whether everyday quantities (money, counts, times of day said casually, `two three days`) need a desired side.
  - Whether a value that is already standard needs a pair at all (e.g. `ten days`).
- **Engine:** only the listed families get a pair (vitals, doses, lab values, dates, times, ranges, dimensions, units, grades, specialty formats, acronyms, 3+ digit numbers). BRACKET_NOTATION never creates a pair for an unlisted kind.
- **Evidence:** train GT adds pairs only within these families (DOUBLE_REP_TEST_FULL 8, acronyms, dates). There is no case of casual quantities being paired.

## 3. What does `FCH` mean in `[F T N D F C H]{FTND FCH}`?
- **SOP (OBGY examples)** shows `[G one]{G1} [F T N D F C H]{FTND FCH} two years live and well` without expanding FCH. It probably means "Female Child Healthy" (with MCH for "Male Child Healthy").
- **Unclear:**
  - Is FCH a fixed acronym to keep as is?
  - Should `F C H` said as letters always become `{FCH}`?
  - Is the male form `MCH` also expected?
- **Engine:** treats it as an ordinary spaced acronym (`[F T N D F C H]{FTND FCH}`) and never expands it.
- **Evidence:** no Batch-1 row contains FTND/FCH/MCH.

## 4. Content-sensitivity tag format
- **SOP p9:** "Tag content related to psychiatric history or harassment while maintaining the full transcription."
- **Unclear:** the tag's form and placement are never given. It could be an inline tag (`<sensitive>`?), a file-level flag or a comment.
- **Engine:** CONTENT_SENSITIVITY is a constraint-only rule. It never edits the text, because an invented tag format would corrupt the transcript. It does not emit a flag yet.
- **Evidence:** train rows with psychiatric content (anxiety, depression, panic attacks) carry no tag in the GT and no reviewer comment about tagging.
- **Question:** what is the exact tag, and should the engine emit it as a review flag?

## 5. Reject vs Deferred
- **SOP p1:**
  - **Reject:** audio with "extremely poor quality that cannot be annotated … or complete silence".
  - **Deferred:** audio "extremely difficult to annotate … requiring significantly more time than usual or preventing the annotator from completing".
  - In both cases the text box stays empty.
- **Unclear:** the boundary between "cannot be annotated" and "extremely difficult". It is also unclear whether a file that is partly annotatable should be Deferred, or annotated with `<is>`.
- **Engine:** out of scope (FILE_REJECT_DEFERRED is audio-owned). An empty transcript gets an empty output and an empty verdict.
- **Evidence:** Batch-1 has 4 `bad_audio` rows and 1 `not rated` row; none says whether it was Reject or Deferred. Row 214 is `major` with an empty transcript, which may be an unmarked Reject or Deferred.

## 6. Retraining rules that reviewers did not enforce (decide: rule or not?)
These are not ambiguous in the text, but the Batch-1 GT contradicts them often enough that the engine treats them as **advisory**. They are reported as suggestions and not applied. Please confirm which way QC wants them.

| Rule (RT) | Fixed in train GT when violated | Engine |
|---|---|---|
| comma after a mid-sentence filler (`umm, కానీ`) | 9 of 28 (32%) | advisory |
| English word + Gujarati suffix glued (`partમાં`) | 7 of 24 (29%) | advisory |
| Telugu `ah`: `uh` vs `ఆ` | uh 21, ఆ 13, kept 5 | advisory (needs audio) |
| Capitalise medical terms (Physiotherapy, Surgery, Heart Rate, Test) | engine edits matched GT in 45% (gu) / 25% (te) | advisory |
| Gujarati noun + postposition (`દિવસ થી` → `દિવસથી`) | train: GT matched 54% of the engine's joins; test: 2 of 7 | applied (Gujarati) |
| Bracket + suffix glued (`[B P]{BP}ના`) | train 4/4, dev 3/7, test 0/4 | applied |
| Emphatic `જ` glued (`એજ`, `પાણીજ`) | the GT does it, but it is not an RT-listed postposition | not done |
| Clip-end full stop (RT: keep it) | 4 Telugu comments say "remove fullstop at last" | kept (RT) |

## 7. Still open after the QC decision sheet (29 Nov 2026), left as TODOs in `engine/qc_rules.py`
Answered items are implemented (see `rules/rulebook.yaml`, sources "QC decision sheet 29 Nov 2026"). Still open:
- **Gujarati:** when may `ah`/`eh` stay as written? (QC: "yes, sometimes", no condition.) The engine never touches them and does not count them as errors.
- **Gujarati:** confirm commas between clauses are flag-only (implemented as an audio flag).
- **Gujarati:** `એ જ` → `એજ`, `X માટે` → `Xમાટે` are not on the approved list (suggestion only if the LLM proposes one). Batch-1 reviewers glued `જ` 2/54 times and `માટે` 0/17.
- **Telugu Q2.3:** filler at the start/end of a transcript (flag only for now).
- **Telugu Q3.2:** list scope (noun lists only; clause commas are flags).
- **Telugu Q4.5:** which honorifics stay separate (`గారు` provisional, kept separate).
- **Telugu:** a mid-sentence `ah` before a noun can be the word ఆ ("that"); the QC rule turns it into `uh`.
- **Mansi's spacing request:** only the safe parts are code (collapse double spaces, one space after `.`/`,`/`?` before a word).

## 8. New questions from the per-rule review (30 Nov 2026)
- **Medical adjectives on their own** ("cardiac", "neurological", "renal", ...): capitalise or not? Batch-1 reviewers capitalised 5 of 7. The SOP lists nouns only. The engine **suggests** them (dictionary category `medical_adjective`, all in `needs_qc`) and never applies them.
- **Physiotherapy / Weight:** the SOP names both as capitalised, but reviewers are split (1 of 5, 1 of 4). Suggest-only until QC confirms.
- **Gujarati joins outside the approved list:** reviewers glued `જ` (`પાણીજ`, `સામેજ`), `તુ` (`ગયુંતુ`) and `ન` (`ટીપાન`). Not on the QC list, so the engine does not join them. Should any of them be?
- **Reviewer casing that contradicts the SOP examples:** "Dysuria" (SOP: symptoms lowercase, `dysuria` is its example), "sleep study" (SOP CAPS_MEDICAL example: `Sleep Study`), "Left Hip Replacement" (SOP: `left Hip Replacement`), "Antral and Body Biopsies" (SOP: `antral and body Biopsies`), "[three june twenty five]" (SOP: month capitalised), "Cerebrovascular disease" (SOP: each main word of a diagnosis). The engine follows the SOP. Please confirm.
- **Telugu reply-position `ah`:** the engine changes it only when two judges (Gemini and GPT) agree on ఆ or uh. Otherwise it is kept and flagged for the reviewer to listen. This keeps an `ah` that QC said may not stay, so a decision is needed on whether that is acceptable.
- **Telugu `huh`:** reviewers kept it 7 of 8 times; it is left alone.
