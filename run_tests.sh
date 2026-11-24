#!/usr/bin/env bash
# Runs the automatic tests. Usage:  ./run_tests.sh
# First time only:  source .venv/bin/activate && pip install -r requirements-dev.txt
set -e
cd "$(dirname "$0")"
source .venv/bin/activate
python -m pytest -q tests
