#!/usr/bin/env bash
# Copy the runtime part of the Pulse SOP engine into this folder (SOP_live_tracker/sop_engine).
# Run it only on the machine that has the engine's source repo, whenever the engine changes:
#   scripts/vendor_engine.sh [/path/to/eka-care_SOP_Tracker/sop_engine]
# Only the files the engine reads at runtime are copied. Evaluation data, transcripts,
# the LLM cache, outputs and .env are never copied.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${1:-$HERE/../sop_engine}"
SRC="$(cd "$SRC" && pwd)"
DST="$HERE/sop_engine"
[ -f "$SRC/engine/pipeline.py" ] || { echo "not an engine source folder: $SRC" >&2; exit 1; }
rm -rf "$DST"
mkdir -p "$DST/engine" "$DST/rules/fewshot" "$DST/prompts"
cp "$SRC"/engine/*.py "$DST/engine/"
cp "$SRC"/rules/*.yaml "$SRC"/rules/*.json "$DST/rules/"
cp "$SRC"/rules/fewshot/*.jsonl "$DST/rules/fewshot/"
cp "$SRC"/rules/*.md "$DST/rules/" 2>/dev/null || true
cp "$SRC"/prompts/*.md "$DST/prompts/"
cp "$SRC/config.yaml" "$DST/config.yaml"
commit="$(git -C "$SRC" rev-parse --short HEAD 2>/dev/null || echo unknown)"
dirty="$(git -C "$SRC" status --porcelain -- engine rules prompts config.yaml 2>/dev/null | wc -l | tr -d ' ')"
cat > "$DST/VENDORED.json" <<JSON
{"source": "eka-care_SOP_Tracker/sop_engine", "source_commit": "$commit",
 "uncommitted_changes_in_source": $dirty, "vendored_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"}
JSON
echo "vendored engine from $SRC (commit $commit, $dirty uncommitted file(s)) -> $DST"
