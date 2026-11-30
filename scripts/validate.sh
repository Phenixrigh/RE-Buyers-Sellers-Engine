#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
.venv/bin/ruff check backend pipelines scripts
.venv/bin/pytest -q
bash scripts/check_contracts.sh
npm --prefix frontend test
npm --prefix frontend run build
