"""One smoke call per model: latency, JSON-mode support, and max context.
Max context is probed with an oversized prompt (rejected before billing) and
parsed from the error message. Writes experiments/model_smoke.json."""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.llm import LLM, ROOT  # noqa: E402

llm = LLM()
out = {}
for role in ["gpt", "gemini", "sarvam"]:
    model = llm.model_id(role)
    mcfg = llm.cfg["models"][role]
    cl = llm._client(role)
    rec = {"model": model, "params": mcfg.get("params")}
    msg = [{"role": "system", "content": "Reply with strict JSON only."},
           {"role": "user", "content": 'Return {"ok": true, "lang": "<ISO code of: అయిపోద్ది part లో>"}'}]
    for rf in ["json_schema", "json_object"]:
        kw = dict(model=model, messages=msg, **mcfg.get("params", {}))
        if rf == "json_schema":
            kw["response_format"] = {"type": "json_schema", "json_schema": {"name": "x", "strict": True, "schema": {
                "type": "object", "properties": {"ok": {"type": "boolean"}, "lang": {"type": "string"}},
                "required": ["ok", "lang"], "additionalProperties": False}}}
        else:
            kw["response_format"] = {"type": "json_object"}
        t0 = time.time()
        try:
            r = cl.chat.completions.create(**kw)
            rec[rf] = {"ok": True, "latency_s": round(time.time() - t0, 2), "content": r.choices[0].message.content[:80],
                       "usage": [r.usage.prompt_tokens, r.usage.completion_tokens]}
        except Exception as ex:  # noqa: BLE001
            rec[rf] = {"ok": False, "err": str(ex)[:160]}
    # context probe: ~1.6M tokens; expect a context-length error
    big = "ok " * 1_600_000
    try:
        cl.chat.completions.create(model=model, messages=[{"role": "user", "content": big}], max_tokens=1)
        rec["max_context"] = ">1.6M (accepted!)"
    except Exception as ex:  # noqa: BLE001
        s = str(ex)
        nums = [int(n.replace(",", "")) for n in re.findall(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{5,8}\b", s)]
        nums = [n for n in nums if 4000 <= n < 1_590_000]
        rec["max_context"] = max(nums) if nums else None
        rec["max_context_err"] = s[:220]
    out[role] = rec
    print(role, json.dumps(rec, ensure_ascii=False)[:600])

(ROOT / "experiments").mkdir(exist_ok=True)
json.dump(out, open(ROOT / "experiments/model_smoke.json", "w"), indent=2, ensure_ascii=False)
