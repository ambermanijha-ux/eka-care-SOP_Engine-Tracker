"""Runs the SOP engine inside the long-lived service.

Two tiers per transcript:
  code  the engine's deterministic rules only (no model calls), ~0.1 s. Returned at once.
  full  the whole engine including the LLM stages and judge, ~10-25 s. Runs in a background thread pool;
        identical texts share one run (in-flight de-duplication) and finished results are cached in SQLite,
        so a transcript checked at draft-save time is instant at submit time.
"""
from __future__ import annotations

import hashlib
import logging
import multiprocessing as mp
import sys
import threading
import time
from concurrent.futures import Future, ProcessPoolExecutor, ThreadPoolExecutor

from service import adapter
from service import pulse_check
from service.settings import ENGINE_DIR, Settings
from service.store import Store

if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from engine.llm import LLM, load_config  # noqa: E402
from engine.pipeline import detect_lang, process  # noqa: E402

log = logging.getLogger("sop_tracker.runner")

SUPPORTED = ("gu", "te")
REQUIRED_LLM_ENV = ("IRON_LLM_BASE_URL", "OPENAI_API_KEY", "IRON_GEMINI_API_KEY", "IRON_GEMINI_MODEL")


_CFG: dict | None = None


def _proc_init(ruleset: str = "pulse_check") -> None:
    """Code-tier worker process: load config and warm the rule tables once."""
    global _CFG
    _CFG = load_config()
    code_payload("uh patient નો report normal છે .", "gu", ruleset)
    code_payload("ah report normal ఉంది .", "te", ruleset)


def code_payload(text: str, lang: str, ruleset: str = "pulse_check") -> dict:
    """The deterministic tier + issue mapping. Runs in a worker process (CPU-bound, GIL-free)."""
    global _CFG
    if ruleset == "pulse_check":
        r = pulse_check.code_check(text, lang)
        return {"text": r["text"], "verdict": r["verdict"], "issues": r["issues"], "consistent": True,
                "review_text": r["review_text"], "code_ms": r["code_ms"]}
    if _CFG is None:
        _CFG = load_config()
    t0 = time.time()
    eng = process(text, lang, None, _CFG, opts={"llm_stages": False}, tag="code")
    issues, consistent = adapter.build_issues(text, eng)
    return {"text": eng.get("text", text), "verdict": eng.get("verdict") or "correct", "issues": issues,
            "consistent": consistent, "code_ms": round(1000 * (time.time() - t0), 1)}


def engine_version(ruleset: str = "pulse_check") -> str:
    """Hash of every runtime file of the ruleset in use: changes whenever rules, prompts or code change."""
    h = hashlib.sha256(ruleset.encode())
    if ruleset == "pulse_check":
        d = ENGINE_DIR.parent / "service" / "pulse_check"
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.suffix in (".py", ".md") and "__pycache__" not in p.parts:
                h.update(str(p.relative_to(d)).encode())
                h.update(p.read_bytes())
    for p in sorted(ENGINE_DIR.rglob("*")):
        if p.is_file() and p.suffix in (".py", ".yaml", ".yml", ".json", ".jsonl", ".md") and "__pycache__" not in p.parts:
            h.update(str(p.relative_to(ENGINE_DIR)).encode())
            h.update(p.read_bytes())
    # the issue mapping is part of a cached result too
    h.update((ENGINE_DIR.parent / "service" / "adapter.py").read_bytes())
    return h.hexdigest()[:12]


class Runner:
    def __init__(self, settings: Settings, store: Store):
        self.s = settings
        self.store = store
        self.version = engine_version(settings.ruleset)
        self.cfg = load_config()
        self.cfg["paths"]["cache_db"] = str(settings.llm_cache_path)   # absolute path wins over ROOT / ...
        self.llm: LLM | None = None
        self.llm_problem = ""
        missing = [k for k in REQUIRED_LLM_ENV if not settings.engine_env.get(k)]
        if not settings.llm_enabled:
            self.llm_problem = "disabled by SOP_TRACKER_LLM=0"
        elif missing:
            self.llm_problem = "missing environment variables: " + ", ".join(missing)
        else:
            self.llm = LLM(self.cfg)
            self.llm.env = dict(settings.engine_env)             # keys come from the service env, not sop_engine/../.env
            conc = int(self.llm.env.get("MAX_CONCURRENCY") or self.cfg.get("max_concurrency", 8))
            self.llm.sem = threading.Semaphore(conc)
            self.llm.concurrency = conc
            self.llm.timeout = float(self.llm.env.get("REQUEST_TIMEOUT_S") or self.cfg.get("request_timeout_s", 180))
        if self.llm_problem:
            log.warning("LLM stages off (%s): only code-rule results will be returned", self.llm_problem)
        self.pool = ThreadPoolExecutor(max_workers=max(1, settings.full_workers), thread_name_prefix="full")
        # code tier in separate processes: it is CPU-bound Python, so threads would queue behind each other
        # (and behind the full runs) on the GIL. 0 = run it in-process (tests).
        self.code_pool = (ProcessPoolExecutor(max_workers=settings.code_procs, mp_context=mp.get_context("spawn"),
                                              initializer=_proc_init, initargs=(settings.ruleset,))
                          if settings.code_procs > 0 else None)
        self.lock = threading.Lock()
        self.inflight: dict[str, Future] = {}
        self.waiters: dict[str, set[str]] = {}
        self.started_at: dict[str, float] = {}
        self.stats = {"full_runs": 0, "full_failures": 0, "full_cache_hits": 0, "code_runs": 0}

    @property
    def llm_enabled(self) -> bool:
        return self.llm is not None

    # ---- helpers -------------------------------------------------------------------
    def resolve_language(self, text: str, requested: str | None) -> tuple[str, bool]:
        """-> (language, detected). 'auto'/None: from the script of the text; English-only text falls back to gu."""
        if requested and requested.lower() not in ("auto", ""):
            return requested.lower(), False
        return detect_lang(text, "gu"), True

    def key(self, text: str, lang: str) -> str:
        return hashlib.sha256(f"{self.version}\x00{lang}\x00{text}".encode()).hexdigest()

    def _result(self, text: str, lang: str, eng: dict | None, tier: str, llm_status: str, timings: dict,
                errors: list | None = None, payload: dict | None = None) -> dict:
        if payload is not None:  # already mapped (code tier, worker process, or the pulse_check ruleset)
            issues, consistent, corrected, verdict = payload["issues"], payload["consistent"], payload["text"], payload["verdict"]
        elif eng is None:  # unsupported language or empty text
            issues, consistent, corrected, verdict = [], True, text, "correct"
        else:
            issues, consistent = adapter.build_issues(text, eng)
            corrected, verdict = eng.get("text", text), eng.get("verdict") or "correct"
            if not consistent:
                log.error("adapter: fixes do not reproduce the engine text (lang=%s); fixes kept", lang)
        counts: dict = {"total": len(issues)}
        for x in issues:
            counts[x["kind"]] = counts.get(x["kind"], 0) + 1
            counts[x["severity"]] = counts.get(x["severity"], 0) + 1
        review = (payload or {}).get("review_text") or (pulse_check.render(issues, corrected, text) if issues else
                                                         "✅ No issues found.")
        return {"language": lang, "supported": lang in SUPPORTED, "tier": tier, "engine_version": self.version,
                "ruleset": self.s.ruleset, "original_text": text, "corrected_text": corrected, "verdict": verdict,
                "review_text": review,
                "issues": issues, "counts": counts,
                "llm": {"status": llm_status, **({"errors": errors} if errors else {})},
                "timings": timings, "consistent": consistent}

    # ---- tiers -----------------------------------------------------------------------
    def code_result(self, text: str, lang: str) -> dict:
        """Blocking. Call from a thread (the API uses run_in_threadpool)."""
        if lang not in SUPPORTED or not text.strip():
            return self._result(text, lang, None, "code", "not_applicable", {"code_ms": 0})
        t0 = time.time()
        if self.code_pool is not None:
            p = self.code_pool.submit(code_payload, text, lang, self.s.ruleset).result(timeout=60)
        else:
            p = code_payload(text, lang, self.s.ruleset)
        self.stats["code_runs"] += 1
        status = "pending" if self.llm_enabled else "disabled"
        return self._result(text, lang, None, "code", status,
                            {"code_ms": p["code_ms"], "wall_ms": round(1000 * (time.time() - t0), 1)}, payload=p)

    def cached_full(self, key: str) -> dict | None:
        r = self.store.get_result(key, "full")
        if r:
            self.stats["full_cache_hits"] += 1
        return r

    def full_future(self, text: str, lang: str, key: str) -> Future | None:
        """Start (or join) the full run for this text. None when the LLM tier does not apply."""
        if not self.llm_enabled or lang not in SUPPORTED or not text.strip():
            return None
        with self.lock:
            f = self.inflight.get(key)
            if f is not None:
                return f
            f = self.pool.submit(self._run_full, text, lang, key)
            self.inflight[key] = f
            self.started_at[key] = time.time()
        f.add_done_callback(lambda fut, k=key: self._done(k, fut))
        return f

    def _run_full(self, text: str, lang: str, key: str) -> dict:
        t0 = time.time()
        if self.s.ruleset == "pulse_check":
            return self._run_full_pulse(text, lang, key, t0)
        try:
            eng = process(text, lang, self.llm, self.cfg, tag=f"svc:{key[:8]}")
        except Exception as ex:  # noqa: BLE001  never lose the check: the code tier stays valid
            self.stats["full_failures"] += 1
            log.exception("full run failed (lang=%s)", lang)
            raise RuntimeError(f"{type(ex).__name__}: {str(ex)[:200]}") from ex
        errs = (eng.get("log") or {}).get("errors") or []
        status = "degraded" if errs else "ok"
        r = self._result(text, lang, eng, "full", status,
                         {"full_s": round(time.time() - t0, 2), "llm_s": round(eng.get("latency_s", 0.0), 2),
                          "cost_usd": round(eng.get("cost_usd", 0.0), 5)},
                         errors=[str(e)[:300] for e in errs] or None)
        self.stats["full_runs"] += 1
        if status == "ok":  # only clean results are cached; a degraded one is retried next time
            self.store.put_result(key, self.version, lang, "full", r)
        return r

    def _run_full_pulse(self, text: str, lang: str, key: str, t0: float) -> dict:
        try:
            p = pulse_check.full_check(text, lang, self.llm, role=self.s.check_model, tag=f"svc:{key[:8]}")
        except Exception as ex:  # noqa: BLE001  never lose the check: the code tier stays valid
            self.stats["full_failures"] += 1
            log.exception("full run failed (lang=%s)", lang)
            raise RuntimeError(f"{type(ex).__name__}: {str(ex)[:200]}") from ex
        info = p["llm"]
        status = "degraded" if info["error"] else "ok"
        r = self._result(text, lang, None, "full", status,
                         {"full_s": round(time.time() - t0, 2), "llm_s": info["latency_s"], "cost_usd": info["cost_usd"]},
                         errors=[str(info["error"])[:300]] if info["error"] else None, payload=p)
        r["llm"]["added_issues"] = info["added"]
        r["llm"]["rejected_by_guards"] = len(info["rejected"])
        self.stats["full_runs"] += 1
        if status == "ok":
            self.store.put_result(key, self.version, lang, "full", r)
        return r

    def _done(self, key: str, fut: Future) -> None:
        with self.lock:
            self.inflight.pop(key, None)
            self.started_at.pop(key, None)
            waiting = self.waiters.pop(key, set())
        if fut.cancelled() or fut.exception() is not None:
            return
        r = fut.result()
        for cid in waiting:
            try:
                self.store.update_check_result(cid, r)
            except Exception:  # noqa: BLE001
                log.exception("could not store the full result for check %s", cid)

    def wait_for(self, key: str, check_id: str) -> None:
        with self.lock:
            if key in self.inflight:
                self.waiters.setdefault(key, set()).add(check_id)

    def running(self, key: str) -> Future | None:
        with self.lock:
            return self.inflight.get(key)

    def age(self, key: str) -> float:
        with self.lock:
            t = self.started_at.get(key)
        return time.time() - t if t else 0.0

    def queue_depth(self) -> int:
        with self.lock:
            return len(self.inflight)

    def warm_up(self) -> None:
        """Load rules, dictionaries and regexes once (here and in every code worker process)."""
        try:
            _proc_init(self.s.ruleset)
            if self.code_pool is not None:  # start all workers now, not on the first requests
                n = self.s.code_procs
                list(self.code_pool.map(code_payload, ["uh patient નો report ."] * n, ["gu"] * n, [self.s.ruleset] * n))
        except Exception:  # noqa: BLE001
            log.exception("warm-up failed")
        self.stats["code_runs"] = 0

    def shutdown(self) -> None:
        self.pool.shutdown(wait=False, cancel_futures=True)
        if self.code_pool is not None:
            # wait: the worker processes are idle and exit at once; not waiting leaves them orphaned
            self.code_pool.shutdown(wait=True, cancel_futures=True)
