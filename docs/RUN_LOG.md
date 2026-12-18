# 🗒️ Run Log — what's done, what's pending

Personal tracking sheet for **you**. I (Claude) can't see your computer, so
the status below is based only on what you've shown me in this chat
(screenshots / terminal output). **Tick the boxes yourself** as you go.

**Legend:** ✅ confirmed (you showed me it working) · ⏳ pending (I gave it to you, no confirmation yet) · ❓ unknown / needs a check

> **Quick way to know what you're running:** from v8 on, the app shows
> `Version v26 · Phase 21` (v23), `Version v22 · Phase 17` (v22), `Version v21 · Phase 16` (v21), `Version v20 · Phase 15` (v20), `Version v19 · Phase 14` (v19), `Version v18 · Phase 13` (v18), `Version v17 · Phase 12` (v17), `Version v16 · Phase 11` (v16), `Version v15 · Phase 10` (v15), `Version v14 · Phase 9` (v14), `Version v13 · Phase 8` (v13), `Version v12 · Phase 7` (v12), `Version v11 · Phase 6` (v11), `Version v10 · Phase 5` (v10), `Version v9 · Phase 4` (v9) or `Version v8 · Phase 3.9` (v8) at the bottom of the left sidebar. If it shows
> nothing, you're on v7 or older.

---

## 1. Updates (zips)

| # | Zip / folder | What it adds | Status | Your note |
|---|---|---|---|---|
| v1 | `personal-study-room-v1-phase1.zip` | Skeleton, chat UI, local history | ✅ ran (you showed the running app) | |
| v2 | `personal-study-room-v2-phase2.zip` | Ollama chat + streaming | ✅ ran (`ollama list` + green banner) | |
| v3 | `personal-study-room-v3-phase3-full.zip` | PDF upload, embeddings, ChromaDB, RAG | ✅ ran (BGE download log) | |
| v4 | `psr-update-v4` | 3-panel UI, export, chat delete | ✅ applied (your screenshot showed the v4 UI) | |
| v5 | `psr-update-v5` | Sources in sidebar, per-chat sources | ⏳ **not applied** when last checked | **Skip — v8 includes it** |
| v6 | `psr-update-v6` | RAG answer fix + speed | ⏳ pending | **Skip — v8 includes it** |
| v7 | `psr-update-v7` | Dark theme + UI redesign | ⏳ pending | **Skip — v8 includes it** |
| v8 | `psr-update-v8` | OCR for scanned PDFs + run log | ⏳ pending | **Skip — v10 includes it** |
| v9 | `psr-update-v9` | Clickable citations + page viewer, tablet fixes | ⏳ pending | **Skip — v10 includes it** |
| v10 | `psr-update-v10` | Research Studio | ⏳ pending | **Skip — v11 includes it** |
| **v11** | `personal-study-room-v11-full.zip` | **FULL project A–Z**: + literature-review table & Excel/Markdown export | ⏳ **pending — apply first** | |
| v12 | 17 files + `cp` script | Dataset Lab | ⏳ pending | **Skip — v13 includes it** |
| v13 | `personal-study-room-v13-full.zip` | Full project + Converter | ⏳ pending | **Skip — v14 includes it** |
| v14 | `personal-study-room-v14-full.zip` | Full project (all 9 phases) + `check_setup.sh` | ⏳ pending | **Skip — v15 includes it** |
| v15 | `personal-study-room-v15-full.zip` | Full project: Activity dashboard, Converter table fixes | ⏳ pending | **Skip — v17 includes it** |
| v16 | `personal-study-room-v16-full.zip` | Full project: Practice flashcards, hybrid search, goals/timer, speed test, backup, tests | ⏳ pending | **Skip — v17 includes it** |
| v17 | `personal-study-room-v17-full.zip` | Full project: Home / Features / Manual pages, new colours, larger text | ⏳ pending | **Skip — v18 includes it** |
| v18 | `personal-study-room-v18-full.zip` | Full project: top navigation, Library panel, scrolling Home, User guide, About | ⏳ pending | **Skip — v19 includes it** |
| v19 | `personal-study-room-v19-full.zip` | Full project: + Documentation section, LICENSE, diagrams, phone fixes | ⏳ pending | **Skip — v20 includes it** |
| v20 | `personal-study-room-v20-full.zip` | Full project A–Z: + interactive 3D Home picture (three.js, offline), README tree and test-count fixes | ⏳ pending | Use first |
| v21 | `personal-study-room-v21-patch.zip` | Patch: fixed top bar, readable disabled/hint text | ✅ installed (files copied) | |
| v22 | `personal-study-room-v22-patch.zip` | Patch: browser-tab logo removed; installer clean-up fixed | ✅ installed and pushed | |
| v23 | `personal-study-room-v23-patch.zip` | Patch: short visual README, trackers moved to `docs/`, scroll fix, repo links | ✅ installed and pushed | |
| v24 | `personal-study-room-v24-patch.zip` | Patch: README summary/problem/features, User Manual, offline model loading | ⏳ install in progress | |
| v25 | `personal-study-room-v25-patch.zip` | Patch: README and portfolio rewritten to the templates | ⏳ pending | |
| **v26** | `personal-study-room-v26-patch.zip` | **Patch**: 3D picture goes back when you click empty space | ⏳ **pending — run after v25** | |

👉 **Use the v20 full zip, then the v21 to v26 patches.** Each later improvement comes as a patch zip with an `install.sh`. The v20 zip is the complete project.

## 2. One-time commands still pending

| ☐ | Command / action | Why | Status |
|---|---|---|---|
| ☐ | `sudo apt install tesseract-ocr` | Needed for OCR (scanned PDFs / your class notes). Without it the app shows an install hint instead | ⏳ |
| ☐ | Unzip `personal-study-room-v20-full.zip` over your project (commands below) | Installs the whole project (v20) | ⏳ |
| ☐ | Restart the app + hard-refresh the browser (**Ctrl+Shift+R**) | Loads the dark theme and new code | ⏳ |
| ☐ | Re-upload your PDFs inside the chat you want | Since v5, sources belong to a chat; old uploads aren't attached to any chat | ⏳ |
| ☐ | Press **Run OCR** on any source showing **⚠ OCR required** | Reads the scanned pages (about 1–3 s per page) | ⏳ |
| ☐ | `rm -rf <your-project-path>/database/study` *(optional)* | Clears old invisible index data from before v5 | ⏳ optional |
| ☐ | Delete stray `psr-update-v4/` and `psr-update-v5/` folders **inside** the project folder *(optional)* | Cleanup from the earlier nested-unzip mix-up | ❓ check with `ls <your-project-path>` |
| ☐ | `ollama ps` then `ollama stop qwen2.5-coder:7b` *(optional)* | Frees RAM/CPU so answers are faster | ❓ |

### Commands for the full zip (v20)

```bash
# 1. go to the folder that CONTAINS your project folder, e.g. its parent
cd <parent-of-your-project-folder>
# 2. unzip over it (your chats, uploaded PDFs and database folders are not touched)
unzip -o <path-to-download>/personal-study-room-v20-full.zip
# 3. install dependencies into the existing virtual environment
cd <your-project-path>
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

If your project folder has a different name (for example `personal-study-room-app`),
unzip into a temporary folder and copy it in:
`cp -r <temp>/personal-study-room/. <your-project-path>/`

If you only want the Phase 8 files on top of v12, ask for a file list; the full zip is the supported route.

## 3. Things to check after applying v26

| ☐ | Check | Expected |
|---|---|---|
| ☐ | Library panel bottom (open **Library**) | `Version v26 · Phase 21` |
| ☐ | Click **Practice**, add a PDF, **Make cards** | Cards appear in **Review** with a source page |
| ☐ | Activity → **Run speed test** | Seconds to first word and words per second |
| ☐ | Click **Activity** | Cards, charts and the log table appear |
| ☐ | Converter → a PDF/Word file with a table that has merged cells | Preview keeps the layout (merged cells), with a ⚠ note |
| ☐ | `bash check_setup.sh` inside the project folder | Every required line shows ✓ |
| ☐ | Converter → add a PDF and a .docx → **Convert** | Cards with preview; **Download .md** works |
| ☐ | Dataset Lab → add a CSV → open **Data explorer** → try each tab | Overview, Quality, Charts, ML advice and Images tabs all work |
| ☐ | Research Studio → **Open table** → **Build table** (2 papers) → Download Excel | Table has one row per paper; the Excel opens |
| ☐ | Click **Research Studio**, add 2 papers, ask "Compare the methods of these papers" | Answer names both papers; Sources lists both |
| ☐ | Page look | Dark theme, blue "Study Library" button |
| ☐ | Upload a text PDF | **✓ Ready** badge |
| ☐ | Upload a scanned PDF | Progress "OCR, page 1/N" → **✓ Ready** (or **⚠ OCR required** + install hint if Tesseract isn't installed) |
| ☐ | Ask "what is this PDF about?" | Answer based on the file, with a **Sources (n)** drop-down |
| ☐ | Ask a question, open **Sources (n)** and click a citation | A window shows the real PDF page with highlighted text; Previous/Next work; Esc closes |
| ☐ | Press **Stop generating** mid-answer | Partial text kept, marked *generation stopped* |
| ☐ | Export → Word / PDF / Excel | Generate → Download works |
| ☐ | Narrow the browser window | Right panel becomes an **Export** menu in the header |

## 4. Roadmap — not started yet

| Phase | What | Status |
|---|---|---|
| 4 | Clickable citations that open the PDF at the cited page | ✅ built in v9, **awaiting your test** |
| 5 | Research Studio — multi-paper RAG & comparison | ✅ built in v10, **awaiting your test** |
| 6 | Literature-review Excel + Markdown export | ⬜ not started |
| 7 | Dataset Lab — CSV/XLSX analysis, charts, ML suggestions | ✅ built in v12, **awaiting your test** |
| 8 | PDF/DOCX → Markdown converter | ✅ built in v13, **awaiting your test** |
| 9 | Final polish | ✅ built in v14, **awaiting your test** |
| 10 | Activity dashboard + Converter table fixes | ✅ built in v15, **awaiting your test** |
| 11 | Practice, hybrid search, goals/timer, speed test, backup, tests | ✅ built in v16, **awaiting your test** |
| 12 | Home / Features / Manual pages, new colours, larger text | ✅ built in v17, **awaiting your test** |
| 13 | Top navigation, Library panel, scrolling Home, User guide, About | ✅ built in v18, **awaiting your test** |
| 14 | Documentation section, LICENSE, diagrams, phone fixes | ✅ built in v19, **awaiting your test** |
| 15 | Interactive 3D Home picture (three.js), README tree and test-count fixes | ✅ built in v20, **awaiting your test** |

## 5. Known limitations (so nothing surprises you)

- OCR reads **printed** text. Handwriting and very blurry photos give poor or empty results.
- OCR costs time: roughly 1–3 s per page on a CPU. One file is capped at 120 OCR pages (`MAX_OCR_PAGES` in `app/config.py`).
- On a phone, Streamlit scrolls to the bottom on load, so the page title may start just off-screen.
- I tested the app with a *fake* Ollama and stand-in embeddings (my sandbox can't reach either). **Real answer quality and speed on your laptop are still unverified** — that's your first real test.

---
*Update this file whenever you apply something; paste it back to me and I'll keep it in sync.*
