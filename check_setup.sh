#!/usr/bin/env bash
# check_setup.sh — tells you what is installed and what is missing.
# Run from the project folder:   bash check_setup.sh
# Every line starts with a symbol AND a word:  ✓ OK   ⚠ Warning   ✕ Missing

ok()   { echo "✓ OK       $1"; }
warn() { echo "⚠ Warning  $1"; }
bad()  { echo "✕ Missing  $1"; }

cd "$(dirname "$0")" || exit 1
echo "Personal Study Room — setup check"
echo "---------------------------------"

# 1. virtual environment + Python packages
if [ -d ".venv" ]; then ok "virtual environment (.venv) found"; else bad "virtual environment — run: python3 -m venv .venv"; fi
PY=".venv/bin/python"; [ -x "$PY" ] || PY="python3"
for pkg in streamlit chromadb sentence_transformers pymupdf docx openpyxl pandas plotly sklearn requests; do
  if "$PY" -c "import $pkg" >/dev/null 2>&1; then ok "python package: $pkg"; else bad "python package: $pkg — run: source .venv/bin/activate && pip install -r requirements.txt"; fi
done

# 2. Ollama + model
if command -v ollama >/dev/null 2>&1; then
  ok "ollama is installed"
  if curl -s --max-time 3 http://localhost:11434/api/tags >/dev/null 2>&1; then
    ok "ollama is running"
    if curl -s --max-time 3 http://localhost:11434/api/tags | grep -q "qwen2.5:3b"; then ok "model qwen2.5:3b is downloaded"; else bad "model — run: ollama pull qwen2.5:3b"; fi
  else
    warn "ollama is not running — start it with: ollama serve"
  fi
else
  bad "ollama — see README.md (Ollama section)"
fi

# 3. Tesseract (only needed for scanned PDFs)
if command -v tesseract >/dev/null 2>&1; then ok "tesseract (OCR) is installed"; else warn "tesseract not installed (only needed for scanned PDFs) — run: sudo apt install tesseract-ocr"; fi

# 4. folders
for d in chat_history database documents/books documents/datasets documents/markdown documents/reviews; do
  if [ -d "$d" ]; then ok "folder $d"; else warn "folder $d missing (it is created automatically when needed)"; fi
done
echo "---------------------------------"
echo "Start the app with:  source .venv/bin/activate && streamlit run app.py"
