#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cleanup() {
  jobs -p | xargs -r kill
}
trap cleanup EXIT

cd "$ROOT/backend"
.venv/bin/python -m uvicorn app.main:app --reload --host 0.0.0.0 --port "${BACKEND_PORT:-8787}" &

cd "$ROOT/frontend"
npm run dev -- --host 0.0.0.0 --port "${FRONTEND_PORT:-5173}" &

wait
