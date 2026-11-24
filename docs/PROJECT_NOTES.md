# 🧠 Personal Study Room

A local AI-powered workspace for studying books, research papers, and datasets.
Runs entirely on your own laptop using free, open-source tools — no paid APIs,
no OpenAI, no internet dependency once set up.

> Built as a portfolio project for Data Scientist / ML Engineer / AI Engineer /
> Research Engineer roles.

---

## 📌 Project Status

**Current phase: Phase 9 — Final polish ✅ (all 9 phases built)**

> 📋 Keep track of what you've run and what's pending in **[`RUN_LOG.md`](RUN_LOG.md)**.

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Project setup, Streamlit skeleton, sidebar, local chat history | ✅ Done |
| 2 | Ollama integration — real local LLM chat | ✅ Done |
| 3 | PDF upload, chunking, embeddings, ChromaDB, RAG answers | ✅ Done |
| 3.5 | Three-panel UI (nav / chat / export), deletable chat history, chat export (md/docx/pdf/xlsx), scanned-PDF bug fix | ✅ Done |
| 3.6 | Sources moved into sidebar (stacked w/ nav), per-chat source isolation (NotebookLM-style notebooks), Studio panel restyled as a card grid | ✅ Done |
| 3.7 | Fix "model ignores my PDF" (context overflow), much faster answers on CPU, overview questions ("what is this about?") read the opening pages, quiet terminal | ✅ Done |
| 3.8 | Dark professional theme, redesigned sidebar (source status badges, chat menu with delete confirmation), welcome screen + suggested prompts, header with live Ollama status, visible Stop button, compact export panel, responsive tablet/phone layout | ✅ Done |
| 3.9 | OCR for scanned PDFs (Tesseract): automatic on upload, **Run OCR** button for files already uploaded, page-by-page progress, clear install hint; version label in the sidebar; `RUN_LOG.md` tracker | ✅ Done |
| 4 | **Clickable citations**: click a source under an answer to open the real PDF page with the cited text highlighted, page-by-page navigation, and the exact excerpt the AI was given. Also fixes tablet layout (long chat titles, header overlap) | ✅ Done |
| 5 | **Research Studio** — upload several papers, ask across all of them (every paper cited and guaranteed a place in comparisons), pick which papers a question covers, research-specific suggested prompts | ✅ Done |
| 6 | **Literature review table** — the AI fills one row per paper (title, authors, year, problem, method, dataset, metrics, results, limitations, future work, pages used); you edit it; export Excel / Markdown | ✅ Done |
| 7 | **Dataset Lab** — upload CSV / TSV / Excel / images / ZIP; overview, data-quality checks, Plotly charts, rule-based ML advice, optional quick baseline, Markdown report; chat that knows your data | ✅ Done |
| 8 | **Converter** — PDF and Word → Markdown (headings, bold/italic, lists, tables, links, pictures, OCR for scanned pages), preview, download .md / .zip | ✅ Done |
| 9 | **Final polish** — `check_setup.sh` health check, measured colour contrast (all text ≥ 4.5:1, WCAG AA), final documentation | ✅ Done |

This README is updated at the end of every phase so you always have an
up-to-date picture of what exists and what's next.

---

## 🧩 Features (target — full project)

### 1. 📚 Study Library
Personal AI tutor for your AI/ML books. Upload PDFs, ask questions, get
answers with book/chapter/page citations that jump straight to that page.
Supports Student / Professional / Research explanation modes.

### 2. 🔬 Research Studio
NotebookLM-style assistant for research papers (PDF, DOCX, Markdown).
Summarizes papers individually or together, extracts methodology, dataset,
results, limitations, and exports a one-click literature review Excel sheet.

### 3. 📊 Dataset Lab
Upload CSV/XLSX/images/ZIP datasets and get an explanation of the data,
target column detection, missing values, class imbalance, recommended
preprocessing, model choices, and evaluation metrics — with reasoning.

### Bonus: PDF/DOCX → Markdown Converter
Extracts only the sections you choose (Abstract, Methodology, Results...)
into a clean, token-efficient Markdown file, which also feeds the RAG system.

---

## 🏗️ Architecture (Phase 1 snapshot)

```
personal-study-room/
│
├── app.py                  # Streamlit entry point (run this file)
├── app/
│   ├── __init__.py
│   ├── config.py             # Model name, Ollama host + all speed/quality knobs, in one place
│   ├── sidebar.py            # Branding, module nav, recent chats list
│   ├── chat_ui.py            # Chat message area + input box + Ollama status banner
│   ├── chat_history.py       # Saves/loads chats as local JSON files
│   └── llm/
│       ├── __init__.py
│       ├── ollama_client.py   # Talks to Ollama's REST API (status, streaming chat)
│       └── prompts.py          # Builds system prompt per Explain Mode + RAG context
├── app/parser/
│   ├── __init__.py
│   └── pdf_parser.py           # Extracts text + page numbers + chapter headings from PDFs
├── app/rag/
│   ├── __init__.py
│   ├── chunker.py               # Splits pages into ~500-800 token overlapping chunks
│   ├── embeddings.py             # BGE Small embedding model (cached)
│   ├── vector_store.py            # ChromaDB storage/retrieval for Study Library
│   └── ingest.py                   # Orchestrates: save PDF → parse → chunk → embed → store
├── app/export/
│   ├── __init__.py
│   └── chat_export.py            # Builds .md / .docx / .pdf / .xlsx from a conversation
├── app/export_panel.py           # Right-hand "Studio" panel: card grid (md/docx/pdf/xlsx)
│
├── database/                # ChromaDB persistent storage (chunks tagged with chat_id)
├── documents/
│   ├── books/
│   │   └── <chat_id>/          # Each chat's uploaded PDFs live in their own folder
│   ├── papers/                # (papers are stored per chat in documents/books/)
│   └── markdown/              # Converted markdown files — Phase 8
├── exports/
│   ├── excel/                  # Literature review exports — Phase 6
│   └── markdown/                # Markdown exports — Phase 6/8
├── chat_history/             # Saved chat sessions (.json) — never auto-deleted
│
├── .streamlit/config.toml     # Silences the torch file-watcher warning, disables usage stats
├── requirements.txt
├── .gitignore
└── README.md
```

At this stage, only `app.py` and the three files inside `app/` contain
real logic. Everything else is scaffolding for future phases.

### Target architecture (where `app/` is heading)

As RAG, the local LLM, parsing, and exports get introduced, the flat
`app/` package will split into focused sub-packages — one clear
responsibility each, which is what makes the project easy to explain
in an interview:

```
app/
├── ui/          # Streamlit screens (sidebar, chat, uploaders) — Phase 1–9
├── rag/          # Chunking, embeddings, ChromaDB retrieval — Phase 3
├── llm/           # Ollama client, prompt templates, explain-mode logic — Phase 2
├── parser/         # PDF/DOCX/CSV parsing, PDF→Markdown converter — Phase 3, 8
├── export/          # Excel (openpyxl) + Markdown export — Phase 6
└── dataset/          # Dataset Lab: CSV/image/ZIP analysis, model recs — Phase 7
```

Each module gets its **own** database namespace, embeddings, and chat
history — Study Library, Research Studio, and Dataset Lab never mix data:

```
database/
├── study/        # ChromaDB collection for books
├── research/      # ChromaDB collection for papers
└── datasets/       # Metadata for uploaded datasets

chat_history/
├── study.json
├── research.json
└── dataset.json
```

### Why this avoids the "NotebookLM re-reads everything" token problem

The app must never re-feed whole documents into the LLM on every
question. Instead, each upload goes through a one-time pipeline:

1. Upload PDF/DOCX
2. Convert to clean Markdown (strips noise, keeps structure)
3. Split into small chunks (~500–800 tokens each)
4. Embed each chunk **once** with BGE Small and store in ChromaDB
5. Every future question retrieves only the top-matching chunks

This means 100 research papers stay searchable without ever reloading
their full text — only a handful of relevant chunks are sent to the
LLM per question.

---

## 🖥️ UI Layout (dark workspace, Phase 3.8)

A three-part workspace in a dark theme (design tokens below):

- **Left sidebar — navigation, sources, chats** (`app/sidebar.py`)
  - Brand block, then **Study Library / Research Studio / Dataset Lab**
    and **New chat**. The active section is a filled blue button with a
    "Current section" tooltip (not colour alone).
  - **Sources** (Study Library): drag-and-drop uploader, a hint with the
    supported format/size, then one card per file with its **full file
    name** (wraps, never truncated) and a status badge:
    `✓ Ready` (+ chunk count), `… Processing`, `✕ Failed` (+ reason),
    `⚠ OCR required` (scanned PDF — text can't be extracted yet).
    **Manage** opens a menu to remove a source (asks to confirm).
  - **Recent chats**: title + "x min ago", the open chat is highlighted
    ("Current chat"), a **⋯ menu** per chat → *Delete chat* (confirmation
    dialog, also deletes that chat's sources). Shows the latest 6 with
    **View all (N)**.
- **Center — the study area** (`app/chat_ui.py`)
  - Header: section name, a **live Ollama status pill** (Connected ·
    model name / Model missing / Ollama offline — checked on every run,
    never hard-coded) and **Clear chat** (with confirmation).
  - Empty chat → welcome screen with four **suggested prompts** (they use
    the normal chat pipeline; disabled until the chat has a readable
    source).
  - Conversation: answers stream live; a **Stop generating** button is
    shown while writing — pressing it keeps the text written so far and
    marks it "*generation stopped*". Citations sit in a separate
    **Sources (n)** drop-down (file name, chapter, page).
  - Composer pinned at the bottom: *"Ask a question about your
    documents..."*, multi-line (Shift+Enter), disabled with a clear
    message if Ollama isn't reachable.
- **Right panel — Export & settings** (`app/export_panel.py`)
  - Four rows: **Markdown** (instant download), **Word / PDF / Excel**
    (*Generate* → spinner → *Download*). A Download button only exists
    once a file was really built from the **current** conversation (if
    the chat grows, it goes back to *Generate*). Failures show an error.
  - **Chat settings** (collapsible): Explanation mode. Model and number
    of retrieved excerpts are shown read-only (edit `app/config.py`).
  - **Quick tips**, visually secondary.

**Responsive behaviour** (`styles/theme.css`)

| Width | What you get |
|---|---|
| Large desktop (> 1100 px) | Sidebar + center + right export panel |
| Tablet / small laptop (≤ 1100 px) | Right panel hidden; an **Export** menu appears in the header instead (same buttons + Explanation mode). Sidebar collapses with Streamlit's arrow |
| Phone (≤ 640 px) | Single column, sidebar collapsed by default, ≥ 44 px touch targets, no horizontal scrolling |

**Note on "hover to expand":** Streamlit can't expand a panel on
mouse-hover, so the sidebar uses Streamlit's built-in collapse arrow.

### 📖 Source viewer (Phase 4)

Under every new answer, **Sources (n) — click to open the page** lists each
citation as a button (`file name · pages`). Click one to open a window with:

- the **real PDF page**, drawn as an image (works in every browser),
- the cited text **highlighted in yellow** when the page has a text layer,
- **Previous / Next** buttons and "Page X of N",
- an **Excerpt the AI was given** drop-down, so you can compare the answer
  with exactly what the model read. Press **Esc** or ✕ to close.

Good to know: scanned pages (read with OCR) show the page image **without**
a highlight, because they have no text layer to search. The PDF file itself
is never modified. Chats saved before v9 keep their plain-text citations.

### 🔬 Research Studio (Phase 5)

Click **Research Studio** in the left menu (each section starts its own clean
chat and keeps its own papers).

1. Add one or more research PDFs under **Papers** (scanned ones use OCR as usual).
2. Ask across all papers, or use **Ask about** to limit a question to some of them.
3. Questions like "compare…", "each paper", "summarize each paper" are
   answered with at least one excerpt from **every** selected paper, so no
   paper is silently left out. The AI is told to name the paper for each claim
   and to write "not stated" instead of guessing.
4. Under each answer, **Sources** are clickable (Phase 4 viewer).

Limits: the 3B model reads about 4 excerpts per question (`RESEARCH_TOP_K` in
`app/config.py`), so with many papers ask about 2–4 at a time. The
literature-review Excel table comes in Phase 6.

### 📑 Literature review (Phase 6)

In **Research Studio**, add your papers, then press **Open table** in the
right-hand **Literature review** card (on narrow screens: header **Export** menu).

1. **Build table** — the local model reads each paper (title/abstract pages plus
   passages about datasets, results and limitations) and fills one row.
   About 1–2 minutes per paper on a CPU. Each finished paper is saved at once
   (`documents/reviews/<chat>.json`), so you can stop and continue later.
2. **Edit** — double-click any cell to fix it. Edits are saved.
3. **Export** — **Download Excel** (formatted sheet + an "About" sheet) or
   **Download Markdown** (summary table + one section per paper).

Every cell is an AI draft. The **Pages used** column says where to check it.
"not stated" means the excerpts did not contain that item.

### 📊 Dataset Lab (Phase 7)

Click **Dataset Lab**, then add files under **Datasets** (CSV, TSV, Excel `.xlsx`,
images, or a ZIP of those). ZIPs are unpacked safely (unsafe paths are ignored,
max 3000 files / 500 MB). Open the **Data explorer**:

| Tab | What you get |
|---|---|
| Overview | rows, columns, missing %, duplicates; first rows; per-column types |
| Quality | findings marked **✕ Problem / ⚠ Warning / ℹ Note** (missing values, duplicates, outliers, numbers stored as text, ID-like columns, too-few rows) |
| Charts | distribution, category counts, correlation heatmap, scatter, missing values |
| Machine learning | pick a target column → task type, columns to drop, leakage warnings, preprocessing, models to try, metrics; **Run quick baseline** compares a dummy, a simple model and a Random Forest (scikit-learn, 3-fold) |
| Images | images per folder (folder name = label), size/colour-mode check, class-imbalance and transfer-learning advice, thumbnails |

Numbers come from pandas (exact). ML advice is rule-based with reasons, not AI
guesses. The chat also receives a short profile of your tables, so you can ask
"which column should I predict?". **Download dataset report** saves everything as Markdown.
Files are kept in `documents/datasets/<chat>/`. Tables are limited to the first 200,000 rows.
New packages: `plotly`, `scikit-learn` (`pip install -r requirements.txt`).

### 🔄 Converter (Phase 8)

Click **Converter** (no chat here, it is a one-page tool).

1. Add one or more `.pdf` / `.docx` files.
2. Optional **Options**: remove repeated page headers/footers and page numbers, mark page
   breaks (`<!-- page N -->`), include pictures, read scanned pages with OCR.
3. **Convert**. Each file gets a card with **Preview** (rendered), **Markdown** (raw text),
   warnings (⚠) and **Download .md** (or **.zip** with the pictures). **Download all (.zip)** at the top.

| Found in a PDF | Written as |
|---|---|
| text clearly bigger than the body | `#`, `##`, `###` headings (biggest first) |
| bold / italic | `**bold**`, `*italic*` |
| bullets and numbers | `-` and `1.` lists |
| ruled tables | Markdown tables |
| scanned pages (needs Tesseract) | plain OCR text, with a warning |

Word files: Title/Heading styles, lists (with nesting), tables, links, bold/italic, pictures.
Not converted: text boxes, footnotes, comments, equations (a warning says so).
PDF layout is guessed from font sizes, so multi-column papers or forms may need a quick clean-up.
Results are saved in `documents/markdown/` and stay after a restart.

### 🩺 Health check (Phase 9)

```bash
cd <your-project-path>
bash check_setup.sh
```
Lists ✓ / ⚠ / ✕ for: the virtual environment, every Python package, Ollama running,
the `qwen2.5:3b` model, Tesseract (optional) and the project folders — each ✕ comes with the
command that fixes it. It only reads; it changes nothing.

**Accessibility:** colours were measured, not guessed. Body text is 15.9:1 on the page background,
muted text 6.6:1, status colours 6.3–11:1, white on the blue buttons 5.2:1 (WCAG AA needs 4.5:1).
Every status uses a symbol and a word, and keyboard focus shows a blue outline.

### 🎨 Design system (dark)

Defined once in `styles/theme.css` (CSS variables) and
`.streamlit/config.toml`. **Use these same tokens for every new page**
(Research Studio, Dataset Lab, converter) so they match.

| Token | Value | Used for |
|---|---|---|
| Page background | `#0B1220` | App background |
| Surface | `#111A2B` | Sidebar, cards, composer |
| Secondary surface | `#18233A` | Buttons, hover, avatars |
| Border | `#26344F` | 1 px borders everywhere |
| Text / secondary / muted | `#E8EDF7` / `#B4C0D6` / `#8B9BB5` | Body / labels / metadata |
| Primary / hover | `#2563EB` / `#1D4ED8` | Primary actions, active nav, focus ring |
| Success / Warning / Error | `#4ADE80` / `#FBBF24` / `#F87171` (on dark tints) | Status badges |

Rules: Inter if installed, else system sans-serif (no web-font download,
the app stays fully local) · 10 px corner radius · buttons 40 px tall
(44 px on phones) · every status has a **symbol and a word**, never
colour alone · visible keyboard focus ring.

Reusable pieces live in `app/ui/` (`theme.py` loads the CSS,
`components.py` has status badges, safe HTML escaping, "x min ago").

### Sources are private per chat (like NotebookLM notebooks)

**This is a deliberate architecture decision, not a limitation:** each
chat has its own independent set of uploaded PDFs. Uploading the same
book into two different chats stores and embeds it twice, once per
chat — there is currently no "shared library across all chats" mode.
This mirrors how NotebookLM notebooks work (each notebook = its own
sources), and it's what makes per-chat delete safe: deleting a chat
also cleanly deletes only *that chat's* sources, never affecting others.

Under the hood: every chunk in ChromaDB is tagged with a `chat_id`, and
every list/query filters by it (`app/rag/vector_store.py`). PDFs are
saved to `documents/books/<chat_id>/<filename>.pdf` — the chat_id
folder keeps the same filename in different chats from colliding.

**Stopping a response mid-generation:** use the **Stop generating** button under the answer (Streamlit's own *Stop* in the top-right also works).

## 📚 Module 1 — Study Library (detail)

Example interaction:

**Q:** Why does overfitting happen?

**A (Student mode):**
- Why overfitting happens: the model memorizes training data instead of
  learning general patterns.
- Main causes: model too complex, small training set, too many epochs,
  weak regularization.
- Sources: *Hands-On Machine Learning* (Ch. 4, p.143), *Understanding
  Deep Learning* (Sec. 3.2) — clicking a citation opens the PDF at that
  exact page.

## 🔬 Module 2 — Research Studio (detail)

Every paper is summarized using **one consistent template**, so results
are comparable and exportable:

```
# Paper Title
## 1. Summary
## 2. Research Gap
## 3. Contribution
## 4. Dataset
## 5. Methodology
   Step 1 / Step 2 / Step 3
## 6. Hyperparameters
## 7. Results
## 8. Limitations
## 9. Future Work
```

Supported questions across papers: broad summary of all papers, compare
paper A vs paper B, methodology step-by-step, contribution, limitations,
and one-click "generate literature review."

**Literature review Excel export** (via openpyxl — chosen over CSV
because formatting/column widths/headers are preserved):

| Paper | Method | Dataset | Accuracy | Limitation |
|---|---|---|---|---|
| Paper A | CNN | ChestX | 94.2 | Small dataset |

## 📊 Module 3 — Dataset Lab (detail)

Upload CSV / Excel / images / ZIP — type is auto-detected. For tabular
data the app reports: row count, missing values, class imbalance, target
column suggestion, classification vs. regression, recommended models,
evaluation metric, and a preprocessing pipeline.

Example diagnosis output:

> 12,540 samples · 18 features · binary classification · 6% missing
> values · moderate class imbalance
> **Recommended models:** Logistic Regression (baseline), Random Forest,
> XGBoost
> **Suggested metric:** F1-score instead of accuracy, because the
> classes are imbalanced.

## 📝 Bonus — PDF → Markdown Converter

User picks which sections to keep (Abstract, Introduction, Methodology,
Results, Limitation, References...) → **Convert** → clean Markdown like:

```
# Paper Title
## Abstract
...
## Methodology
1. Image preprocessing
2. CNN backbone
3. Attention module
4. Classification head
## Results
| Metric | Value |
|---|---|
| Accuracy | 95.4 |
```

Dropping references and boilerplate cuts token usage dramatically, and
this Markdown becomes the RAG source (see token-efficiency note above).

## 🎚️ Explain Mode (cross-cutting feature)

Rather than hand-tuning prompts per question, the same retrieved
evidence is rewritten at three levels — a deliberate prompt-engineering
/ controlled-generation feature worth calling out in interviews:

| Mode | Style |
|---|---|
| **Student** | Simple bullet points, intuition-first |
| **Professional** | Technical explanation, correct terminology |
| **Research** | Faithful to the paper, full methodology + citations |

## 🤖 Recommended local models (CPU-only laptop)

| Purpose | Model | Why |
|---|---|---|
| Chat | Qwen 2.5 3B Instruct | Fastest, default |
| Better reasoning (optional) | Gemma 3 4B | Higher quality, still CPU-feasible |
| Embeddings | BGE Small EN v1.5 | Very fast, small footprint |
| OCR (scanned PDFs) | Tesseract | Free, local |
| Vector DB | ChromaDB | Local, persistent |

7B+ models are intentionally avoided — they run noticeably slower on a
CPU-only Ryzen 5 / 16GB setup.

## 🧰 Full Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| UI | Streamlit |
| LLM runtime | Ollama |
| Model | Qwen 2.5 3B Instruct |
| Embeddings | Sentence Transformers (BGE Small) |
| Vector DB | ChromaDB |
| PDF parsing | PyMuPDF |
| DOCX parsing | python-docx |
| Excel export | openpyxl |
| Charts | Plotly |
| Tabular analysis | pandas |

Everything above is free, open-source, and runs 100% locally — no
internet required after the models are pulled once via Ollama.

## 🦙 Installing Ollama (one-time, needed from Phase 2 onward)

The app talks to a local Ollama server for the actual AI model — Ollama
itself is a separate program from your Python venv, so it's a one-time
install per machine:

```bash
# 1. Install Ollama (official install script)
curl -fsSL https://ollama.com/install.sh | sh

# 2. Start the Ollama server (leave this running in its own terminal,
#    or it may already run automatically as a background service)
ollama serve

# 3. In a NEW terminal, pull the default model (~2 GB download, one-time)
ollama pull qwen2.5:3b
```

Verify it worked:

```bash
ollama list
```

You should see `qwen2.5:3b` in the list. Once it's pulled, you're
offline-capable — no internet needed to chat after this point.

---

## 🔎 Installing OCR (optional but needed for scanned PDFs)

Scanned/photographed PDFs have no text, so they need OCR. This uses the
free **Tesseract** program — one apt package, **no new pip packages**:

```bash
sudo apt update
sudo apt install tesseract-ocr          # English is included
tesseract --version                      # should print 5.x
```

Other languages (example: Bangla): `sudo apt install tesseract-ocr-ben`,
then in `app/config.py` set `OCR_LANGUAGE = "eng+ben"`.

How it behaves: pages that already contain text are **never** OCR'd (normal
PDFs are as fast as before). Scanned pages are read at 200 dpi, about 1–3
seconds each. Files uploaded before you installed Tesseract show
**⚠ OCR required** with a **Run OCR** button. Settings (DPI, language,
page cap) are in `app/config.py`.

---

## ⚙️ Installation (Ubuntu)

Unzip the delivered folder, then from inside it, run the setup script
**once**:

```bash
cd personal-study-room
chmod +x setup.sh run.sh   # only needed if the execute bit was lost during unzip
./setup.sh
```

`setup.sh` creates `.venv`, upgrades pip, and installs everything in
`requirements.txt`. You'll see `✅ Setup complete.` when it's done.

<details>
<summary>What setup.sh does, in plain commands (for reference)</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```
</details>

---

## ▶️ Usage

Every time you want to open the app, from the project folder run:

```bash
./run.sh
```

This activates `.venv` and starts Streamlit for you. It will print a
local URL, usually:

```
Local URL: http://localhost:8501
```

Open that in your browser. Press `Ctrl+C` in the terminal to stop the
app.

> From here on, every phase I hand you will include an updated
> `run.sh` (and `setup.sh` if new dependencies were added), so you
> never have to remember the raw commands yourself.

---

## 📦 Delivery & Version Tracking

Each phase is delivered as a numbered zip so you always know which
snapshot you're running and can diff/roll back if needed:

| Version | Phase | Contents |
|---|---|---|
| `personal-study-room-v1-phase1.zip` | Phase 1 | Project skeleton, Streamlit chat UI, sidebar, local chat history |
| `personal-study-room-v2-phase2.zip` | Phase 2 | Real local LLM chat via Ollama (`app/llm/`), streaming responses, connection status banner, Explain Mode now actually changes answer style |
| `personal-study-room-v3-phase3-full.zip` | Phase 3 | Full project snapshot: PDF upload, chunking, embeddings, ChromaDB, RAG retrieval with sources |
| `psr-update-v4` (delta) | Phase 3.5 | 3-panel UI, deletable chat history, chat export to md/docx/pdf/xlsx, scanned-PDF bug fix + clear warning |
| `psr-update-v5` (delta) | Phase 3.6 | Sources moved into sidebar (stacked with nav), per-chat source isolation (NotebookLM-style notebooks), Studio panel restyled as a 2×2 card grid |
| `psr-update-v6` (delta) | Phase 3.7 | Answer-quality + speed fixes: RAG context moved next to the question, explicit context window, 3 chunks instead of 5, trimmed history, answer cap, model kept warm, overview-question handling, telemetry/torch warnings silenced. **Cumulative: includes everything from v4 and v5**, so it's safe on top of v3, v4 or v5 |
| `psr-update-v7` (delta) | Phase 3.8 | Dark professional theme + UI/UX redesign (see *UI Layout*), source status badges incl. **OCR required**, per-source remove, chat ⋯ menu with delete confirmation, welcome screen + suggested prompts, Stop button, export panel fixes (no stale downloads), responsive layout. **Cumulative: includes v4, v5 and v6**, safe on top of v3–v6. No new Python packages |
| `psr-update-v8` (delta) | Phase 3.9 | **OCR** for scanned PDFs (`app/parser/ocr.py`, needs `sudo apt install tesseract-ocr`), Run OCR button, version label, `RUN_LOG.md`. **Cumulative: includes v4–v7**, so v8 is the only update you need to apply |
| **full project zip** `personal-study-room-v14-full.zip` | Phase 9 | Final build: everything + `check_setup.sh` |
| full project zip `personal-study-room-v13-full.zip` | Phase 8 | Whole project A to Z (v13), includes Dataset Lab and Converter |
| v12 (files only) | Phase 7 | **Dataset Lab**: 8 new files + 8 changed files; copied in with one `cp` script (see `RUN_LOG.md`) |
| **full project zip** `personal-study-room-v11-full.zip` | Phase 6 | The whole project A to Z (v11). After this, updates are delivered as a list of changed file paths + one `cp` command |
| `psr-update-v10` (delta) | Phase 5 | **Research Studio**: multi-paper questions, per-paper citations, "Ask about" paper filter, research prompts, each section has its own chat. **Cumulative: includes v4–v9**, so v10 is the only update you need |
| `psr-update-v9` (delta) | Phase 4 | **Clickable citations + source viewer** (`app/ui/source_viewer.py`), tablet layout fixes, `TESTING_STATUS.md`. **Cumulative: includes v4–v8**, so v9 is the only update you need to apply |

New deliveries will continue as `v2`, `v3`, ... each one a full,
runnable copy of the project (not a diff) — so `./setup.sh` then
`./run.sh` always works straight out of the new zip.

---

## ✅ Expected Output (Phase 3 + 3.5 + 3.6)

Everything from Phases 1–2 still applies (sidebar, new chat, connection
banner, streaming answers, Explain Mode), plus:

- **3-panel layout**: nav + Sources + history (left) / chat (center) / Studio card grid (right)
- In the sidebar's **Sources** section (Study Library only), upload a PDF
  — watch it get indexed (pages/chunks shown), listed right there
- **Sources are private per chat** — switch to a different chat (or hit
  New Chat) and the Sources list is empty until you upload into *that*
  chat specifically. Uploading the same PDF into two chats indexes it
  twice, independently.
- Asking a question retrieves relevant excerpts from **this chat's own
  sources only**; the answer is followed by a 📎 Sources expander
- Each entry in **Recent Chats** has its own 🗑️ delete button — deleting
  removes that chat's `.json` file *and* purges its sources from ChromaDB
- The **right panel** is a 2×2 card grid: Markdown downloads instantly;
  Word/PDF/Excel each need one click to "Prepare" then a second to download
- Uploading a **scanned/image-only PDF** shows a clear ⚠️ warning
  explaining why it can't be searched yet (no OCR), instead of silently
  failing

> **Testing note:** in my sandboxed build environment I verified: PDF
> parsing/chunking/chunk-boundary logic against a real generated PDF,
> the full ChromaDB round-trip **with per-chat isolation** (same
> filename in two different chats confirmed to stay separate — queries
> in chat A never returned chat B's content, and deleting chat A left
> chat B untouched) using synthetic embeddings, the full ingest_pdf()
> pipeline end-to-end (real PDF → parse → chunk → chat-scoped storage →
> per-chat file path), all four export formats (docx/pdf/xlsx validated
> by reading them back with the same libraries), the app booting cleanly
> with the new layout, and every file compiling.
> I could **not** verify the real BGE embedding model downloading (no
> access to huggingface.co from this sandbox) or the visual appearance
> of the 3-panel layout / hover behavior in a real browser — please
> confirm those look right on your end, especially where `st.chat_input`
> docks relative to the new columns.

---

## 🐞 Debugging

| Problem | Likely Cause | Fix |
|---|---|---|
| `streamlit: command not found` | Virtual env not activated, or Streamlit not installed | Run `source .venv/bin/activate` then `pip install -r requirements.txt` |
| Blank page / connection refused in browser | App still starting, or wrong port | Wait a few seconds; check the terminal for the correct `Local URL` |
| `ModuleNotFoundError: No module named 'app'` | Running from the wrong folder | Make sure you `cd` into `personal-study-room/` before running `streamlit run app.py` |
| Sidebar buttons don't seem to do anything visible yet | Expected — Phase 1 only changes internal state; content per module arrives in later phases | No action needed |
| Chat history not saving | `chat_history/` folder missing or no write permission | Run `mkdir -p chat_history` and check folder permissions with `ls -ld chat_history` |
| 🔴 red banner: "Can't reach Ollama" | Ollama isn't installed, or `ollama serve` isn't running | Install via the command above, then run `ollama serve` in a terminal and keep it open |
| 🟡 yellow banner: model not pulled | `qwen2.5:3b` hasn't been downloaded yet | Run `ollama pull qwen2.5:3b` (needs internet + ~2GB, one-time) |
| Reply is slow / laptop fans spike | On a CPU the wait is mostly the model *reading* the prompt (retrieved excerpts + history), then ~a few tokens/second to write the answer. A long prompt or long answer multiplies it | Phase 3.7 already trims this (3 excerpts, 4 history messages, 600-token answer cap, model kept loaded). Tune the knobs in **`app/config.py`** — see "Tuning speed vs quality" below. Also close other heavy apps, and don't leave a 7B model (e.g. `qwen2.5-coder:7b`) loaded in Ollama alongside it: run `ollama ps` to check, `ollama stop <name>` to unload |
| First question after a while is slower than the next ones | The model was unloaded from RAM (Ollama's default is after 5 min) | Phase 3.7 sets `KEEP_ALIVE = "30m"` so it stays loaded; the very first question after starting the app still pays a one-time load |
| Assistant says "you haven't provided any text/file" even though a source is listed | Most likely the prompt was longer than the model's context window, and Ollama silently cut off the **oldest** text — which used to be the retrieved excerpts. (Found in Phase 3.7.) | Fixed by putting excerpts next to the question and setting `NUM_CTX` explicitly. If it still happens, lower `TOP_K_CHUNKS` in `app/config.py` or start a **New Chat** (earlier bad answers in the history can mislead a small model) |
| Terminal shows `Failed to send telemetry event ... capture() takes 1 positional argument` | ChromaDB 0.5.23 vs a too-new `posthog` package. Harmless but noisy | Fixed in Phase 3.7 by pinning `posthog==5.4.0` in `requirements.txt` (the update script installs it) |
| Terminal shows `Examining the path of torch.classes raised` | Streamlit's file watcher poking at PyTorch. Harmless | Fixed in Phase 3.7 via `.streamlit/config.toml`. Side effect: after editing code, refresh the browser tab to see the change |
| `Connection refused` even after `ollama serve` | Ollama may be bound to a different port/host | Confirm with `curl http://localhost:11434/api/tags` — it should return JSON, not an error |
| Uploaded a PDF, but it shows ⚠️ "unreadable (scanned)" and can't be asked about | The PDF is **scanned/photographed with no text layer** — PyMuPDF can only extract text that's actually embedded in the file, not pixels | OCR isn't built yet (no phase covers it currently; Tesseract is the planned tool). Use a PDF exported from a digital source instead |
| Export panel's docx/pdf/xlsx buttons don't do anything on first click | This is expected — the first click **prepares** the file and reveals a second "Download .xxx" button below it (keeps the app from generating all 3 formats on every rerun) | Click again to actually download, once the prepare button's download button appears |
| "No sources yet in this chat" even though I uploaded a PDF earlier | Sources are **private per chat** by design (Phase 3.6) — a different chat, or a fresh "New Chat", never sees another chat's uploads | Upload the PDF again in the chat where you want to ask about it, or reopen the original chat from Recent Chats |
| The page looks light / unstyled after updating | The browser cached the old page, or `.streamlit/config.toml` / `styles/theme.css` weren't copied | Re-run the update script, restart the app, hard-refresh the tab (**Ctrl+Shift+R**) |
| Icons show as words (e.g. "description Word") | Very old Streamlit (< 1.37) doesn't support `:material/...:` icons | `pip install -r requirements.txt` (pins `streamlit==1.38.0`) |
| A new chat doesn't appear under Recent chats until I click something | Fixed in 3.8 — the app now refreshes itself after each answer | Apply v7 |
| Source shows **⚠ OCR required** | The PDF is scanned/photographed (no text layer). OCR isn't built yet | Use a text-based PDF for now, or OCR it first (e.g. `ocrmypdf in.pdf out.pdf`) — OCR support is on the roadmap |
| Source shows **✕ Failed** | Reading/embedding raised an error; the reason is shown under the file name | Remove it via *Manage*, check the PDF opens normally, upload again |
| Source stays **⚠ OCR required** and there's no Run OCR button | Tesseract isn't installed (or isn't on PATH) | `sudo apt install tesseract-ocr`, then restart the app |
| "Language 'xxx' isn't installed" | `OCR_LANGUAGE` in `app/config.py` names a language pack you don't have | `sudo apt install tesseract-ocr-<code>` or set `OCR_LANGUAGE = "eng"` |
| OCR ran but "found no readable text" | Handwriting, very blurry photo, or an empty page | Rescan at higher quality; Tesseract reads printed text only |
| OCR is slow | ~1–3 s per page on a CPU is normal | Lower `OCR_DPI` to 150 in `app/config.py` (faster, a little less accurate) |
| Clicking a citation shows "no longer saved for this chat" | The source was removed via Manage, or the chat's PDF folder was deleted | Upload the PDF again in that chat |
| Converter: headings missing | The PDF uses one font size everywhere | Add `#` by hand; the card shows a warning |
| Converter: pages say "scanned" | No text layer and OCR off / Tesseract missing | `sudo apt install tesseract-ocr`, tick OCR, convert again |
| Dataset Lab says plotly / scikit-learn missing | New packages not installed | `pip install -r requirements.txt` inside the venv |
| A CSV shows ✕ Failed | Broken or empty file (the reason is shown under the name) | Re-export the file as UTF-8 CSV |
| Baseline says too few rows in a class | A target class has fewer than 3 rows | Pick another target or merge rare classes |
| Literature review cell is wrong or empty | The 3B model only saw a few excerpts | Edit the cell; use **Pages used** to check the paper; use a larger model in `config.py` if your RAM allows |
| Literature review stops half way | You clicked elsewhere or closed the window | Open it again and press Build — finished papers are kept |
| Research answer ignores one paper | Many papers selected; only ~4 excerpts fit | Use **Ask about** to pick 2–4 papers, or ask for them by name |
| Papers I added are missing after clicking another section | Each section has its own chat and papers | Click the chat in **Recent chats** (it is labelled with its section) |
| Viewer says "No highlight on this page" | Scanned/OCR page, or the cited text spans a page break | Expected — read the excerpt drop-down under the page |

---

## ⚙️ Tuning speed vs quality (`app/config.py`)

All the CPU-speed knobs live in one file so you never have to hunt through code:

| Setting | Default | What it does | Turn it… |
|---|---|---|---|
| `TOP_K_CHUNKS` | 3 | Excerpts (~450 words each) sent with every question. The single biggest speed lever | **down to 2** for faster; **up to 4** for better recall (needs a larger `NUM_CTX`) |
| `NUM_CTX` | 4096 | Context window given to the model. Too small ⇒ Ollama silently drops the start of the prompt | up (e.g. 6144) only if you raise `TOP_K_CHUNKS`; costs RAM + speed |
| `MAX_ANSWER_TOKENS` | 600 | Hard cap on one answer (~400 words) | down for snappier, shorter answers |
| `MAX_HISTORY_MESSAGES` | 4 | Previous messages re-sent each turn | down to 2 for speed; up for longer follow-up memory |
| `KEEP_ALIVE` | `"30m"` | How long Ollama keeps the model in RAM after the last question | up if you take long breaks between questions |

How a question is handled now (Phase 3.7):

1. Find the relevant excerpts **in this chat's sources only**. For "overview" questions
   ("what is this PDF about?", "summarize this") there are no keywords to match, so the
   app starts from each source's **first pages** (title / abstract / contents) instead.
2. Send: a short system prompt (Explain Mode tone) + the last few messages + **one final
   message containing the excerpts followed by your question**. The excerpts are last on
   purpose — if a prompt ever overflows the window, the *oldest* text is what gets cut.
3. Your chat history and exports keep the plain question, not the bulky excerpt-wrapped version.

---

## 🔭 Future Improvements (tracked, not yet built)

- Real local LLM answers via Ollama (Qwen2.5 3B Instruct) — Phase 2
- PDF upload + RAG with ChromaDB + BGE Small embeddings — Phase 3
- Clickable citations that open the PDF at the exact page — Phase 4
- Literature review Excel/Markdown export — Phase 6
- Dataset Lab with ML model recommendations and Plotly charts — Phase 7
- PDF/DOCX → Markdown section-selective converter — Phase 8
- Polished UI, loading states, robust error handling — Phase 9

---

## 📸 Screenshots

_(placeholder — add screenshots here once the UI is running on your machine)_

---

## 🧪 Tech Stack (planned, introduced incrementally)

Python · Streamlit · Ollama · Qwen2.5 3B Instruct · ChromaDB ·
Sentence Transformers (BGE Small) · PyMuPDF · python-docx · openpyxl ·
pandas · Plotly — all free and running 100% locally, CPU-only.
