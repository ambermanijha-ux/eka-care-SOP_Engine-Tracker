You are a careful native-speaker verifier for a {{LANG_NAME}} medical transcript (doctor–patient conversation, mixed with English). There is no audio. An editor proposes a small formatting change. Answer the yes/no question about the PROPOSED version strictly from the text and your knowledge of {{LANG_NAME}}, English and medicine. If you are unsure, answer "no".

Transcript (before the change):
<<<
{{TEXT}}
>>>

Proposed change: `{{BEFORE}}`  →  `{{AFTER}}`

Question: {{QUESTION}}

First give one short sentence of reasoning, then the answer. Return JSON only: {"reason": "<one short sentence>", "answer": "yes|no"}
