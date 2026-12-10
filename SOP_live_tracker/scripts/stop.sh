#!/usr/bin/env bash
# Stop the service started by scripts/run_background.sh (same RUN_DIR), including its worker processes.
set -uo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
RUN_DIR="${RUN_DIR:-$HERE/data/run}"
SUP="$RUN_DIR/supervisor.pid"
SVC="$RUN_DIR/service.pid"
if [ -f "$SUP" ] && kill -0 "$(cat "$SUP")" 2>/dev/null; then
  pgid="$(ps -o pgid= -p "$(cat "$SUP")" | tr -d ' ')"
  kill "$(cat "$SUP")" 2>/dev/null                       # supervisor first, so it does not restart the service
  [ -f "$SVC" ] && kill "$(cat "$SVC")" 2>/dev/null       # service: shuts its code workers down cleanly
  for _ in $(seq 1 20); do                                # up to 10 s for a clean exit
    [ -n "$pgid" ] && pgrep -g "$pgid" >/dev/null || break
    sleep 0.5
  done
  [ -n "$pgid" ] && pgrep -g "$pgid" >/dev/null && kill -9 -- "-$pgid" 2>/dev/null   # anything left in the group
  echo "stopped (process group $pgid)"
else
  echo "not running"
fi
rm -f "$SUP" "$SVC"
