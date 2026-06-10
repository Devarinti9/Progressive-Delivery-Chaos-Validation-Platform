#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${BASE_URL:-http://localhost:8000}"
TOKEN="${TOKEN:-release-demo-token}"
AUTH=(-H "Authorization: Bearer ${TOKEN}")
JSON=(-H "Content-Type: application/json")

curl -fsS "${BASE_URL}/health"; echo
RELEASE=$(curl -fsS -X POST "${BASE_URL}/api/v1/releases" "${AUTH[@]}" "${JSON[@]}" -d '{"service_name":"smoke-test-api","namespace":"validation","version":"1.0.0","previous_version":"0.9.0","strategy":"canary"}')
echo "$RELEASE"
RELEASE_ID=$(python -c 'import json,sys; print(json.load(sys.stdin)["id"])' <<<"$RELEASE")
curl -fsS -X POST "${BASE_URL}/api/v1/releases/${RELEASE_ID}/advance" "${AUTH[@]}"; echo
curl -fsS -X POST "${BASE_URL}/api/v1/releases/${RELEASE_ID}/analyze" "${AUTH[@]}" "${JSON[@]}" -d '{"success_rate":0.995,"error_rate":0.005,"p95_latency_ms":200,"saturation":0.4}'; echo
curl -fsS "${BASE_URL}/metrics"; echo
