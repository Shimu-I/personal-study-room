<h1 align="center">🧠 Personal Study Room</h1>
<p align="center">A free, fully local AI workspace for studying books, reading papers and understanding datasets.</p>
<p align="center">
  <img src="https://img.shields.io/badge/python-3.12-blue">
  <img src="https://img.shields.io/badge/streamlit-1.38-red">
  <img src="https://img.shields.io/badge/LLM-Ollama%20qwen2.5%3A3b-black">
  <img src="https://img.shields.io/badge/license-MIT-green">
  <img src="https://img.shields.io/badge/status-built%2C%20testing-yellow">
</p>

## 1. Overview
Personal Study Room is a Streamlit app with four working sections, **Study Library**, **Research Studio**, **Dataset Lab** and **Converter**, plus a **Practice** section (flashcards with spaced review) and an **Activity** dashboard that logs your study time.
It runs on a CPU-only laptop with Ollama, ChromaDB and a BGE embedding model. No paid API is used, and your files never leave your computer.

## 2. Problem Statement
Students and researchers who use cloud AI tools must upload private books and data, and those tools re-read whole documents on every question.
Paid APIs and GPUs are not available to everyone.

## 3. Proposed Solution
Each document is parsed and split into chunks once, embedded, and stored in a local ChromaDB. A question retrieves only the few relevant chunks and sends them to a small local model.
Every answer cites the book or paper and the page, and a click opens the real PDF page with the text highlighted.

## 4. Key Features
- Ask questions across your PDFs with page citations and a clickable source viewer
- Compare several papers and build an editable literature-review table (Excel / Markdown export)
- Profile CSV, Excel, image and ZIP datasets with quality checks, charts, rule-based ML advice and an optional quick baseline
- Convert PDF and Word files to clean Markdown, keeping table layout (merged cells, tables without lines, tables split over pages) and using OCR for scanned pages
- Practice: the AI writes flashcards from your books, with spaced-repetition review and Anki export
- Activity dashboard: study time per day and hour, daily goal, streaks, a focus timer, a model speed test and a full log you can export
- A calm Home page, a Features page and a step-by-step Manual (no sidebar), with a light lavender-and-cream theme and large, easy-to-read text
- Hybrid search (meaning + exact words) finds names, numbers and rare terms that meaning search misses
- One-click backup of all your data, and an optional password screen
- Three explanation modes (Student, Professional, Research) and chat export to Markdown, Word, PDF and Excel

## 5. System Architecture
![Architecture](assets/architecture.png)

![Data flow](assets/dataflow.png)

Text version:
```
PDF / DOCX / CSV / images
        │
 parse (PyMuPDF, python-docx, pandas, Tesseract OCR)
        │
 chunk (450 words, 60 overlap) ─► BGE-small embeddings ─► ChromaDB (per chat)
                                                              │
 question ─► retrieve top chunks ─► prompt + mode ─► Ollama qwen2.5:3b ─► answer + citations
```
*Documents are indexed once. Each question reads only a few chunks, so it stays fast on a CPU.*

## 6. Technology Stack
| Area | Tools |
|------|-------|
| Language | Python 3.12 |
| UI | Streamlit 1.38, Plotly, three.js r149 (3D Home picture, MIT, bundled) |
| Local LLM | Ollama, `qwen2.5:3b` |
| Retrieval | sentence-transformers (BGE-small), ChromaDB |
| Files | PyMuPDF, python-docx, openpyxl, pandas, Tesseract (optional) |
| ML | scikit-learn (quick baseline) |

## 7. How It Works
1. You add PDFs, tables or images to a chat. Each chat keeps its own private files.
2. PDFs are read (OCR if scanned), split into chunks, embedded and stored once.
3. You ask a question. The app retrieves the best chunks (at least one per paper for comparisons).
4. The local model answers from those chunks only, in the explanation mode you chose.
5. You open the cited page, export the chat, or build a literature-review table.

## 8. Screenshots / Demo
![Home page](assets/home.png)
*Home: top menu, no sidebar, one click into each tool.*

![Study Library](assets/study-library.png)
*Study Library with a PDF indexed (Library panel open). Screenshot of the empty state; answers need a real model.*

![Documentation](assets/documentation.png)
*Documentation: 15 sections, search, diagrams.*

## 9. Installation & Setup
Needs Ubuntu, Python 3.12, about 8 GB free RAM and about 10 GB free disk.
```bash
curl -fsSL https://ollama.com/install.sh | sh     # install Ollama
ollama pull qwen2.5:3b                            # about 2 GB, once
sudo apt install tesseract-ocr                    # optional, for scanned PDFs
cd <your-project-path>
./setup.sh                                        # creates .venv and installs packages
bash check_setup.sh                               # every line should show ✓ OK
```
The first PDF upload downloads the BGE-small embedding model (about 130 MB). This needs internet once.

## 10. Usage
```bash
cd <your-project-path>
ollama serve            # only if Ollama is not already running
./run.sh                # opens http://localhost:8501
```
The app opens on a **Home** page with a top menu: Home, Features, How it works, User guide, About and **Open app**. There is no permanent sidebar.
Inside the app the top bar switches between the six tools. **Library** (top right) slides open a panel with your files and recent chats, and **Guide** opens the user guide.
The full technical documentation (architecture, workflow, reproducibility, testing, limits) is on the **Docs** page of the app.
To show your GitHub link and name in the footer, fill in `GITHUB_URL` and `AUTHOR_NAME` in `app/config.py`.
If the text is still too small for you, use your browser zoom (Ctrl and +).

Optional password screen (before sharing on a network): `export PSR_PASSWORD="a-long-password"` then `./run.sh`.
Run the automatic tests: `pip install -r requirements-dev.txt` once, then `./run_tests.sh`.
On the **Activity** page you can pick the model and press **Run speed test** to see how fast it is on your computer.
Detailed notes are in `docs/PROJECT_NOTES.md` and the test checklist is in `TESTING_STATUS.md`.

## 11. Results & Evaluation
| Check | Result |
|-------|--------|
| Automated tests in `tests/` (logic, converter, flashcards, activity, screens, documentation) | 52 passed |
| Browser checks in a sandbox (stub model) | 85 passed |
| Layout at 1440 / 900 / 390 px | no horizontal overflow |
| Text contrast | all text ≥ 4.5:1 |
| Real-model answer quality and speed | **not yet measured** |

*The sandbox used a fake Ollama and stand-in embeddings, so it proves the app logic, not answer quality. Real numbers will be added after local testing.*

## 12. Project Structure
```
personal-study-room/
├── app.py                  # entry point
├── LICENSE                 # MIT
├── requirements.txt  requirements-dev.txt
├── setup.sh  run.sh  check_setup.sh  run_tests.sh
├── .streamlit/             # Streamlit settings
├── styles/theme.css        # the colour theme and fonts
├── assets/                 # screenshots and diagrams
├── docs/                   # project notes (full documentation is in the app: Docs)
├── tests/                  # automatic tests (run ./run_tests.sh)
├── app/
│   ├── llm/                # Ollama client, prompts
│   ├── parser/             # PDF text, OCR
│   ├── rag/                # chunking, embeddings, ChromaDB, hybrid search
│   ├── research/           # literature-review table
│   ├── datasets/           # loader, profile, advice, baseline, report
│   ├── converter/          # PDF/DOCX to Markdown
│   ├── practice/           # flashcards and spaced review
│   ├── export/             # chat export
│   ├── static/             # three.js (MIT) and the 3D Home scene, kept local so it works offline
│   ├── ui/                 # pages (home, guide, docs, about), top bar, theme, diagrams, 3D hero
│   ├── activity.py  backup.py  auth.py  config.py  chat_history.py
├── activity/  documents/  database/  chat_history/  exports/   # your data (local only)
```

## 13. Limitations
- A 3B model on a CPU can miss details, so check the cited page.
- OCR reads printed text only; PDF layout in the Converter is guessed from font sizes, and tables without lines are found by column alignment, so check them.
- Activity time is an estimate from your clicks: a gap over 5 minutes counts as a break (the focus timer is exact).
- Flashcards are written by a small model, one per passage: check them. Cards are not multiple choice.
- Hybrid search and speed have only been tested with a stand-in model, not yet with real embeddings.
- Literature-review cells are AI drafts. Word text boxes, footnotes and equations are skipped.
- No login, so do not expose the app to the internet without adding one.

## 14. Future Improvements
- Measure answer quality on a small question set and report it here
- A free-tier online deployment (the optional password screen exists; HTTPS is still needed)
- Per-user libraries
- Larger model option for machines with more RAM

## 15. Contributors
- [Your Name](https://github.com/your-username): design, development and testing (built with Claude as a coding assistant)

## 16. License
This project is licensed under the MIT License. See [LICENSE](LICENSE).
