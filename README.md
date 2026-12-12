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

## Summary

Personal Study Room is a local study app. Add your own PDFs, ask a question, and a small AI model running on your computer answers from your files and **cites the page**. Once it is set up it needs **no internet**, so you can keep studying when the Wi-Fi is down or the power is out (on a laptop battery).

## Problem

I started this for the days when there is **no electricity or no Wi-Fi** and I still need to study. Most AI study tools:

- stop working without the internet,
- need your private books and notes uploaded to a website,
- charge a monthly fee, and
- give answers with no way to check them.

## Solution

Everything runs on your own machine: a local model (`qwen2.5:3b` through Ollama), a local search index (ChromaDB) and your own files. Every answer shows the pages it used, and one click opens the original page with the text marked, so you can check it. Download the model once while you have internet; after that it works offline.

## Features, with examples

| Feature | Example |
|---|---|
| **Ask your PDFs** (Study Library) | Add your biology notes, ask "What are the stages of mitosis?", get the answer with pages 14 and 15 cited. |
| **Scanned pages** (OCR) | A photographed class note becomes searchable text (printed text only). |
| **Compare papers** (Research Studio) | Ask "Compare the methods of these papers" across several PDFs; build a literature-review table and export it to Excel. |
| **Flashcards** (Practice) | Make 10 cards from a chapter, review them with spaced boxes (1, 3, 7, 14, 30 days), export to Anki. |
| **PDF/Word to Markdown** (Converter) | Turn lecture slides or a Word file into clean notes with headings, lists and tables. |
| **Understand a dataset** (Dataset Lab) | Load a CSV, see missing values and charts, get rule-based ML advice and a quick baseline. |
| **Track your study** (Activity) | Daily goal, streak, focus timer, one-click backup of all your data. |
| **Export** | Save a chat as Markdown, Word, PDF or Excel. |

## Screenshots

| | |
|---|---|
| <img src="assets/study-library.png" width="440"><br>**Study Library** | <img src="assets/converter.png" width="440"><br>**Converter** |
| <img src="assets/practice.png" width="440"><br>**Practice** | <img src="assets/documentation.png" width="440"><br>**Docs inside the app** |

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

Needs Python 3.12, about 8 GB free RAM and 10 GB disk. **Do this part while you have internet:** the first PDF you add downloads the search model (about 130 MB). After that, everything works offline. `bash check_setup.sh` checks your setup.

## How to use (5 steps)

1. Start Ollama if needed (`ollama serve`) and run `./run.sh`.
2. Open **Study Library** and press **Library** (top right).
3. Add a PDF under **Sources** and wait for **✓ Ready**.
4. Type a question at the bottom and press Enter.
5. Click a page button under the answer to check it against the original page.

The full guide, with every tool, limits and fixes, is in the **[User Manual](docs/USER_MANUAL.md)** (also inside the app under **User guide**).

## Tech stack

Python · Streamlit · Plotly · three.js · Ollama · sentence-transformers (BGE-small) · ChromaDB · PyMuPDF · python-docx · openpyxl · Tesseract · pandas · scikit-learn · pytest

## Status and honest limits

- **52 automated tests pass.** The app was also checked in a headless browser with a stand-in model.
- **Offline use is designed in but not yet tested during a real outage.** Turn Wi-Fi off once and try it before you rely on it.
- **Real answer quality and speed are not measured yet.** A 3B model on a CPU can miss details, so check the cited page.
- OCR reads printed text only. No login: do not expose the app to the internet.

## Documentation

| | |
|---|---|
| [`docs/USER_MANUAL.md`](docs/USER_MANUAL.md) | **User manual**: set-up, every tool, fixes |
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
