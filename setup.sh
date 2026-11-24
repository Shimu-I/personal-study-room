#!/bin/bash
# ===================================================
# setup.sh — run this ONCE per machine
# Creates the virtual environment and installs deps.
# ===================================================
set -e  # stop immediately if any command fails

echo "Creating virtual environment (.venv)..."
python3 -m venv .venv

echo "Activating virtual environment..."
. .venv/bin/activate

echo "Upgrading pip..."
pip install --upgrade pip --quiet

echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete."
echo "Next time, just run:  ./run.sh"
