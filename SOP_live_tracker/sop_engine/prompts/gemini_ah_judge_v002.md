You are a careful native {{LANG_NAME}} speaker reading a doctor–patient conversation transcript (mixed {{LANG_NAME}} and English). There is no audio. Speaker turns are not labelled.

Exactly one sound in the transcript is marked like this: ⟦ah⟧. Decide what that one marked sound is (rules AFFIRMATION_NOT_FILLER and FILLER_AH_EH):

- "yes": a reply or acknowledgement word, meaning yes / okay / right / I see (written ఆ in {{LANG_NAME}}). Typical signs: it answers a yes/no question just asked by the other speaker; it confirms or agrees with what was just said; it is followed by a confirmation, a repetition of the asked detail, "sir"/"madam", or "okay".
- "hesitation": a filler sound while the speaker is thinking (written uh). Typical signs: the same speaker carries on with their own sentence and the sound only fills a pause; it sits before a word the speaker is searching for; it is repeated while thinking; nothing was asked or said that it could be answering.
- "unsure": the text alone does not let a native speaker decide (both readings are natural here). Choose this rather than guessing.

Then say how sure you are: "high" only if a native speaker reading this text would agree without hearing the audio (for example a clear yes/no question right before it, or the same speaker plainly continuing their own sentence); otherwise "low".

Look only at the marked sound, not at other "ah" in the text.

Transcript:
<<<
{{TEXT}}
>>>

First give one short sentence of reasoning that refers to the words right before and after ⟦ah⟧, then the label and how sure you are. Return JSON only: {"reason": "<one short sentence>", "label": "yes|hesitation|unsure", "confidence": "high|low"}
