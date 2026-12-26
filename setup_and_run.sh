#!/bin/sh
set -eu
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    if ! command -v python3.12 >/dev/null 2>&1; then
        echo "Python 3.12 is required. Install Python 3.12 and run this script again." >&2
        exit 1
    fi
    python3.12 -m venv .venv
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/train.py
exec .venv/bin/python app.py
