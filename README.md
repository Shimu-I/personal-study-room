<h1 align="center">🧠 Personal Study Room</h1>
<p align="center"><b>Ask questions about your own PDFs. Get answers with the page they came from.</b><br>
Free · private · runs on your computer, no GPU and no cloud.</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12-blue">
  <img src="https://img.shields.io/badge/streamlit-1.38-red">
  <img src="https://img.shields.io/badge/LLM-Ollama%20qwen2.5%3A3b-black">
  <img src="https://img.shields.io/badge/vector%20DB-ChromaDB-orange">
  <img src="https://img.shields.io/badge/license-MIT-green">
</p>

<p align="center"><img src="assets/home.png" alt="Home page with the interactive 3D pages" width="900"></p>

## What it does

Add a PDF, ask a question, and a small local model (`qwen2.5:3b` through Ollama) answers from the most relevant passages and **cites the page**. Click a citation to open the original page with the text marked. Nothing is uploaded anywhere.

## Tools

| | |
|---|---|
| <img src="assets/study-library.png" width="440"><br>**Study Library**: PDF Q&A with page citations, OCR for scans, export to Word / PDF / Excel | <img src="assets/converter.png" width="440"><br>**Converter**: PDF and Word to Markdown (headings, lists, tables, links) |
| <img src="assets/practice.png" width="440"><br>**Practice**: flashcards from your sources with spaced review | <img src="assets/documentation.png" width="440"><br>**Docs**: 15-section technical documentation inside the app |

Also: **Research Studio** (multi-paper questions, literature-review table), **Dataset Lab** (data checks, charts, rule-based ML advice, quick baseline) and an **Activity** dashboard (study time, goals, backup).

## How it works

<p align="center"><img src="assets/dataflow.png" alt="Data flow: adding a file and asking a question" width="860"></p>

450-word chunks → BGE-small embeddings → ChromaDB → hybrid search (meaning + exact words) → top excerpts + question → local model → answer with citations.

## Quick start (Ubuntu)

```bash
curl -fsSL https://ollama.com/install.sh | sh      # install Ollama
ollama pull qwen2.5:3b                             # about 2 GB, once
sudo apt install tesseract-ocr                     # optional, for scanned PDFs

git clone https://github.com/Shimu-I/personal-study-room.git
cd personal-study-room
./setup.sh                                         # creates .venv, installs packages
./run.sh                                           # opens http://localhost:8501
```

Needs Python 3.12, about 8 GB free RAM and 10 GB disk. The first upload downloads the embedding model (about 130 MB). `bash check_setup.sh` checks your setup.

## Tech stack

Python · Streamlit · Plotly · three.js · Ollama · sentence-transformers (BGE-small) · ChromaDB · PyMuPDF · python-docx · openpyxl · Tesseract · pandas · scikit-learn · pytest

## Status and honest limits

- **52 automated tests pass.** The app was also checked in a headless browser with a stand-in model.
- **Real answer quality and speed are not measured yet.** A 3B model on a CPU can miss details, so check the cited page.
- OCR reads printed text only. No login: do not expose the app to the internet.

## Documentation

| | |
|---|---|
| [`docs/PROJECT_NOTES.md`](docs/PROJECT_NOTES.md) | Build notes and phase history |
| [`docs/PORTFOLIO.md`](docs/PORTFOLIO.md) | Portfolio write-up |
| [`docs/TESTING_STATUS.md`](docs/TESTING_STATUS.md) | What is tested, and the checklist |
| [`docs/PROGRESS.md`](docs/PROGRESS.md) · [`docs/RUN_LOG.md`](docs/RUN_LOG.md) | Progress and run log |

The full technical documentation is also in the app (**Docs** in the top bar).

## Structure

```
app.py          entry point            app/    code (llm, rag, parser, ui, ...)
styles/         theme                  tests/  52 automated tests
docs/           notes and trackers     assets/ screenshots and diagrams
```

## Author and license

Built by [Shimu-I](https://github.com/Shimu-I) with Claude as a coding assistant. Licensed under the [MIT License](LICENSE). three.js is MIT-licensed (`app/static/three.LICENSE.txt`).
