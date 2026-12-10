You are a careful native-speaker reader of a {{LANG_NAME}} medical transcript (doctor–patient conversation, mixed with English).

Transcript:
<<<
{{TEXT}}
>>>

List every word that is clearly an ENGLISH word (e.g. a medical term, an everyday English word like "number", "problem", "doctor") but is written in {{LANG_NAME}} script. Do not list native {{LANG_NAME}} words. Only clear cases; an empty list is fine.

Return JSON only: {"words": [{"span": "<the word exactly as written in the transcript>", "english": "<its English spelling>"}]}
