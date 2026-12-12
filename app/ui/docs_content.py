"""
docs_content.py
---------------
The text of the Documentation pages, written from this project's source code,
config files and test results. Nothing here is a benchmark or a claim that was
not measured. Where something does not exist (no dataset, no training), the
page says so instead of inventing it.

Each section:  {"id", "num", "group", "title", "blocks"}
Each block:    ("md", markdown) | ("code", language, text) | ("diagram", "architecture" | "dataflow")
                | ("action", label, page_key)
Keeping content as data (not code) lets the page search it and lets a test check it.
"""

TESTS = [
    ("test_activity.py", 6, "activity log, time estimate, streaks"),
    ("test_app_smoke.py", 15, "every screen opens without an error; password flow; Home navigation; every documentation section; documentation search"),
    ("test_cards.py", 10, "flashcard boxes, grading, parsing, Anki export"),
    ("test_converter.py", 8, "Markdown tables, merged cells, PDF and Word conversion"),
    ("test_hybrid.py", 5, "keyword terms and rank fusion"),
    ("test_hero3d.py", 2, "the three.js files are present and the 3D page is built correctly"),
    ("test_misc.py", 4, "backup contents, password comparison, every activity kind has a label"),
    ("test_vector_hybrid.py", 2, "exact-word search with a real ChromaDB; no leaking between chats"),
]

SECTIONS = [
    # ------------------------------------------------------------------ 01
    {"id": "overview", "num": "01", "group": "Background", "title": "Project overview", "blocks": [
        ("md", """
**Summary.** Personal Study Room is a local web app for studying from your own files. You add PDFs, ask questions in plain
words, and a small AI model running on your own computer answers using only the passages it found, with the page numbers.
It also compares several papers, profiles datasets, converts PDF and Word files to Markdown, makes flashcards and keeps a private study log.

**Motivation.** Many AI study tools need your private books uploaded to a website, read again in full for every question,
and paid for monthly. A student on a laptop without a GPU, or without a budget, is left out.

**Problem statement.** How can someone get cited answers from their own documents without uploading them anywhere,
without paying for an API, and on an ordinary CPU?

**Proposed solution.** Read each file once, cut it into passages, store them in a local search index, and for every question
pass only the few best passages to a small local model (`qwen2.5:3b` through Ollama). Show the pages used so the answer can be checked.

**Objectives**
- Run completely offline after the one-time setup, with no paid service.
- Keep answers checkable: every answer lists its pages, and a click opens the original page.
- Stay usable on a CPU-only laptop: three excerpts per question, a capped answer length, a model kept in memory.
- Be understandable to a beginner: commented code, a user guide, a setup check script.

**Scope**

| In scope | Out of scope |
|---|---|
| One person on one computer | Several users, accounts, sharing |
| English text (more OCR languages are configurable) | Handwriting, audio, video |
| PDF, Word, CSV, TSV, xlsx, images | Training or fine-tuning models |
| Cited answers, tables, flashcards, study log | Any claim of benchmark accuracy (none was measured) |
"""),
    ]},
    # ------------------------------------------------------------------ 02
    {"id": "features", "num": "02", "group": "Background", "title": "Features and functionality", "blocks": [
        ("md", """
**Interface.** One browser-based interface (Streamlit). There is no command-line interface and no public REST API.
The app talks to Ollama over HTTP on your own computer.

| Tool | What it does | Status |
|---|---|---|
| Study Library | Questions about PDFs with page citations; three explanation modes; click a page to see it with the words marked | Implemented |
| Research Studio | Several papers in one chat, an "Ask about" filter, comparison answers that name each paper, an editable literature-review table | Implemented |
| Dataset Lab | Loads CSV, TSV, xlsx, images and ZIPs of images; overview, quality checks, charts, rule-based ML advice, a quick baseline, a report | Implemented |
| Converter | PDF and Word to Markdown with headings, lists, links, pictures and tables; OCR for scanned pages; side-by-side check with the original | Implemented |
| Practice | Flashcards written by the model from your sources; spaced review; edit, delete, Anki export | Implemented |
| Activity | Study log, time estimate, daily goal, streak, focus timer, model picker, speed test, backup | Implemented |
| Optional password | One shared password for the whole app | Implemented (basic) |

**Supported inputs**

| Where | Accepted |
|---|---|
| Sources, Papers, Practice | PDF (text or scanned), up to 200 MB each |
| Converter | PDF, Word (.docx) |
| Dataset Lab | CSV, TSV, .xlsx, PNG/JPG/BMP/GIF/WebP images, ZIP of images |

**Outputs**

| From | Formats |
|---|---|
| A conversation | Markdown, Word, PDF, Excel |
| Literature review | Excel, Markdown |
| Dataset Lab | Markdown report |
| Converter | `.md`, or `.zip` with pictures |
| Practice | Anki `.tsv` |
| Activity | CSV log, backup `.zip` |

**Functional requirements (all implemented and covered by checks)**
1. The system shall index an uploaded PDF and keep it private to the chat it was added to.
2. The system shall answer from retrieved passages and list the pages used.
3. The system shall read pages that have no text layer with OCR when Tesseract is installed, and say so when it is not.
4. The system shall find passages by meaning and by exact words, and merge both.
5. The system shall let the user stop an answer while it is being written.
6. The system shall keep results across restarts (chats, sources, conversions, cards, log).
7. The system shall let the user switch off activity recording, hide question text and clear the log.
"""),
    ]},
    # ------------------------------------------------------------------ 03
    {"id": "stack", "num": "03", "group": "Background", "title": "Technology stack", "blocks": [
        ("md", """
**Language.** Python 3. The interface and logic are all Python; the look is set with one CSS file (`styles/theme.css`).

| Area | Tool (pinned version) | Why it was chosen |
|---|---|---|
| Interface | Streamlit 1.38.0 | Browser UI from plain Python; pinned because layout and testing behaviour differ between versions |
| Local model | Ollama + `qwen2.5:3b` | Free, runs on a CPU, simple local HTTP API |
| HTTP | requests 2.32.3 | Talks to Ollama directly, so no extra Ollama package is needed |
| Embeddings | sentence-transformers 3.0.1, `BAAI/bge-small-en-v1.5` | A small embedding model that runs on a CPU |
| Model support | transformers 4.44.2, tokenizers 0.19.1, huggingface-hub 0.24.6 | Pinned as a set: unpinned versions conflict with each other |
| Vector database | ChromaDB 0.5.23 (with posthog 5.4.0) | Embedded, stores to a local folder, no server to run |
| PDF reading | PyMuPDF 1.28.2 | Text with positions, page images for OCR and for the viewer; also writes the PDF export |
| OCR | Tesseract (system program, optional) | Free; reads printed text |
| Word | python-docx 1.1.2 | Reads and writes .docx |
| Excel | openpyxl 3.1.5 | Reads .xlsx; writes the Excel exports |
| Charts | Plotly 5.24.1 | Interactive charts inside Streamlit |
| 3D Home picture | three.js r149 (MIT), kept in `app/static/` | The floating-pages picture on Home; works offline, decoration only |
| Machine learning | scikit-learn 1.5.2 | Quick baseline models and cross-validation |
| Tests | pytest, reportlab | `requirements-dev.txt`; reportlab makes test PDFs |

pandas and numpy are installed as dependencies of the packages above and are not pinned separately.

**Storage.** No SQL database. Chats, flashcards and the activity log are JSON files; the search index is ChromaDB on disk.
**APIs.** Only the local Ollama API (`http://localhost:11434`). No external API is called while the app runs;
the embedding model is downloaded from Hugging Face once, on first use.
"""),
    ]},
    # ------------------------------------------------------------------ 04
    {"id": "architecture", "num": "04", "group": "Design", "title": "System architecture", "blocks": [
        ("md", "One Python process runs the whole app. It reads and writes local folders and calls Ollama over HTTP."),
        ("diagram", "architecture"),
        ("md", """
**Modules**

| Package or file | Responsibility |
|---|---|
| `app.py` | Entry point: page setup, password gate, chooses which page to draw |
| `app/ui/` | Pages and theme: Home, guide, about, documentation, top bar, converter, datasets, practice, activity, page viewer |
| `app/chat_ui.py`, `sidebar.py`, `export_panel.py` | Conversation, Library panel, export panel |
| `app/parser/` | PDF text per page and OCR |
| `app/rag/` | Chunking, embeddings, ChromaDB access, keyword search and rank fusion, ingest |
| `app/llm/` | Prompts, the Ollama client (streaming), model choice, speed test |
| `app/datasets/` | Loading, profiling, advice rules, baseline model, report |
| `app/converter/` | PDF and Word to Markdown, tables, stored results |
| `app/research/`, `app/practice/` | Literature-review table; flashcards and review boxes |
| `app/activity.py`, `backup.py`, `auth.py`, `chat_history.py`, `cleanup.py` | Log, backup zip, password, saved chats, deleting a chat's files |

**How the parts communicate**
- Inside the app: ordinary Python function calls. Screen state is kept in Streamlit's `session_state`.
- To the model: HTTP requests to Ollama, streamed word by word.
- To storage: files in the project folder; ChromaDB writes its own files in `database/`.
- Between runs: only files, so everything survives a restart.
"""),
    ]},
    # ------------------------------------------------------------------ 05
    {"id": "workflow", "num": "05", "group": "Design", "title": "Internal workflow", "blocks": [
        ("diagram", "dataflow"),
        ("md", """
**A. Adding a PDF**
1. *Input processing.* The file is saved under `documents/` for this chat.
2. *Preprocessing.* PyMuPDF reads the text of each page. A page with fewer than 20 characters is treated as scanned and sent to OCR (if Tesseract is installed).
3. The text is cut into chunks of about 450 words with 60 words of overlap; each chunk remembers its first and last page.
4. Each chunk becomes an embedding with `BAAI/bge-small-en-v1.5` and is stored in ChromaDB with the chat it belongs to.

**B. Asking a question**
1. *Retrieval.* The question is embedded. ChromaDB returns the closest chunks (three times the number needed). A second search finds chunks containing the question's own words. The two lists are merged by reciprocal rank fusion.
2. *Core processing.* The top 3 chunks (4 in Research Studio) go into the prompt with the explanation-mode instructions and the last 4 chat messages. Ollama runs `qwen2.5:3b` and streams the answer.
3. *Postprocessing.* The pages used are attached to the answer as clickable citations.
4. *Output.* The answer is shown and saved with the chat; it can be exported.

**C. Other workflows (short)**
- *Converter:* read the file, rebuild a grid for each table, write Markdown, store the result and the original PDF for the Compare tab.
- *Dataset Lab:* load the table (cut at 200,000 rows), profile it, apply advice rules, optionally cross-validate three simple models.
- *Practice:* pick passages, ask the model for one Q and A per passage, parse them, save the cards.
"""),
    ]},
    # ------------------------------------------------------------------ 06
    {"id": "implementation", "num": "06", "group": "Design", "title": "Implementation details", "blocks": [
        ("md", """
**Retrieval**
- Chunk size 450 words, overlap 60 (`app/rag/chunker.py`). Each chunk keeps its page range so citations are exact.
- Hybrid search (`app/rag/hybrid.py`, `vector_store.py`): up to six meaningful words are taken from the question (stop words removed, numbers and long words first). ChromaDB's text filter is case-sensitive, so each word is tried as written, Capitalized and UPPER.
- Reciprocal rank fusion with k = 60: a passage's score is `1/(60 + vector rank) + 1/(60 + keyword rank)`; passages good in both lists rise to the top. Switch off with `HYBRID_RETRIEVAL = False`.
- Every query filters on the chat's id, so one chat never sees another chat's files.

**Generation** (`app/config.py`, `app/llm/ollama_client.py`)

| Setting | Value | Reason |
|---|---|---|
| Context window | 4096 tokens | Ollama's small default silently dropped the document |
| Answer cap | 600 tokens | Every token costs time on a CPU |
| Temperature | 0.3 | Stay close to the excerpts |
| Excerpts | 3 (Research Studio: 4) | Fewer excerpts, faster answers |
| History | last 4 messages | Old turns slow a small model |
| Keep alive | 30 minutes | Avoids a cold start between questions |

**Prompts** (`app/llm/prompts.py`). Three explanation modes (Student, Professional, Research). Research Studio adds rules: name the paper for each claim and write "not stated" instead of guessing.

**Converter**
- Tables are stored as a grid of cells with column and row spans, then written as Markdown, or as HTML when cells are merged, so values keep their columns.
- PDF headings are guessed from font sizes; repeated headers, footers and page numbers are removed.
- Tables with no lines are found by column alignment and accepted only if they pass strict checks (at least 3 rows, aligned columns, short cells).
- Tables that continue over a page break are joined.

**Dataset Lab.** Rule-based advice (task type, leakage, imbalance). The baseline uses 3-fold cross-validation with `random_state=0` on at most 20,000 rows: Dummy, Logistic Regression and Random Forest for classification (F1 macro), or Dummy, Ridge and Random Forest for regression (R²).

**Flashcards.** Leitner boxes with waits of 0, 1, 3, 7, 14 and 30 days. Again goes back to box 0, Good moves up one box, Easy moves up two. The deck is stored globally, not per chat.

**Activity.** Time is estimated from gaps between events: up to 5 minutes counts as study time, a longer gap is a break with a 60-second credit. A day counts for the streak at 5 active minutes. The focus timer logs exact seconds.

**Password.** `PSR_PASSWORD` environment variable; compared with `hmac.compare_digest`; five wrong tries lock the screen for 60 seconds.

**Design decisions**
- *Local first:* privacy and cost mattered more than answer quality.
- *Per-chat sources:* simple privacy and cleanup (deleting a chat deletes its files and index entries).
- *Pinned dependencies:* the machine-learning packages conflict when unpinned.
- *No accuracy claims:* none were measured, so none are made.
"""),
    ]},
    # ------------------------------------------------------------------ 07
    {"id": "install", "num": "07", "group": "Use", "title": "Installation and setup", "blocks": [
        ("md", """
**Prerequisites**
- Ubuntu (commands below are for Ubuntu; other systems are untested)
- Python 3 with `venv` (`sudo apt install python3 python3-venv`)
- [Ollama](https://ollama.com) installed and running
- Internet for the one-time downloads: Python packages, the `qwen2.5:3b` model and the BGE embedding model
- Optional: Tesseract for scanned PDFs (`sudo apt install tesseract-ocr`)
"""),
        ("code", "bash", """cd <your-project-path>
./setup.sh                  # creates .venv and installs requirements.txt (once)
ollama pull qwen2.5:3b      # downloads the model (once)
bash check_setup.sh         # lists what is installed or missing
./run.sh                    # starts the app, then open the address it prints"""),
        ("md", """
**Configuration** (`app/config.py`; restart the app after a change)

| Setting | Default | Meaning |
|---|---|---|
| `DEFAULT_MODEL` | `qwen2.5:3b` | Model used for answers |
| `OLLAMA_HOST` | `http://localhost:11434` | Where Ollama listens |
| `NUM_CTX`, `MAX_ANSWER_TOKENS` | 4096, 600 | Context and answer length |
| `TOP_K_CHUNKS`, `RESEARCH_TOP_K` | 3, 4 | Excerpts per question |
| `HYBRID_RETRIEVAL` | `True` | Exact-word search on or off |
| `OCR_LANGUAGE`, `OCR_DPI` | `eng`, 200 | OCR language and resolution |
| `GITHUB_URL`, `AUTHOR_NAME` | empty | Shown in the footer and on the About page |

**Environment variable**
"""),
        ("code", "bash", 'export PSR_PASSWORD="a-long-password"   # optional login screen\n./run.sh'),
        ("md", """
**Run on another port:** `streamlit run app.py --server.port 8502` (after `source .venv/bin/activate`).
File watching is switched off, so restart the app after changing code or settings.
"""),
    ]},
    # ------------------------------------------------------------------ 08
    {"id": "userguide", "num": "08", "group": "Use", "title": "User guide", "blocks": [
        ("md", """
The full step-by-step guide has its own page, with one tab per tool: first five minutes, Study and Research,
Datasets, Converter, Practice, Activity and backup, files and limits, reading results, settings and troubleshooting.

**The short version**
1. Open the app, then press **Library** (top right) and add a PDF. Wait for **✓ Ready**.
2. Ask a question in the box at the bottom.
3. Click a page number under the answer and check it against the original page.
4. Export the conversation from the panel on the right if you want to keep it.

**What a good result looks like.** The answer is specific, lists pages, and those pages really contain the claim.
If the answer says it is not sure, or the pages do not support it, trust the pages and not the answer.
"""),
        ("action", "Open the full user guide", "guide"),
    ]},
    # ------------------------------------------------------------------ 09
    {"id": "reproducibility", "num": "09", "group": "Quality", "title": "Reproducibility guide", "blocks": [
        ("md", """
**Clean environment.** The project is reproduced by installing the pinned packages in a fresh virtual environment.
"""),
        ("code", "bash", """cd <your-project-path>
rm -rf .venv                          # only if you want a truly clean start
./setup.sh                            # python3 -m venv .venv  +  pip install -r requirements.txt
ollama pull qwen2.5:3b
pip install -r requirements-dev.txt   # inside .venv, for the tests
./run_tests.sh                        # expected: 52 passed"""),
        ("md", """
**Versions.** Exact versions are in `requirements.txt` (see the technology stack). pandas and numpy are not pinned.
The automatic tests ran on Python 3.13 in the development sandbox. The README lists Python 3.12 for the Ubuntu setup; other versions are untested.
The Ollama version and the exact `qwen2.5:3b` build you download may differ from the one used in development.

**Dataset.** None. The app ships with no data and trains nothing, so there is nothing to acquire.

**Configuration.** `app/config.py` and, optionally, `PSR_PASSWORD`. Settings you change in the app are saved in `settings.json` (model) and `activity/settings.json`.

**Random seeds.** The Dataset Lab baseline and its sampling use `random_state=0`, so the same table gives the same scores.
Model answers use temperature 0.3 with no fixed seed, so the wording of an answer can differ between runs.

**Training and evaluation commands.** Not applicable: no model is trained.

**What to expect.** The 52 tests pass. Retrieval and ranking are deterministic for the same files and question.
Answer text, flashcard text and speed will differ from run to run and from machine to machine.
"""),
    ]},
    # ------------------------------------------------------------------ 10
    {"id": "testing", "num": "10", "group": "Quality", "title": "Testing and evaluation", "blocks": [
        ("md", """
**Method.** Three layers, each limited in what it proves.
1. **Automatic tests** (`./run_tests.sh`, 52 tests). They check logic and that every screen opens.
2. **Browser checks** in a development sandbox: headless Chromium driving the real app, with a fake Ollama server and stand-in embeddings. 85 checks passed before the Activity and later releases; later releases were checked screen by screen with screenshots at 1440 and 390 px widths.
3. **Your own testing.** A numbered checklist in `docs/TESTING_STATUS.md`. Most items are still waiting for results from a real machine.

**Automatic tests**

| File | Tests | Covers |
|---|---|---|
"""
         + "\n".join(f"| `{f}` | {n} | {c} |" for f, n, c in TESTS) + """

**What is measured**

| Item | Result |
|---|---|
| Automatic tests | 52 passed |
| Horizontal overflow at 1440, 900 and 390 px | none found |
| Text contrast (v14 check) | at least 4.5:1 |
| Body text size | 17 px; section headings about 30 px; main heading 48 px |

**What is not measured**
- Answer accuracy and faithfulness with the real model. No question set was built.
- Real speed. The sandbox used a fake model. The **Run speed test** button on the Activity page measures seconds to the first word and words per second on your computer.
- Retrieval quality with the real embedding model (only a stand-in was tested end to end).
- Behaviour on large PDFs, non-English OCR, Firefox, Safari and phones.

No model comparison was done: the app uses one model by default and lets you pick another installed one.
"""),
    ]},
    # ------------------------------------------------------------------ 11
    {"id": "limits", "num": "11", "group": "Quality", "title": "Limitations and known issues", "blocks": [
        ("md", """
**Technical limitations**
- A 3B model on a CPU can misread, miss details or write weak flashcards. Check the cited page.
- OCR reads printed text only. Handwriting and very blurry scans fail.
- PDF layout is guessed from font sizes. Two-column papers, formulas and complicated tables may need cleaning.
- Time on the Activity page is an estimate from clicks.
- One shared password, no accounts, no HTTPS. Do not put the app on the internet as it is.

**Known failure cases**
- A scanned PDF without Tesseract installed is marked "OCR required" and cannot be searched.
- A password-protected or damaged PDF shows "Failed" with the reason.
- Word text boxes, footnotes and equations are skipped by the Converter.
- Literature-review cells are AI drafts and can be wrong.
- Tables are cut at 200,000 rows in Dataset Lab; the baseline uses at most 20,000.

**Not yet verified on a real machine** (see Testing): answer quality, speed, real-embedding retrieval, large files.

**Unresolved bugs.** None are known to me. This does not mean there are none: most of the app has not yet been run by anyone other than its developer.

| Supported | Not supported |
|---|---|
| Studying your own PDFs | Sharing a library between people |
| Comparing papers, drafting a review table | Citing a paper without reading it |
| Looking at a dataset and trying a baseline | Production machine learning |
| Converting documents to Markdown | Perfect layout reproduction |
"""),
    ]},
    # ------------------------------------------------------------------ 12
    {"id": "future", "num": "12", "group": "Quality", "title": "Future improvements", "blocks": [
        ("md", """
These are ideas and plans. **None of them is implemented.**

- Build a small question set with known answers, measure answer quality and speed, and publish the numbers.
- A free-tier online deployment (needs HTTPS and a stronger login).
- Per-user libraries.
- A larger model option for computers with more memory.
- Compare retrieval with and without exact-word search on real documents.
- Reading order for two-column PDFs in the Converter.
- More OCR languages in the interface (they can already be set in `config.py`).
"""),
    ]},
    # ------------------------------------------------------------------ 13
    {"id": "troubleshooting", "num": "13", "group": "Reference", "title": "Troubleshooting", "blocks": [
        ("md", """
The user guide has a Troubleshooting tab for everyday problems. This section covers set-up and dependency problems.

| Problem | Likely cause | What to do |
|---|---|---|
| Pill says "Ollama offline" | The server is not running | `ollama serve` in another terminal, or `sudo systemctl start ollama` |
| Pill says "Model missing" | The model was never downloaded | `ollama pull qwen2.5:3b`, or pick an installed model on the Activity page |
| `pip install` reports version conflicts | A package was changed or unpinned | Delete `.venv`, run `./setup.sh` again; do not change the pinned versions one at a time |
| Terminal prints telemetry errors from ChromaDB | A newer posthog is installed | Keep `posthog==5.4.0` as in `requirements.txt` |
| First question is very slow | The embedding model is loading or downloading | Wait; it is downloaded once and then cached |
| "OCR required" and no Run OCR button | Tesseract is not installed | `sudo apt install tesseract-ocr`, restart the app |
| Port already in use | Another copy is running | Stop it with Ctrl + C, or use `--server.port 8502` |
| Code or settings changes do nothing | File watching is off | Stop and start `./run.sh` again, then refresh the browser |
| Sources disappeared after copying the folder | The index and files live in the folder | Copy the whole folder, including `database/` and `documents/` |
| Virtual environment will not start on another computer | `.venv` is tied to its original path | Delete `.venv` and run `./setup.sh` |
"""),
        ("code", "bash", "bash check_setup.sh   # shows ✓ or ✕ for each requirement, with the fix command"),
    ]},
    # ------------------------------------------------------------------ 14
    {"id": "references", "num": "14", "group": "Reference", "title": "References and acknowledgements", "blocks": [
        ("md", """
**Ideas and methods**
- Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020: answer from retrieved passages.
- Cormack, Clarke and Büttcher, *Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods*, SIGIR 2009: the merge used for hybrid search.
- Sebastian Leitner, *So lernt man lernen*, 1972: the box system behind the flashcard review.

**Models**
- Qwen2.5 (Qwen team), run through Ollama: <https://ollama.com/library/qwen2.5>
- BGE embeddings, `BAAI/bge-small-en-v1.5`: <https://huggingface.co/BAAI/bge-small-en-v1.5>

**Datasets.** None are used or shipped.

**Third-party software.** Streamlit, Ollama, ChromaDB, sentence-transformers, PyMuPDF, Tesseract, python-docx, openpyxl, Plotly, three.js, scikit-learn, pandas, requests, pytest.
Each has its own licence; check them before redistributing the app.

**Acknowledgements.** Built with Claude (Anthropic) as a coding assistant. The colour palette and the design brief came from the project owner.
"""),
    ]},
    # ------------------------------------------------------------------ 15
    {"id": "credits", "num": "15", "group": "Reference", "title": "Contributors and license", "blocks": [
        ("md", "__CREDITS__"),
    ]},
]
