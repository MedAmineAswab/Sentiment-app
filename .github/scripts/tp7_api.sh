#!/usr/bin/env bash
# Usage : tp7_api.sh <module:app> <dossier_sortie> "question" ["question" ...]
set -euo pipefail
app=$1; out=$2; shift 2
mkdir -p "$out"
uvicorn "$app" --port 8000 > "$out/serveur.log" 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null || true; wait $pid 2>/dev/null || true' EXIT
for _ in $(seq 90); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done
curl -sf localhost:8000/health >/dev/null || { cat "$out/serveur.log"; exit 1; }
curl -sf localhost:8000/v1/rag/stats | tee "$out/stats.json"; echo
i=0
for q in "$@"; do
  i=$((i+1)); echo "== $q"
  jq -n --arg q "$q" '{question:$q}' |
    curl -sS --fail-with-body --max-time 700 -H 'Content-Type: application/json' -d @- localhost:8000/v1/rag/ask |
    jq . | tee "$out/q$i.json"
done
code=$(curl -s -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' -d '{"question":"ok"}' localhost:8000/v1/rag/ask)
echo "question trop courte : $code" | tee "$out/code422.txt"
test "$code" = 422
