You are labelling the differences between an annotator's transcript and the QC reviewer's corrected transcript (ground truth) for a doctor–patient conversation in language `{{LANG}}` (gu = Gujarati, te = Telugu; English is mixed in).

We are building a text-only SOP compliance engine. It has NO AUDIO. For every diff hunk decide whether the reviewer's change could be made from the text plus the written rules alone (SOP), or whether it needs the audio (AUDIO).

SOP — fixable from text + rules, e.g.: casing; filler spelling (ah/eh -> uh) and lowercase; a hesitation 'ah' that is clearly the Telugu/Gujarati "yes" word (ఆ / હા); spacing; joining an Indic suffix to an English word or bracket pair; punctuation format around fillers; question marks for clear questions; list commas; bracket-brace notation and double representation; number/date/unit formats; small non-clinical numbers as words; English words typed in Indic script rewritten in Latin script (same word, same meaning); spelling of English words / spoken bracket sides (nineth -> ninth, not -> nought); brand formatting.

AUDIO — needs audio, e.g.: a content word substituted, added or removed (incl. Indic spelling changes that change the word); missed/extra affirmations (હા, ఆ, हां, okay, yeah); missed/extra fillers or a change from one allowed filler to another (umm -> hmm); <is> added or removed; a misheard number; words changed around a drug name; missed question words; English tense/word changes (advise -> advised); comma <-> full stop or sentence-break changes that depend only on intonation (no textual cue such as a filler, a clear question, or an obvious run-on).

MIXED — the hunk contains both. Then give `sop_text`: what the hunk's text would be if ONLY the SOP part of the reviewer's change were applied to the annotator's text (keep all AUDIO-dependent words exactly as the annotator typed them).

Rulebook (id [owner]: statement):
{{RULES}}

Reviewer comment (free text; may be partial):
{{COMMENT}}

Annotator transcript:
{{INPUT}}

Reviewer ground truth:
{{GT}}

Hunks to label (annotator -> reviewer_gt):
{{HUNKS}}

Also split the reviewer comment into entries. Each entry: the category in the reviewer's own words (e.g. "Caps", "combined word", "Incorrect word", "missed word", "filler error", "Punctuation", "Double Representation", "<is> missed"), the snippet it refers to, and class SOP or AUDIO by the same definitions.

Return JSON:
{"hunks": [{"id": <int>, "label": "SOP|AUDIO|MIXED", "rule_id": "<rulebook id; AUDIO_* ids for audio>", "sop_text": "<only for MIXED>", "reason": "<short>"}],
 "comment_entries": [{"category": "...", "snippet": "...", "class": "SOP|AUDIO"}]}
