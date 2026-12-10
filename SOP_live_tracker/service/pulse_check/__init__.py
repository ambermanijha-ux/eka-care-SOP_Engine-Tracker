"""Pulse LLM Check ruleset (client ruleset of 8 Dec 2026, Pulse_LLM_Check.md): deterministic checks + guarded LLM tier."""
from service.pulse_check.core import code_check, full_check, render  # noqa: F401
from service.pulse_check.ruledoc import doc_hash  # noqa: F401
