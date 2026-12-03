#!/usr/bin/env bash
# Create a local Python 3.11-3.13 virtual environment and install pinned dependencies.
# Usage: bash scripts/setup_env.sh
set -euo pipefail
cd "$(dirname "$0")/.."

supported() {  # true if "$1" is Python 3.11, 3.12 or 3.13
  "$1" -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] <= (3, 13))' 2>/dev/null
}
if [ -z "${PYTHON:-}" ]; then
  for candidate in python3.13 python3.12 python3.11 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 && supported "$candidate"; then
      PYTHON="$candidate"; break
    fi
  done
fi
if [ -z "${PYTHON:-}" ] || ! supported "$PYTHON"; then
  echo "error: Python 3.11, 3.12 or 3.13 not found. Install one, or set PYTHON=/path/to/python" >&2
  exit 1
fi
echo "Using $("$PYTHON" --version)"

"$PYTHON" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-dev.txt
echo "Done. Activate with: source .venv/bin/activate"
echo "Start the app with:  streamlit run app.py"
