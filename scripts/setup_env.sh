#!/usr/bin/env bash
# Create a local Python 3.12 virtual environment and install pinned dependencies.
# Usage: bash scripts/setup_env.sh
set -euo pipefail
cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-python3.12}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "error: $PYTHON not found. Install Python 3.12 or set PYTHON=/path/to/python3.12" >&2
  exit 1
fi

"$PYTHON" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-dev.txt
echo "Done. Activate with: source .venv/bin/activate"
echo "Start the app with:  streamlit run app.py"
