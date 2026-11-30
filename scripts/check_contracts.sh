#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
.venv/bin/python -m scripts.export_openapi --check
contract_tmp=$(mktemp -d)
trap 'rm -rf "$contract_tmp"' EXIT
frontend/node_modules/.bin/openapi-typescript docs/api/openapi.json -o "$contract_tmp/api.generated.ts"
if ! cmp -s "$contract_tmp/api.generated.ts" frontend/src/types/api.generated.ts; then
  echo 'Frontend types are stale. Run npm --prefix frontend run types:generate.' >&2
  exit 1
fi
