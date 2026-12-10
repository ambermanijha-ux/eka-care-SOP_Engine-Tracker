#!/usr/bin/env bash
# End-to-end check of a running service: health, a Gujarati and a Telugu check, waiting for the full
# (LLM) result, then submitting decisions.
#   BASE=http://localhost:8090 API_KEY=... scripts/smoke_test.sh
set -euo pipefail
BASE="${BASE:-http://localhost:8090}"
AUTH=()
[ -n "${API_KEY:-}" ] && AUTH=(-H "Authorization: Bearer $API_KEY")
PY="${PYTHON:-python3}"
j() { "$PY" -c "import sys,json; d=json.load(sys.stdin); print($1)"; }

echo "health : $(curl -sf "$BASE/healthz")"
echo "info   : $(curl -sf "$BASE/v1/info")"
for sample in "gu|uh patient નો report normal છે . પછી sugar check કરાવ્યું, huh બસ. Rameshભાઈ એ  medicine લીધી." \
              "te|ah doctor గారు చెప్పారు . report లో sugar ఎక్కువ ఉంది. hour కు ఒక సారి uh tablet వేసుకోవాలి"; do
  lang="${sample%%|*}"; text="${sample#*|}"
  body=$("$PY" -c 'import json,sys; print(json.dumps({"text": sys.argv[1], "language": sys.argv[2], "chunk_id": "SMOKE-"+sys.argv[2], "round": "smoke"}))' "$text" "$lang")
  t0=$(date +%s%N)
  r=$(curl -sf "${AUTH[@]}" -H 'Content-Type: application/json' -d "$body" "$BASE/v1/check")
  t1=$(date +%s%N)
  id=$(echo "$r" | j 'd["check_id"]')
  echo "[$lang] first answer $(( (t1 - t0) / 1000000 )) ms: $(echo "$r" | j 'd["status"], d["tier"], d["counts"]')"
  for _ in $(seq 1 12); do
    r=$(curl -sf "${AUTH[@]}" "$BASE/v1/checks/$id?wait_ms=10000")
    [ "$(echo "$r" | j 'd["status"]')" = "complete" ] && break
  done
  echo "[$lang] final: $(echo "$r" | j 'd["status"], d["tier"], d["llm"], d["counts"]')"
  dec=$(echo "$r" | j 'json.dumps({"decisions": {x["id"]: "accepted" for x in d["issues"] if x["kind"]=="fix"}})')
  d=$(curl -sf "${AUTH[@]}" -H 'Content-Type: application/json' -d "$dec" "$BASE/v1/checks/$id/decisions")
  echo "[$lang] final text after accepting all fixes: $(echo "$d" | j 'd["final_text"]')"
done
echo "smoke test OK"
