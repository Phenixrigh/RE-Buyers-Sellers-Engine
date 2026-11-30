#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export UV_CACHE_DIR="${UV_CACHE_DIR:-/tmp/re-engine-uv-cache}"
export UV_LINK_MODE=copy
uv sync --frozen
npm --prefix frontend ci --cache /tmp/re-engine-npm-cache
