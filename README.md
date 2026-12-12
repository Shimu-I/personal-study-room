# Personal Study Room

> An offline study assistant: ask questions about your own PDFs and get answers that cite the page. It runs on a normal CPU-only computer, so students can keep studying when the Wi-Fi or the power is out (on battery).

**Key outcome:** 52 automated tests pass. Answer quality and speed with the real model are **not measured yet**.
**Primary Category:** AI Engineering (retrieval-augmented generation) | **Status:** In Progress (real-model evaluation pending)

## Project Preview & Demo

<p align="center"><img src="assets/home.png" alt="Home page" width="900"></p>

| | |
|---|---|
| <img src="assets/study-library.png" width="440"><br>Study Library | <img src="assets/converter.png" width="440"><br>Converter |

No demo video or live demo yet. The app runs locally.

## Key Features

- **Study Library:** ask questions about PDFs, get streamed answers with page citations, and open the cited page with the matching words marked. OCR for scanned pages (printed text).
- **Research Studio:** several papers per chat, comparison questions, and an editable literature-review table exported to Excel or Markdown.
- **Practice:** AI-made flashcards with spaced review (Leitner boxes) and Anki export.
- **Converter:** PDF and Word to Markdown (headings, lists, tables, links, pictures).
- **Dataset Lab:** data-quality checks, charts, rule-based ML advice and a quick scikit-learn baseline for CSV, Excel and image data.
- **Activity and backup:** study time, daily goal, focus timer, one-click backup, optional password.

## Results & Evaluation

**Method:** automated tests (`tests/`) and browser checks in a headless Chromium with a stand-in (fake) Ollama server and stand-in embeddings. These prove the app logic and interface. They do **not** measure answer quality or speed. There is no benchmark question set and no baseline yet.

| Metric | Baseline | Final |
| ------ | -------- | ----- |
| Automated tests passing | not applicable | 52 of 52 |
| Browser checks (stand-in model) | not applicable | 85 passed |
| Horizontal overflow at 1440, 900, 390 px | not applicable | none found |
| Answer quality (real `qwen2.5:3b`) | not measured | not measured |
| Speed (first word, words per second) | not measured | not measured |

The app has a built-in speed test (Activity page) that reports both speed numbers on your machine.

## Problem & Motivation

I started this for days with **no electricity or Wi-Fi** when I still need to study from my own resources. Most AI study tools stop working offline, need private books and notes uploaded to a website, and charge a monthly fee. Answers are also hard to trust without a source, so every answer here cites its pages.

## Technical Architecture

<p align="center"><img src="assets/architecture.png" alt="System architecture" width="760"></p>

1. **Add a file:** PDF text is extracted with PyMuPDF (Tesseract OCR if a page has under 20 characters), split into 450-word chunks with 60 words of overlap, embedded with BGE-small-en-v1.5 and stored in ChromaDB, separately for each chat.
2. **Ask a question:** meaning search and exact-word search run together and are merged with reciprocal rank fusion (k=60). The top 3 excerpts (4 in Research Studio) and the last 4 chat messages go to the model.
3. **Answer:** Ollama runs `qwen2.5:3b` locally (context 4096, up to 600 tokens, temperature 0.3) and streams the answer. Page citations open the original page in a viewer.

<p align="center"><img src="assets/dataflow.png" alt="Data flow" width="860"></p>

## Tech Stack

| Component | Technologies |
| --------- | ------------ |
| Language | Python 3.12 |
| Interface | Streamlit 1.38, Plotly, custom CSS, three.js r149 (Home picture, bundled) |
| ML / AI | Ollama with `qwen2.5:3b`, sentence-transformers (BAAI/bge-small-en-v1.5), scikit-learn |
| Data / Storage | ChromaDB, PyMuPDF, python-docx, openpyxl, pandas, Tesseract OCR; plain files in the project folder |
| Tooling | pytest, shell scripts (`setup.sh`, `run.sh`, `check_setup.sh`, `run_tests.sh`) |

## Data

There is no training dataset. The app works on documents you add (PDF; CSV, Excel and images for Dataset Lab). Everything stays in your project folder.

- **Embedding model:** BAAI/bge-small-en-v1.5, about 130 MB, downloaded once from Hugging Face on first use, then loaded from disk.
- **Language model:** `qwen2.5:3b`, about 2 GB, downloaded once with `ollama pull qwen2.5:3b`. Check the licence on its Ollama page before redistributing.

## Project Structure

```
personal-study-room/
├── app.py                 entry point
├── app/
│   ├── llm/               Ollama client, prompts, model choice, speed test
│   ├── parser/            PDF text and OCR
│   ├── rag/               chunker, embeddings, ChromaDB store, hybrid search, ingest
│   ├── research/          literature-review table
│   ├── datasets/          loader, profile, advice, baseline, report
│   ├── converter/         PDF and Word to Markdown
│   ├── practice/          flashcards
│   ├── export/            chat export
│   ├── ui/                pages, top bar, theme, diagrams, 3D Home picture
│   ├── static/            three.js (MIT) and the 3D scene
│   └── activity.py  backup.py  auth.py  config.py ...
├── styles/theme.css       colour theme
├── tests/                 52 automated tests
├── docs/                  user manual, notes, trackers, portfolio
├── assets/                screenshots and diagrams
├── requirements.txt  requirements-dev.txt
└── setup.sh  run.sh  check_setup.sh  run_tests.sh
```

## Installation & Setup

**Prerequisites:** Ubuntu, Python 3.12, about 8 GB free RAM and 10 GB disk. Do the downloads while you have internet.

```bash
curl -fsSL https://ollama.com/install.sh | sh      # install Ollama
ollama pull qwen2.5:3b                             # model, about 2 GB
sudo apt install tesseract-ocr                     # optional, for scanned PDFs

git clone https://github.com/Shimu-I/personal-study-room.git
cd personal-study-room
./setup.sh                                         # creates .venv, installs packages
bash check_setup.sh                                # every required line should show ✓
```

The first PDF you add downloads the embedding model (internet needed once). After that the app works offline.

## Usage

```bash
ollama serve            # only if Ollama is not already running
./run.sh                # opens http://localhost:8501
```

1. Open **Study Library**, press **Library** (top right) and add a PDF under **Sources**. Wait for **✓ Ready**.
2. Ask a question at the bottom, for example: `What are the stages of mitosis?`
3. The answer appears with page buttons. Click one to check it against the original page.

Optional password: `export PSR_PASSWORD="a-long-password"` before `./run.sh`. Full instructions for every tool: [docs/USER_MANUAL.md](docs/USER_MANUAL.md).

## Reproduce Results

```bash
pip install -r requirements-dev.txt
./run_tests.sh
```

- **Seed:** not applicable (no training)  **Hardware:** tests ran in a cloud sandbox, CPU only, Python 3.13 (exact hardware not recorded)
- **Expected:** `52 passed`  **Run time:** about 3 to 6 seconds in that sandbox

Browser checks and the offline test need your own machine; see the checklist in [docs/TESTING_STATUS.md](docs/TESTING_STATUS.md).

## Failure Cases

Problems found when I ran earlier versions on my own computer. They were changed in code afterwards but **I have not re-tested them with the real model yet**:

| What went wrong | Why | Change made |
| --------------- | --- | ----------- |
| The model said "you haven't provided any text" although a PDF was added | Excerpts were not placed next to the question | Excerpts now sit beside the question; history trimmed |
| Answers were too slow | Too much text sent to a 3B model on a CPU | 3 excerpts, shorter history, context 4096 |
| A scanned class-note PDF gave no text | No text layer in the file | Tesseract OCR added |

Still weak by design: the 3B model can miss details or be wrong, tables in multi-column PDFs convert poorly, and OCR cannot read handwriting. Always check the cited page.

## Limitations & Future Work

- Answer quality and speed are not measured; offline use is designed in but not yet tested during a real outage.
- OCR reads printed text only; embeddings are English-oriented; single local user, no login for internet use.
- Tested with a stand-in model and in Chromium only (not Firefox, Safari or a real phone).
- **Planned, not implemented:** a small question set with known pages to measure answer quality, multilingual embeddings, better multi-column table handling, easier packaging.

## Contributors & Acknowledgements

- [Shimu-I](https://github.com/Shimu-I): design, development and testing (built with Claude as a coding assistant)
- External resources: [Ollama](https://ollama.com), Qwen2.5 (Alibaba Cloud), BGE (BAAI), [ChromaDB](https://www.trychroma.com), [Streamlit](https://streamlit.io), [three.js](https://threejs.org) (MIT, `app/static/three.LICENSE.txt`)

## License

MIT License. See [LICENSE](LICENSE).
