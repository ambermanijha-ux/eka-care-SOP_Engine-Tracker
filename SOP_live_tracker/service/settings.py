"""Service settings, read once at start-up from environment variables.

Every variable can also be put in the env file (SOP_TRACKER_ENV_FILE, default: SOP_live_tracker/.env).
Real environment variables win over the env file. Secret values are never logged.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

HOME = Path(__file__).resolve().parents[1]          # SOP_live_tracker/
ENGINE_DIR = HOME / "sop_engine"

# The LLM variables the engine reads (names from sop_engine/config.yaml). Values are secrets.
ENGINE_ENV_VARS = ("OPENAI_API_KEY", "IRON_LLM_BASE_URL", "IRON_GEMINI_API_KEY", "IRON_GEMINI_MODEL",
                   "SARVAM_API_KEY", "SARVAM_API_BASE", "MAX_CONCURRENCY", "REQUEST_TIMEOUT_S")


def _bool(v: str | None, default: bool) -> bool:
    if v is None or v == "":
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    env_file: Path
    data_dir: Path
    api_key: str                 # empty = no auth (only for local testing)
    host: str
    port: int
    llm_enabled: bool            # false = code rules only, no model calls
    full_workers: int            # transcripts checked with the LLM stages at the same time
    code_procs: int              # worker processes for the code-rule tier (0 = in-process)
    full_timeout_s: float        # after this the code-only result is final for that check
    default_wait_ms: int         # how long POST /v1/check waits for the full result by default
    max_wait_ms: int
    max_text_chars: int
    cors_origins: list[str]
    ruleset: str                 # pulse_check (client ruleset of 8 Dec 2026, default) | engine (Pulse SOP engine)
    check_model: str             # LLM role used by the pulse_check LLM tier (sop_engine/config.yaml models)
    engine_env: dict = field(repr=False, default_factory=dict)   # LLM endpoint + keys for the engine

    @property
    def db_path(self) -> Path:
        return self.data_dir / "tracker.sqlite"

    @property
    def llm_cache_path(self) -> Path:
        return self.data_dir / "llm_cache.sqlite"


def load_settings() -> Settings:
    # one file, or several separated by commas (later files win), e.g. "/srv/llm-keys.env,/srv/service.env"
    files = [Path(p.strip()).expanduser() for p in os.environ.get("SOP_TRACKER_ENV_FILE", str(HOME / ".env")).split(",") if p.strip()]
    env_file = files[-1] if files else HOME / ".env"
    file_vals: dict = {}
    for f in files:
        if f.exists():
            file_vals.update({k: v for k, v in dotenv_values(f).items() if v is not None})

    def get(name: str, default: str | None = None) -> str | None:
        return os.environ.get(name, file_vals.get(name, default))

    data_dir = Path(get("SOP_TRACKER_DATA_DIR", str(HOME / "data"))).expanduser().resolve()
    cors = [o.strip() for o in (get("SOP_TRACKER_CORS_ORIGINS", "") or "").split(",") if o.strip()]
    return Settings(
        env_file=env_file,
        data_dir=data_dir,
        api_key=get("SOP_TRACKER_API_KEY", "") or "",
        host=get("SOP_TRACKER_HOST", "0.0.0.0") or "0.0.0.0",
        port=int(get("SOP_TRACKER_PORT", "8090") or 8090),
        llm_enabled=_bool(get("SOP_TRACKER_LLM"), True),
        full_workers=int(get("SOP_TRACKER_FULL_WORKERS", "8") or 8),
        code_procs=int(get("SOP_TRACKER_CODE_PROCS", "4") or 0),
        full_timeout_s=float(get("SOP_TRACKER_FULL_TIMEOUT_S", "120") or 120),
        default_wait_ms=int(get("SOP_TRACKER_DEFAULT_WAIT_MS", "1500") or 1500),
        max_wait_ms=int(get("SOP_TRACKER_MAX_WAIT_MS", "30000") or 30000),
        max_text_chars=int(get("SOP_TRACKER_MAX_TEXT_CHARS", "20000") or 20000),
        cors_origins=cors,
        ruleset=(get("SOP_TRACKER_RULESET", "pulse_check") or "pulse_check").strip().lower(),
        check_model=(get("SOP_TRACKER_CHECK_MODEL", "gemini") or "gemini").strip().lower(),
        engine_env={k: get(k) for k in ENGINE_ENV_VARS if get(k)},
    )
