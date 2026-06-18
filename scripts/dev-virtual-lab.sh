#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

BACKEND_HOST="${VIRTUAL_LAB_BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${VIRTUAL_LAB_BACKEND_PORT:-8000}"
FRONTEND_HOST="${VIRTUAL_LAB_FRONTEND_HOST:-127.0.0.1}"
FRONTEND_PORT="${VIRTUAL_LAB_FRONTEND_PORT:-3000}"

if [[ -x "$BACKEND_DIR/.venv/bin/python" ]]; then
  PYTHON_BIN="$BACKEND_DIR/.venv/bin/python"
elif [[ -x "$BACKEND_DIR/venv/bin/python" ]]; then
  PYTHON_BIN="$BACKEND_DIR/venv/bin/python"
else
  echo "Backend virtualenv not found. Expected backend/.venv/bin/python or backend/venv/bin/python." >&2
  exit 1
fi

if [[ ! -d "$FRONTEND_DIR/node_modules" ]]; then
  echo "Frontend dependencies not found. Run 'cd frontend && npm install' first." >&2
  exit 1
fi

if command -v lsof >/dev/null 2>&1; then
  if lsof -ti tcp:"$BACKEND_PORT" >/dev/null 2>&1; then
    echo "Backend port $BACKEND_PORT is already in use." >&2
    exit 1
  fi

  if lsof -ti tcp:"$FRONTEND_PORT" >/dev/null 2>&1; then
    echo "Frontend port $FRONTEND_PORT is already in use." >&2
    exit 1
  fi
fi

pids=()

cleanup() {
  local exit_code=$?
  trap - INT TERM EXIT

  for pid in "${pids[@]:-}"; do
    kill "$pid" 2>/dev/null || true
  done

  wait "${pids[@]:-}" 2>/dev/null || true
  exit "$exit_code"
}

trap cleanup INT TERM EXIT

(
  cd "$BACKEND_DIR"
  "$PYTHON_BIN" -m uvicorn main:app --host "$BACKEND_HOST" --port "$BACKEND_PORT"
) &
pids+=($!)

(
  cd "$FRONTEND_DIR"
  NEXT_PUBLIC_API_URL="http://$BACKEND_HOST:$BACKEND_PORT" \
    npm run dev -- --hostname "$FRONTEND_HOST" --port "$FRONTEND_PORT"
) &
pids+=($!)

echo "Backend:  http://$BACKEND_HOST:$BACKEND_PORT"
echo "Frontend: http://$FRONTEND_HOST:$FRONTEND_PORT/virtual-lab"
echo "Press Ctrl+C to stop both services."

wait "${pids[@]}"
