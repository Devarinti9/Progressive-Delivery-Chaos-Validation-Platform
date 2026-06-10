#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${BASE_URL:-http://localhost:8000}"
TOKEN="${TOKEN:-release-demo-token}"
AUTH=(-H "Authorization: Bearer ${TOKEN}")
JSON=(-H "Content-Type: application/json")

echo "== Health =="
curl -fsS "${BASE_URL}/health"; echo

echo "== Create release =="
RELEASE=$(curl -fsS -X POST "${BASE_URL}/api/v1/releases" "${AUTH[@]}" "${JSON[@]}" -d '{"service_name":"inventory-api","namespace":"commerce","version":"1.8.0","previous_version":"1.7.4","strategy":"canary","max_error_rate":0.03,"max_p95_latency_ms":450,"min_success_rate":0.97}')
echo "$RELEASE"
RELEASE_ID=$(python -c 'import json,sys; print(json.load(sys.stdin)["id"])' <<<"$RELEASE")

echo "== Advance to first canary step =="
curl -fsS -X POST "${BASE_URL}/api/v1/releases/${RELEASE_ID}/advance" "${AUTH[@]}"; echo

echo "== Pass SLO analysis =="
curl -fsS -X POST "${BASE_URL}/api/v1/releases/${RELEASE_ID}/analyze" "${AUTH[@]}" "${JSON[@]}" -d '{"success_rate":0.995,"error_rate":0.005,"p95_latency_ms":210,"saturation":0.42}'; echo

echo "== Schedule pod-delete validation =="
curl -fsS -X POST "${BASE_URL}/api/v1/chaos/experiments" "${AUTH[@]}" "${JSON[@]}" -d "{\"release_id\":${RELEASE_ID},\"name\":\"inventory-api pod-delete validation\",\"experiment_type\":\"pod-delete\",\"target\":\"deployment/inventory-api\",\"duration_seconds\":30}"; echo
