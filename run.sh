#!/bin/bash
# ===================================================
# run.sh — run this every time you want to launch the app
# Assumes setup.sh has already been run once.
# ===================================================
set -e

if [ ! -d ".venv" ]; then
    echo "❌ No .venv found. Run ./setup.sh first."
    exit 1
fi

echo "Activating virtual environment..."
. .venv/bin/activate

echo "Launching Personal Study Room..."
streamlit run app.py
