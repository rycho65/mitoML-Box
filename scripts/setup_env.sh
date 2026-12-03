#!/usr/bin/env bash
# Create a local Python 3.11 (or 3.12) virtual environment and install pinned dependencies.
# Usage: bash scripts/setup_env.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -z "${PYTHON:-}" ]; then
  for candidate in python3.11 python3.12; do
    if command -v "$candidate" >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
  done
fi
if [ -z "${PYTHON:-}" ] || ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "error: Python 3.11 or 3.12 not found. Install one, or set PYTHON=/path/to/python" >&2
  exit 1
fi
echo "Using $("$PYTHON" --version)"

"$PYTHON" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-dev.txt
echo "Done. Activate with: source .venv/bin/activate"
echo "Start the app with:  streamlit run app.py"
