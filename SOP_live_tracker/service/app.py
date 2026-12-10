"""Pulse SOP live tracker: HTTP API around the SOP engine.

Run:  python -m service            (host/port from SOP_TRACKER_HOST / SOP_TRACKER_PORT, default 0.0.0.0:8090)
Docs: docs/API.md, and the interactive OpenAPI page at /docs while the service runs.
"""
from __future__ import annotations

import asyncio
import json
import logging
import secrets
import time
import uuid
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from service import adapter
from service.runner import SUPPORTED, Runner
from service.settings import HOME, load_settings
from service.store import Store

log = logging.getLogger("sop_tracker")
API_VERSION = "1.1.0"


# ---------------------------------------------------------------- request models
class CheckRequest(BaseModel):
    text: str = Field(..., description="The annotator's transcript exactly as submitted.")
    chunk_id: str | None = Field(None, description="Platform chunk id, e.g. CH-0006AD78...")
    language: str | None = Field("auto", description="gu | te | auto (from the script of the text)")
    annotator_id: str | None = None
    round: str | None = Field(None, description="e.g. annotation, rework_1")
    domain: str | None = None
    wait_ms: int | None = Field(None, ge=0, description="How long to wait for the full (LLM) result before "
                                "answering with the code-rule result. Default SOP_TRACKER_DEFAULT_WAIT_MS.")


class PrefetchRequest(BaseModel):
    text: str
    language: str | None = "auto"
    chunk_id: str | None = None


class DecisionRequest(BaseModel):
    decisions: dict[str, Literal["accepted", "rejected"]] = Field(
        default_factory=dict, description="issue id -> accepted | rejected. Issues not listed stay pending.")
    final_text: str | None = Field(None, description="Only if the annotator edited the text by hand: the text "
                                   "they actually submitted. Otherwise the service computes it.")
    annotator_id: str | None = None


# ---------------------------------------------------------------- app state
class State:
    settings = None
    store: Store | None = None
    runner: Runner | None = None
    started = 0.0


S = State()


@asynccontextmanager
async def lifespan(app: FastAPI):
    S.settings = load_settings()
    S.store = Store(S.settings.db_path)
    S.runner = Runner(S.settings, S.store)
    await run_in_threadpool(S.runner.warm_up)
    S.started = time.time()
    log.info("ready: engine %s, LLM %s, data %s", S.runner.version,
             "on" if S.runner.llm_enabled else f"off ({S.runner.llm_problem})", S.settings.data_dir)
    yield
    S.runner.shutdown()


app = FastAPI(title="Pulse SOP live tracker", version=API_VERSION, lifespan=lifespan,
              description="Checks an annotator's transcript against the Pulse SOP at submit time and returns "
                          "fixes, suggestions and listen-flags the annotator accepts or rejects.")

_settings_for_cors = load_settings()
if _settings_for_cors.cors_origins:
    app.add_middleware(CORSMiddleware, allow_origins=_settings_for_cors.cors_origins, allow_credentials=False,
                       allow_methods=["GET", "POST"], allow_headers=["Authorization", "X-API-Key", "Content-Type"])


def auth(request: Request) -> None:
    key = S.settings.api_key if S.settings else ""
    if not key:
        return
    got = request.headers.get("x-api-key") or ""
    h = request.headers.get("authorization") or ""
    if h.lower().startswith("bearer "):
        got = got or h[7:].strip()
    if not secrets.compare_digest(got.encode(), key.encode()):
        raise HTTPException(401, "missing or wrong API key (Authorization: Bearer <key> or X-API-Key)")


# ---------------------------------------------------------------- helpers
def _clip_wait(ms: int | None) -> float:
    s = S.settings
    v = s.default_wait_ms if ms is None else ms
    return max(0, min(v, s.max_wait_ms)) / 1000.0


async def _wait(fut, seconds: float) -> bool:
    """Wait for a concurrent future without ever cancelling it."""
    if fut is None:
        return False
    if fut.done() or seconds <= 0:
        return fut.done()
    await asyncio.wait({asyncio.wrap_future(fut)}, timeout=seconds)
    return fut.done()


def _response(check: dict, result: dict) -> dict:
    """Public shape of a check (docs/API.md)."""
    llm = dict(result.get("llm", {}))
    complete = result.get("tier") == "full" or llm.get("status") in ("disabled", "not_applicable", "failed", "timeout")
    out = {"check_id": check["check_id"], "chunk_id": check.get("chunk_id"),
           "status": "complete" if complete else "pending", **{k: v for k, v in result.items() if k != "consistent"}}
    out["llm"] = llm
    if not complete:
        out["poll_after_ms"] = 1500
    return out


def _refresh(check: dict) -> dict:
    """Latest result for a stored check: picks up a finished full run, or marks a stuck one as timed out."""
    r = S.runner
    result = json.loads(check["result_json"])
    if result.get("tier") == "full" or result.get("llm", {}).get("status") != "pending":
        return result
    key = check["text_key"]
    fut = r.running(key)
    if fut is not None and fut.done():
        if fut.exception() is None:
            result = fut.result()
        else:
            result = {**result, "llm": {"status": "failed", "errors": [str(fut.exception())[:300]]}}
        S.store.update_check_result(check["check_id"], result)
        return result
    cached = r.cached_full(key)
    if cached:
        S.store.update_check_result(check["check_id"], cached)
        return cached
    if fut is None:  # not running and nothing cached: the run failed, or the service restarted meanwhile
        f2 = r.full_future(check["original_text"], result["language"], key)
        if f2 is None:
            return result
        r.wait_for(key, check["check_id"])
        return result
    if time.time() - check["created_at"] > S.settings.full_timeout_s:
        result = {**result, "llm": {"status": "timeout",
                                    "errors": [f"no LLM result within {S.settings.full_timeout_s:.0f} s"]}}
        S.store.update_check_result(check["check_id"], result)
    return result


# ---------------------------------------------------------------- endpoints
@app.post("/v1/check", dependencies=[Depends(auth)])
async def check(req: CheckRequest):
    s, r = S.settings, S.runner
    if len(req.text) > s.max_text_chars:
        raise HTTPException(413, f"text longer than {s.max_text_chars} characters")
    lang, detected = r.resolve_language(req.text, req.language)
    key = r.key(req.text, lang)
    result = r.cached_full(key)
    if result is None:
        running = r.running(key)
        code = await run_in_threadpool(r.code_result, req.text, lang)
        # start the full run after the code tier, so it does not compete with the first answer for the CPU
        fut = running or r.full_future(req.text, lang, key)
        if await _wait(fut, _clip_wait(req.wait_ms)):
            result = fut.result() if fut.exception() is None else {
                **code, "llm": {"status": "failed", "errors": [str(fut.exception())[:300]]}}
        else:
            result = code
    check_id = "chk_" + uuid.uuid4().hex[:20]
    meta = req.model_dump(exclude={"text", "wait_ms", "language"})
    S.store.create_check(check_id, meta, key, req.text, result)
    if result.get("llm", {}).get("status") == "pending":
        r.wait_for(key, check_id)
    out = _response({"check_id": check_id, **meta}, result)
    out["language_detected"] = detected
    return out


@app.get("/v1/checks/{check_id}", dependencies=[Depends(auth)])
async def get_check(check_id: str, wait_ms: int = Query(0, ge=0)):
    c = S.store.get_check(check_id)
    if not c:
        raise HTTPException(404, "unknown check_id")
    result = _refresh(c)
    if result.get("llm", {}).get("status") == "pending" and wait_ms:
        await _wait(S.runner.running(c["text_key"]), _clip_wait(wait_ms))
        c = S.store.get_check(check_id)
        result = _refresh(c)
    out = _response(c, result)
    if c.get("decided_at"):
        out["decisions"] = json.loads(c["decisions_json"] or "{}")
        out["final_text"] = c["final_text"]
    return out


@app.post("/v1/checks/{check_id}/decisions", dependencies=[Depends(auth)])
async def decide(check_id: str, req: DecisionRequest):
    c = S.store.get_check(check_id)
    if not c:
        raise HTTPException(404, "unknown check_id")
    result = _refresh(c)
    issues = list(result.get("issues", []))
    by_id = {x["id"]: x for x in issues}
    unknown = [i for i in req.decisions if i not in by_id]
    if unknown and result.get("tier") == "full":
        # decisions made on the code-rule result before the full result arrived: those issues are still valid
        code = await run_in_threadpool(S.runner.code_result, c["original_text"], result["language"])
        for x in code["issues"]:
            if x["id"] in unknown and x["id"] not in by_id:
                by_id[x["id"]] = x
                issues.append(x)
        unknown = [i for i in req.decisions if i not in by_id]
    accepted = {i for i, d in req.decisions.items() if d == "accepted" and i in by_id}
    computed, applied, skipped = adapter.apply_decisions(c["original_text"], issues, accepted)
    final = req.final_text if req.final_text is not None else computed
    known = {i: d for i, d in req.decisions.items() if i in by_id}
    payload = {"decisions": known, "tier_at_decision": result.get("tier"), "annotator_id": req.annotator_id,
               "hand_edited": req.final_text is not None and req.final_text != computed,
               "applied": applied, "skipped_overlapping": skipped, "unknown_issue_ids": unknown}
    S.store.save_decisions(check_id, by_id, known, final, payload)
    pending = [x["id"] for x in result.get("issues", []) if x["id"] not in known]
    return {"check_id": check_id, "final_text": final, "computed_final_text": computed,
            "hand_edited": payload["hand_edited"], "applied": applied, "skipped_overlapping": skipped,
            "unknown_issue_ids": unknown, "pending_issue_ids": pending, "tier_at_decision": result.get("tier")}


@app.post("/v1/prefetch", status_code=202, dependencies=[Depends(auth)])
async def prefetch(req: PrefetchRequest):
    s, r = S.settings, S.runner
    if len(req.text) > s.max_text_chars:
        raise HTTPException(413, f"text longer than {s.max_text_chars} characters")
    lang, _ = r.resolve_language(req.text, req.language)
    key = r.key(req.text, lang)
    if r.cached_full(key):
        return {"queued": False, "cached": True, "language": lang}
    fut = r.full_future(req.text, lang, key)
    return {"queued": fut is not None, "cached": False, "language": lang}


@app.get("/v1/checks", dependencies=[Depends(auth)])
async def list_checks(chunk_id: str | None = None, limit: int = Query(50, ge=1, le=500)):
    return {"checks": S.store.list_checks(chunk_id, limit)}


@app.get("/v1/stats", dependencies=[Depends(auth)])
async def stats(since_hours: float = Query(24 * 7, ge=0)):
    since = time.time() - since_hours * 3600 if since_hours else 0.0
    return {"since_hours": since_hours, **S.store.stats(since),
            "runner": {**S.runner.stats, "in_flight": S.runner.queue_depth()}}


@app.get("/v1/info")
async def info():
    r = S.runner
    return {"service": "pulse-sop-live-tracker", "api_version": API_VERSION, "engine_version": r.version,
            "ruleset": S.settings.ruleset,
            "languages": list(SUPPORTED), "llm_enabled": r.llm_enabled,
            "llm_note": r.llm_problem or None, "auth_required": bool(S.settings.api_key),
            "default_wait_ms": S.settings.default_wait_ms, "full_timeout_s": S.settings.full_timeout_s,
            "uptime_s": round(time.time() - S.started, 1)}


@app.get("/healthz")
async def healthz():
    return {"ok": True}


@app.get("/readyz")
async def readyz():
    ok = S.runner is not None and S.store is not None
    return JSONResponse({"ready": ok, "llm_enabled": bool(S.runner and S.runner.llm_enabled),
                         "in_flight": S.runner.queue_depth() if S.runner else 0}, status_code=200 if ok else 503)


@app.get("/ui", include_in_schema=False)
async def ui():
    return FileResponse(HOME / "web" / "review_panel.html", media_type="text/html; charset=utf-8")
