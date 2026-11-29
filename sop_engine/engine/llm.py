"""Shared LLM client: JSON output, retries w/ backoff, concurrency limit,
sqlite cache keyed on (model, prompt_version, input hash), token+USD tracking,
and a hard budget cap. Never prints/logs secret values."""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from dotenv import dotenv_values
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]


class BudgetExceeded(RuntimeError):
    pass


def load_config() -> dict:
    return yaml.safe_load(open(ROOT / "config.yaml"))


class LLM:
    def __init__(self, cfg: dict | None = None):
        self.cfg = cfg or load_config()
        self.env = dotenv_values(ROOT / self.cfg["paths"]["env_file"])
        conc = int(self.env.get("MAX_CONCURRENCY") or self.cfg.get("max_concurrency", 8))
        self.sem = threading.Semaphore(conc)
        self.concurrency = conc
        self.timeout = float(self.env.get("REQUEST_TIMEOUT_S") or self.cfg.get("request_timeout_s", 180))
        self.budget = float(self.cfg.get("budget_usd", 20))
        self._clients: dict[str, OpenAI] = {}
        self._lock = threading.Lock()
        db = ROOT / self.cfg["paths"]["cache_db"]
        db.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(db), check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, model TEXT, prompt_version TEXT,"
            " response TEXT, prompt_tokens INT, completion_tokens INT, cost_usd REAL, latency_s REAL, ts REAL)")
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS spend (ts REAL, model TEXT, prompt_version TEXT, cost_usd REAL,"
            " prompt_tokens INT, completion_tokens INT, latency_s REAL, tag TEXT)")
        self.db.commit()
        self.run_stats = {"calls": 0, "cache_hits": 0, "cost_usd": 0.0, "prompt_tokens": 0, "completion_tokens": 0}

    # ---- model plumbing -------------------------------------------------
    def model_id(self, role: str) -> str:
        m = self.cfg["models"][role]
        return m.get("id") or self.env[m["id_env"]]

    def _client(self, role: str) -> OpenAI:
        if role not in self._clients:
            m = self.cfg["models"][role]
            self._clients[role] = OpenAI(base_url=self.env[m["base_url_env"]], api_key=self.env[m["api_key_env"]],
                                         timeout=self.timeout, max_retries=0)
        return self._clients[role]

    def total_spend(self) -> float:
        return float(self.db.execute("SELECT COALESCE(SUM(cost_usd),0) FROM spend").fetchone()[0])

    # ---- main entry -------------------------------------------------------
    def chat_json(self, role: str, messages: list[dict], prompt_version: str, tag: str = "",
                  max_tokens: int = 8000, retries: int = 5) -> dict:
        """Returns {"json": parsed|None, "raw": str, "cached": bool, "cost": float, ...}."""
        model = self.model_id(role)
        mcfg = self.cfg["models"][role]
        params = dict(mcfg.get("params", {}))
        key_src = json.dumps({"m": model, "pv": prompt_version, "p": params, "msg": messages}, ensure_ascii=False, sort_keys=True)
        key = hashlib.sha256(key_src.encode()).hexdigest()
        with self._lock:
            row = self.db.execute("SELECT response, cost_usd, latency_s FROM cache WHERE key=?", (key,)).fetchone()
        if row:
            with self._lock:
                self.run_stats["cache_hits"] += 1
            return {"json": parse_json(row[0]), "raw": row[0], "cached": True, "cost": 0.0, "cost_nominal": row[1],
                    "latency_s": row[2]}

        with self._lock:
            if self.total_spend() >= self.budget:
                raise BudgetExceeded(f"budget cap {self.budget} USD reached")
        kw = dict(model=model, messages=messages, **params)
        kw["max_completion_tokens" if role == "gpt" else "max_tokens"] = max_tokens
        if mcfg.get("response_format"):
            kw["response_format"] = {"type": mcfg["response_format"]}
        last_err = None
        for attempt in range(retries):
            try:
                with self.sem:
                    t0 = time.time()
                    raw = self._client(role).chat.completions.with_raw_response.create(**kw)
                    lat = time.time() - t0
                resp = raw.parse()
                content = resp.choices[0].message.content or ""
                pt = getattr(resp.usage, "prompt_tokens", 0) or 0
                ct = getattr(resp.usage, "completion_tokens", 0) or 0
                hdr = raw.headers.get("x-litellm-response-cost")
                if hdr:
                    cost = float(hdr)
                else:
                    pr = mcfg.get("price_per_mtok", {"in": 0, "out": 0})
                    cost = (pt * pr["in"] + ct * pr["out"]) / 1e6
                parsed = parse_json(content)
                with self._lock:
                    self.db.execute("INSERT INTO spend VALUES (?,?,?,?,?,?,?,?)",
                                    (time.time(), model, prompt_version, cost, pt, ct, lat, tag))
                    if parsed is not None:  # only cache parseable outputs
                        self.db.execute("INSERT OR REPLACE INTO cache VALUES (?,?,?,?,?,?,?,?,?)",
                                        (key, model, prompt_version, content, pt, ct, cost, lat, time.time()))
                    self.db.commit()
                    s = self.run_stats
                    s["calls"] += 1; s["cost_usd"] += cost; s["prompt_tokens"] += pt; s["completion_tokens"] += ct
                if parsed is None and attempt < retries - 1:
                    last_err = "unparseable JSON"
                    continue
                return {"json": parsed, "raw": content, "cached": False, "cost": cost, "cost_nominal": cost, "latency_s": lat,
                        "prompt_tokens": pt, "completion_tokens": ct}
            except BudgetExceeded:
                raise
            except Exception as ex:  # noqa: BLE001
                last_err = f"{type(ex).__name__}: {str(ex)[:200]}"
                status = getattr(ex, "status_code", None)
                if status == 400 and "context" not in str(ex).lower():
                    break
                time.sleep(min(60, (2 ** attempt) + random.random()))
        return {"json": None, "raw": "", "cached": False, "cost": 0.0, "error": last_err}

    def map(self, fn, items, workers: int | None = None):
        with ThreadPoolExecutor(max_workers=workers or self.concurrency) as ex:
            return list(ex.map(fn, items))


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.S)


def parse_json(s: str):
    if not s:
        return None
    t = _FENCE.sub("", s.strip())
    try:
        return json.loads(t)
    except Exception:  # noqa: BLE001
        m = re.search(r"\{.*\}", t, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:  # noqa: BLE001
                return None
    return None
