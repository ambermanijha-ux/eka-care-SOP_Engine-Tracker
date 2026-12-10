#!/usr/bin/env bash
# Start the service detached from the terminal, with automatic restart if it crashes.
# Use this on a plain server without systemd/Docker (with systemd use deploy/sop-tracker.service instead).
#
#   PYTHON=/path/to/python SOP_TRACKER_ENV_FILE=/path/service.env RUN_DIR=/path/run scripts/run_background.sh
#
# PYTHON   python with requirements.txt installed (default: python3 on PATH)
# RUN_DIR  where the pid file and logs go (default: ./data/run)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-python3}"
RUN_DIR="${RUN_DIR:-$HERE/data/run}"
mkdir -p "$RUN_DIR"
PIDF="$RUN_DIR/supervisor.pid"
if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; then
  echo "already running (supervisor pid $(cat "$PIDF")); use scripts/stop.sh first"; exit 0
fi
export SOP_TRACKER_ENV_FILE="${SOP_TRACKER_ENV_FILE:-$HERE/.env}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
cd "$HERE"
setsid nohup bash -c '
  echo $$ > "'"$PIDF"'"
  trap "kill \$child 2>/dev/null; exit 0" TERM INT
  while true; do
    echo "[$(date -u +%FT%TZ)] starting service" >> "'"$RUN_DIR"'/supervisor.log"
    "'"$PY"'" -m service >> "'"$RUN_DIR"'/service.log" 2>&1 & child=$!
    echo $child > "'"$RUN_DIR"'/service.pid"
    wait $child; code=$?
    echo "[$(date -u +%FT%TZ)] service exited with $code; restarting in 5 s" >> "'"$RUN_DIR"'/supervisor.log"
    sleep 5
  done' > /dev/null 2>&1 < /dev/null &
sleep 1
echo "started (supervisor pid $(cat "$PIDF")); logs: $RUN_DIR/service.log"
