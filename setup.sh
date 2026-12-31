#!/bin/bash
# One-time setup: creates the virtual environment and installs the libraries.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -q -r requirements.txt
echo "Setup complete."
