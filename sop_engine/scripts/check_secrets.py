"""Exit 1 if any tracked/staged file contains a .env secret value (keys, base URLs). Prints only
variable NAMES. Model-id variables are not secrets (the brief asks for model ids to be reported)."""
import subprocess, sys
from pathlib import Path
from dotenv import dotenv_values
ROOT = Path(__file__).resolve().parents[2]
NOT_SECRET = {"IRON_GEMINI_MODEL", "MAX_CONCURRENCY", "REQUEST_TIMEOUT_S", "CACHE_DIR"}
env = {k: v for k, v in dotenv_values(ROOT / ".env").items() if v and len(v) >= 8 and k not in NOT_SECRET}
files = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()) | \
        set(subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=ROOT, capture_output=True, text=True).stdout.split())
bad = 0
for f in sorted(files):
    p = ROOT / f
    if p.is_file():
        t = p.read_text(errors="ignore")
        names = [k for k, v in env.items() if v in t]
        if names:
            bad += 1; print("SECRET VALUE in", f, "->", names)
print("secret check:", "FAIL" if bad else "OK", f"({len(files)} files)")
sys.exit(1 if bad else 0)
