#!/usr/bin/env bash
# Make the zip for the platform team, WITHOUT secrets or runtime data:
#   scripts/package.sh [out.zip]
# Excludes .env (keeps .env.example), data/ (tracker database = transcripts), caches and __pycache__.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
NAME="$(basename "$HERE")"
OUT="${1:-$(dirname "$HERE")/${NAME}_$(date +%Y%m%d).zip}"
cd "$(dirname "$HERE")"
rm -f "$OUT"
python3 - "$NAME" "$OUT" <<'PY'
import os, sys, zipfile
name, out = sys.argv[1], sys.argv[2]
skip_dirs = {"data", "__pycache__", ".pytest_cache", ".venv", "cache", ".git"}
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(name):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for f in files:
            if f == ".env" or (f.startswith(".env") and f != ".env.example") or f.endswith((".pyc", ".sqlite", ".log", ".pid")):
                continue
            z.write(os.path.join(root, f)); n += 1
print(f"wrote {out} ({n} files)")
PY
# safety: fail if anything that looks like a secret slipped in
if unzip -p "$OUT" 2>/dev/null | grep -aEq "sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}"; then
  echo "WARNING: the zip contains something that looks like an API key – check before sending" >&2; exit 1
fi
echo "no API-key patterns found in the zip"
