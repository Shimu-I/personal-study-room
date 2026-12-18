# 🧪 Testing Status — Personal Study Room

**Current build:** v26 · Phase 21 (`personal-study-room-v20-full.zip` + `personal-study-room-v21-patch.zip`)
**Last updated:** 2026-11-24

This file answers three questions:

1. **What do you have?** (section 1)
2. **What has been tested, by whom, with what result?** (sections 2 and 3)
3. **What is left for you to test?** (sections 4 and 5)

> **Honest note on trust levels.** I (Claude) tested in a cloud sandbox with a
> **fake Ollama server** and **stand-in embeddings** (the sandbox can't reach
> Ollama or Hugging Face). So my tests prove the *app logic and interface*
> work. They do **not** prove real answer quality or real speed on your
> laptop. Only your own run can prove that.

**Legend:** ✅ passed · ⏳ not yet tested · ❌ failed / problem found · ➖ not applicable

---

## 1. What you have

| Area | What exists | Delivered in |
|---|---|---|
| App shell | Streamlit app, local chat history (JSON files), Explanation modes (Student / Professional / Research) | v1–v2 |
| Local AI | Ollama connection, model `qwen2.5:3b`, streaming answers | v2 |
| Study Library | PDF upload → text extraction → chunks → BGE embeddings → ChromaDB → answers with citations | v3 |
| Per-chat sources | Each chat has its own private sources | v5 |
| Answer-quality & speed fixes | Excerpts placed next to the question, 3 excerpts, trimmed history, overview-question handling | v6 |
| Dark UI | Dark professional theme, redesigned sidebar / header / welcome screen / export panel, responsive tablet + phone layout, Stop button | v7 |
| OCR | Scanned PDFs read with Tesseract (automatic + **Run OCR** button) | v8 |
| Exports | Markdown, Word, PDF, Excel of the current conversation | v4 (panel redesigned v7) |
| Tracking | `RUN_LOG.md` (what to run), this file, version label in the sidebar | v8 / v9 |
| Clickable citations | Click a source → real PDF page with highlighted text, Previous/Next, excerpt the AI saw | v9 |
| Tablet fixes | Long chat titles wrap; header no longer overlaps | v9 |
| Health check | `bash check_setup.sh` lists ✓/⚠/✕ with the fix command | v14 |
| Converter | PDF/DOCX → Markdown: headings, bold/italic, lists, tables, links, pictures, OCR, preview, .md/.zip download | v13 |
| Dataset Lab | CSV/TSV/Excel/images/ZIP, quality checks, charts, rule-based ML advice, quick baseline, report, data-aware chat | v12 |
| Literature review | Table of one row per paper (AI draft), editable, export Excel + Markdown | v11 |
| Research Studio | Several papers per chat, comparison questions cover every paper, "Ask about" paper filter, research prompts; each section has its own chat | v10 |
| Practice | AI flashcards from your sources, spaced review (Leitner boxes), edit/delete, Anki export | v16 |
| Hybrid search | Meaning search + exact-word search merged (`HYBRID_RETRIEVAL` in `config.py`) | v16 |
| Model + speed | Pick the Ollama model; speed test (first word, words per second) | v16 |
| Goals | Daily goal, streaks, focus timer | v16 |
| Backup, password, tests | One-click backup zip; optional `PSR_PASSWORD`; `./run_tests.sh` (52 tests) | v16 |
| Home, Features, Manual | Landing page with no sidebar, feature overview, step-by-step manual with troubleshooting | v17 |
| New look | Lavender-and-cream theme, 17 px body text, 30–48 px headings, serif headings | v17 / v18 |
| Documentation | 15-section technical documentation page (overview to licence) with contents, search, architecture and data-flow diagrams; written from the code, "not measured" where nothing was measured | v19 |
| 3D Home picture | Floating pages and a question orb drawn with three.js (bundled, offline); click a page to see the three closest passages | v20 |
| Top navigation | No permanent sidebar: top bar on every page; Library panel (files + chats) opens from the top bar; one scrolling Home (About, Features, How it works), User guide and About (models, preprocessing, evaluation, limits) | v18 |
| Converter compare | Original PDF page next to the Markdown | v16 |
| Activity dashboard | Study log: time per section / day / hour, work sessions, full action log, CSV export, privacy switches | v15 |
| Converter tables | Merged cells kept (HTML), tables without lines found, tables split over pages joined, Table style option | v15 |
| **Not built yet** | Nothing — all 10 phases are built | – |

---

## 2. Tested by YOU (confirmed from what you showed me in chat)

| Item | Result | Evidence you gave |
|---|---|---|
| Ollama installed, `qwen2.5:3b` pulled | ✅ | `ollama list` output |
| v1–v3 run; app opened with green "connected" banner | ✅ | Screenshot |
| BGE embedding model downloaded | ✅ | Your log file |
| v4 applied and running | ✅ | Screenshot of the v4 UI |
| Answer quality on v4 | ❌ **problem found** | Model said "you haven't provided any text…" (fixed in v6, **not yet re-tested by you**) |
| Speed on v4 | ❌ **problem found** | "too slow to work with" (tuned in v6, **not yet re-tested by you**) |
| Scanned class-note PDF on v4 | ❌ **problem found** | No readable text (OCR added in v8, **not yet re-tested by you**) |
| v5 – v14 | ⏳ | **No confirmation yet** that any of these were applied |

---

## 3. Tested by ME (sandbox, real browser, fake Ollama)

Method: real Streamlit 1.38 app driven by headless Chromium (Playwright), a
fake Ollama server, stand-in embeddings, generated test PDFs (one with text,
one scanned image-only). Real Tesseract 5.3.4 was used for OCR.

### Passed ✅
| Test | Result |
|---|---|
| Python syntax check of every module; app starts with no server errors | ✅ |
| Empty state + welcome screen with 4 suggested prompts (disabled until a source exists) | ✅ |
| Upload a text PDF → **✓ Ready** badge with chunk count; long file name wraps (not truncated) | ✅ |
| Scanned PDF **without** Tesseract → **⚠ OCR required** + install hint, no Run OCR button | ✅ |
| Scanned PDF **with** Tesseract → automatic OCR, progress, **✓ Ready** ("OCR on 2 pages", about 2.6 s) | ✅ |
| OCR-required status survives an app restart; **Run OCR** turns it into Ready | ✅ |
| OCR text reaches the model, and the excerpt cites the right file | ✅ (checked in the fake server's received prompt) |
| Normal text PDF pages are **not** OCR'd | ✅ |
| Blank page with OCR → "no readable text" result (Python level) | ✅ |
| Question → retrieval runs → answer streams in the center column | ✅ |
| **Sources (n)** drop-down under answers | ✅ |
| **Stop generating** keeps the partial text and marks it "generation stopped" | ✅ |
| Export Markdown / Word / PDF / Excel: files downloaded **and opened** (docx valid, xlsx has rows, PDF has text, md correct) | ✅ |
| Export reverts to **Generate** after the chat grows (no stale downloads) | ✅ |
| New chat → reopen old chat from Recent chats: history **and** sources restored | ✅ |
| Delete-chat confirmation dialog appears (Cancel path) | ✅ |
| Manage menu opens | ✅ |
| **Ollama offline** state: red pill, error banner, composer disabled with message | ✅ |
| Layout at 1440 px / 900 px / 390 px: no horizontal overflow; right panel becomes an **Export** menu on narrow screens | ✅ |
| Installer script dry-run on a throwaway folder (copies files, detects Tesseract) | ✅ |
| **v9:** citations appear as buttons; clicking opens the viewer with the real page image | ✅ |
| **v9:** highlight drawn on the cited text (16 passages on a test page); original PDF file unchanged | ✅ |
| **v9:** Previous / Next navigation (1 → 2 → 1); Esc closes; excerpt drop-down shows text | ✅ |
| **v9:** scanned page renders without highlight; out-of-range page numbers clamp | ✅ |
| **v9:** citations still clickable after reopening a saved chat | ✅ |
| **v9:** tablet — long chat titles no longer overflow; header no longer overlaps (screenshot + automated overflow check) | ✅ |
| **v9:** full regression (exports, Stop, chat switching, responsive widths) re-run | ✅ |
| **v10:** Research Studio opens with its own title, welcome screen and research prompts | ✅ |
| **v10:** two papers added; comparison question sends excerpts from BOTH papers; Sources lists both | ✅ |
| **v10:** "Ask about" limits retrieval to the chosen paper only | ✅ |
| **v10:** switching sections starts a clean chat; recent chats are labelled with their section | ✅ |
| **v10:** research rules reach the model's system prompt (name the paper, "not stated") | ✅ |
| **v10:** regression (exports, history, viewer, no overflow at tablet/phone width) re-run | ✅ |
| **v11:** literature-review card only in Research Studio; button disabled with no papers | ✅ |
| **v11:** Build table reads 2 papers with a progress bar, then shows the table; banner disappears | ✅ |
| **v11:** Excel opens, has header + one row per paper + "About" sheet; text with `|` is kept | ✅ |
| **v11:** Markdown has summary table + per-paper sections | ✅ |
| **v11:** results are saved per chat; reopening needs no rebuild | ✅ |
| **v11:** earlier features (exports, history, viewer, Research Studio) re-tested, no regressions | ✅ |
| **v12:** CSV, Excel (2 sheets), ZIP of images and a malicious ZIP (unsafe paths) all load or are skipped safely | ✅ |
| **v12:** broken and empty CSVs show ✕ Failed with a reason; explorer opens on a readable table | ✅ |
| **v12:** Overview, Quality, Charts (Plotly), Machine learning and Images tabs render with no errors | ✅ |
| **v12:** ML advice finds task type, leakage (a copy of the target) and imbalance; quick baseline beats the dummy | ✅ |
| **v12:** dataset report downloads as Markdown; removing a file works | ✅ |
| **v12:** the model receives the data profile with a question; Dataset Lab has its own chats | ✅ |
| **v12:** no horizontal overflow at desktop, tablet and phone widths | ✅ |
| **v12:** earlier features re-tested (exports, Research Studio, literature review), no regressions | ✅ |
| **v13:** PDF → Markdown keeps headings, bold/italic, bullet and numbered lists; removes repeated header/footer and page numbers | ✅ |
| **v13:** ruled PDF table becomes a Markdown table; DOCX table, nested lists, links and pictures convert | ✅ |
| **v13:** scanned PDF page is read with OCR and flagged with a warning; without OCR a clear warning appears | ✅ |
| **v13:** broken / wrong-type files give a readable ✕ Failed message | ✅ |
| **v13:** Converter screen: convert 4 files, preview, raw tab, download .md, download all .zip, remove, results survive reload | ✅ |
| **v13:** no horizontal overflow at tablet and phone widths | ✅ |
| **v13:** all earlier modules re-tested, no regressions | ✅ |
| **v14:** colour contrast measured: every text/background pair is at least 4.5:1 (WCAG AA) | ✅ |
| **v14:** `check_setup.sh` runs and reports missing pieces with the fix command | ✅ |
| **v14:** Remove source (confirm), Clear chat (confirm) and Delete chat (confirm) all work; Tab key shows a visible focus outline on every control | ✅ |
| **v14:** deleting a chat now also deletes its PDFs, datasets and literature-review table (found and fixed in this round) | ✅ |

### Bugs I found and fixed during testing (so you know they were real)
Center column hidden by a CSS rule · viewer crashed on `st.image` argument (Streamlit 1.38 differs) · viewer Previous button one click behind · export names showing as text ("article Markdown") ·
long answers not wrapping · deleting a chat left its uploaded files on disk · new chat missing from Recent chats until the next click ·
sidebar covering the screen on phones · stale export downloads.

### NOT tested by me ⏳
| Item | Why |
|---|---|
| Real Ollama + real `qwen2.5:3b` answers (quality, correctness) | Sandbox can't run it |
| Real speed / time-to-first-word on your laptop | Needs your hardware |
| Real BGE embeddings' retrieval quality | Stand-in embeddings used |
| Confirming a delete (chat or source) and **Clear chat** dialog's confirm path | Only the Cancel path was exercised |
| Keyboard-only navigation and focus ring check; measured text contrast | Judged from screenshots only |
| Real phone / Firefox / Safari | Only Chromium tested |
| Large PDFs (hundreds of pages), the 120-page OCR cap, non-English OCR | Not run |
| Confirm paths of **Delete chat / Remove source / Clear chat**: my last automated attempt hit a test-script problem, not an app error, so they stay on your checklist (items 54 and earlier) | Cancel path only |
| **v13 Converter** on your real PDFs (multi-column papers, math, forms, very long files), heading detection accuracy | Only simple generated files tested |
| **v12 Dataset Lab** with your real data, very large files (200k-row cap), image ZIPs with thousands of files, answer quality of the data chat | Only small synthetic data tested |
| **v11 table cell editing** (the grid is drawn on a canvas, so my browser test could not type into it) and AI cell accuracy with the real model | Not automated |
| **v10 Research Studio** answer quality with the real 3B model and real papers (accuracy of per-paper claims) | Only canned replies from a stand-in model |
| **v9 viewer** on real multi-column / scanned textbooks, very large PDFs, and highlight accuracy on your real notes | Only simple test PDFs used |
| Research Studio, Dataset Lab | Not built (general chat only) |

---

## 3b. New in v15 (Phase 10) — tested by me in the sandbox (12 checks ✅)

| # | Check | Result |
|---|---|---|
| 1 | Word table with a merged header cell keeps every value in its column | ✅ |
| 2 | Word table: vertical merge and bold text kept | ✅ |
| 3 | PDF table with a merged header: written as an HTML table with `colspan` | ✅ |
| 4 | PDF table with wrapped cell text: lines joined (no stray `<br>`) | ✅ |
| 5 | PDF table with no lines (academic style) found and written as a table | ✅ |
| 6 | A two-column prose PDF produced no false tables | ✅ |
| 7 | A table split over two pages is joined into one table, header not repeated | ✅ |
| 8 | Preview shows `colspan` / `rowspan` tables correctly, no horizontal overflow | ✅ |
| 9 | `report.pdf` and `report.docx` no longer overwrite each other | ✅ |
| 10 | Activity page: totals match my own calculation; no overflow at 1440 and 390 px | ✅ |
| 11 | Questions, answers, uploads and conversions are written to the log | ✅ |
| 12 | All sections still open with no errors (regression) | ✅ |

Not tested by me: your own PDFs and Word files (see the checklist below), and how the time estimate feels over a real week.

---

## 3f. New in v19 (Phase 14) — tested by me (browser checks ✅ + 52 automatic tests ✅)

- **Docs** page opens from the top bar and footer; all 15 sections render with no error (a test opens every one); search finds the right sections and says "nothing found" for nonsense; Previous / Next and "Open section" work.
- Architecture and data-flow diagrams show fully at 1440 px; at 390 px they scroll sideways inside their frame instead of widening the page.
- Phone fixes found while testing: the top bar was one long column of buttons (now wraps 3 per row); the app opened scrolled below its top menu (now starts at the top); metric numbers such as "1 day" were cut off (fixed).
- Screenshots in `assets/` were taken on a clean copy, so they show no test data.
- Not tested: the Docs page on a real phone and other browsers; the commands in the Docs against your machine.
- Honest content rule: the Docs say "not measured" for answer quality and speed, "not applicable" for training and datasets, and list future ideas as not implemented.

## 3e. New in v18 (Phase 13) — tested by me (browser checks ✅ + 52 automatic tests ✅)

- Home (hero with an example answer, why it exists, features list, how it works, footer), User guide (10 tabs) and About open with no error at 1440 px and 390 px, no sideways scrolling.
- Top bar inside the app switches between all six tools with no error; **Library** opens the file and chat panel (checked after finding my first test clicked the wrong button); **Guide** and the brand button return to the pages.
- Sizes measured in the browser: body 17 px, section headings about 30 px, main heading 48 px, buttons 16 px, small notes 15 px.
- Not tested: Library panel on a real phone and in Firefox/Safari; the guide commands on your machine; any claim about answer accuracy (the About page says there is no benchmark yet).

## 3d. New in v17 (Phase 12) — tested by me (52 automatic tests ✅ + browser checks ✅)

- Home, Features and Manual open with no sidebar and no error, on desktop (1440 px) and phone (390 px) widths; no sideways scrolling.
- Home buttons open each section; the Home button in the sidebar returns; the password screen still comes first.
- New colour theme and 18 px body text checked by screenshot on Home, Features, Manual, Study Library, Converter, Practice and Activity.
- Found and fixed while testing: card text was cut off on Home, the Export labels overlapped their buttons, and charts were still default blue.
- Not tested: how it looks on your screen, the Manual commands on your machine, and the Dataset Lab charts with real data.

## 3c. New in v16 (Phase 11) — tested by me (13 checks ✅ + 42 automatic tests in `tests/`)

| # | Check | Result |
|---|---|---|
| 1 | Exact-word search finds a page that meaning search misses (real ChromaDB, stand-in embeddings); never leaks another chat's pages | ✅ |
| 2 | Practice: cards made from a PDF (progress bar, source page on each card), saved one by one | ✅ |
| 3 | Review: Show answer → Good moves the card to box 1 and lowers "Due now" | ✅ |
| 4 | My cards table, Anki export, edit and delete (unit tests) | ✅ |
| 5 | Daily goal bar and streak numbers; focus timer start/stop saves the exact seconds | ✅ |
| 6 | Model picker lists models; speed test runs and shows numbers | ✅ |
| 7 | Converter **Compare with original**: PDF page image next to its Markdown | ✅ |
| 8 | Backup: Prepare → Download; zip holds documents, cards and BACKUP_INFO.txt | ✅ |
| 9 | Password screen: wrong password rejected, right one opens the app | ✅ |
| 10 | All 7 sections open with no error at 1440 px, no horizontal overflow | ✅ |
| 11 | Chat still answers and logs question/answer | ✅ |
| 12 | `./run_tests.sh`: 42 tests pass (logic, converter, cards, activity, screens) | ✅ |
| 13 | A real bug caught by my browser test and fixed (Activity page crashed once focus time existed) | ✅ |

**Not tested by me:** real flashcard quality with `qwen2.5:3b`; real speed numbers; real embeddings with hybrid search; backup size with your big PDFs.

---

## 4. Left for YOU to test (v20 checklist)

Apply first (replace `<your-project-path>`):

```bash
sudo apt update
sudo apt install tesseract-ocr
cd ~/Downloads
unzip -o personal-study-room-v11-full.zip
(see RUN_LOG.md for the commands)
cd <your-project-path>
./run.sh
```

Then hard-refresh the browser tab (**Ctrl+Shift+R**) and fill the **Your result** column.

| # | Test | Expected | Your result |
|---|---|---|---|
| 1 | Sidebar bottom (open the app first) | `Version v26 · Phase 21` | ☐ |
| 2 | Look of the page | Cream background, lavender left menu, navy active "Study Library" button | ☐ |
| 3 | Header | Green pill "Connected · qwen2.5:3b" | ☐ |
| 4 | Upload a **text** PDF | ✓ Ready + chunk count | ☐ |
| 5 | Ask "What is this PDF about?" | Answer **based on the file** (not "you haven't provided any text") | ☐ |
| 6 | **Speed:** note seconds until the first words appear | Write the number → ______ s | ☐ |
| 7 | **Speed:** note total time for a short answer | ______ s | ☐ |
| 8 | Upload your **scanned class-note** PDF | Progress "OCR, page 1/N" → ✓ Ready | ☐ |
| 9 | Ask a question about the scanned notes | Answer uses its content; Sources (n) shows file + page | ☐ |
| 10 | Check the cited page number against the real PDF | Matches | ☐ |
| 11 | Press **Stop generating** mid-answer | Partial text kept, marked stopped | ☐ |
| 12 | Export → Markdown, Word, PDF, Excel | Each downloads and opens correctly | ☐ |
| 13 | **New chat**, then reopen the old one from Recent chats | History and sources come back | ☐ |
| 14 | Delete a chat via ⋯ → **Delete chat** → confirm | Chat removed | ☐ |
| 15 | **Manage** → Remove a source → confirm | Source removed | ☐ |
| 16 | **Clear chat** → confirm | Messages cleared, sources kept | ☐ |
| 17 | Try each **Explanation mode** (Chat settings) | Tone/depth changes | ☐ |
| 18 | Narrow the browser window | Right panel → **Export** menu in the header | ☐ |
| 19 | Stop Ollama (`sudo systemctl stop ollama`), refresh | Red "Ollama offline" + banner; start it again and refresh → green | ☐ |
| 20 | Try keyboard only (Tab / Enter) through the sidebar and composer | Focus ring visible, everything reachable | ☐ |
| 21 | Under an answer, open **Sources (n)** and click a citation | Window opens with the real PDF page | ☐ |
| 22 | Check the yellow highlight on a text PDF | Highlights the passage the answer is based on | ☐ |
| 23 | Press **Next / Previous** in the viewer | Pages change; "Page X of N" updates | ☐ |
| 24 | Open a citation from a **scanned** (OCR) file | Page image shown, no highlight, excerpt drop-down has text | ☐ |
| 25 | Open an old chat from before v9 | Plain-text citations still show (not clickable) | ☐ |
| 26 | Click **Research Studio**; add 2–3 of your real papers | Each shows ✓ Ready; "Ask about" selector appears | ☐ |
| 27 | Ask "Compare the methods of these papers" | Answer mentions each paper by name | ☐ |
| 28 | Click **Summarize each paper** | One short summary per paper, nothing mixed up | ☐ |
| 29 | Pick one paper in **Ask about**, ask "What dataset is used?" | Only that paper is used and cited | ☐ |
| 30 | Click a citation in Research Studio | Viewer opens that paper at the cited page | ☐ |
| 31 | Click **Study Library**, then reopen the research chat from **Recent chats** | Study Library starts clean; research chat comes back with its papers | ☐ |
| 32 | Research Studio → **Open table** → **Build table** with 2–3 real papers | Progress bar, then one row per paper | ☐ |
| 33 | Compare 3 cells with the real paper (use **Pages used**) | Mostly right; wrong cells are fixable | ☐ |
| 34 | Double-click a cell, change it, close and reopen the table | Your edit is still there | ☐ |
| 35 | **Download Excel** and open it | Formatted sheet + "About" sheet, your edit included | ☐ |
| 36 | **Download Markdown** and open it | Summary table + a section per paper | ☐ |
| 37 | Dataset Lab → add one of your real CSV/Excel files | Appears with ✓ Ready; explorer opens | ☐ |
| 38 | Check the **Overview** and **Quality** tabs against your file | Row/column counts and missing % are right | ☐ |
| 39 | **Charts** tab: draw a histogram, correlation heatmap and a scatter | Charts appear, readable on the dark theme | ☐ |
| 40 | **Machine learning** tab: choose a target, then **Run quick baseline** | Sensible task type; baseline finishes (under ~1 min) | ☐ |
| 41 | Add a ZIP of image folders | Folders listed with counts; thumbnails show; advice appears | ☐ |
| 42 | Ask "Which column should I predict?" | Answer mentions your real column names | ☐ |
| 43 | **Download dataset report** and open it | Markdown with overview, quality, advice | ☐ |
| 44 | Add a broken/empty CSV | Shows ✕ Failed with a reason; other files still work | ☐ |
| 45 | Converter → convert one of your own text PDFs (lecture notes / a paper) | Headings, bold, lists look right in **Preview** | ☐ |
| 46 | Open the **Markdown** tab and compare with the PDF | Reading order correct; header/footer lines gone | ☐ |
| 47 | Convert a Word file with a table and a list | Table and list appear correctly | ☐ |
| 48 | Convert a scanned PDF (OCR ticked) | Text appears with a ⚠ OCR warning | ☐ |
| 49 | Tick **Include pictures**, convert, **Download .zip** | Zip contains the .md and an `_images` folder; pictures show in the preview | ☐ |
| 50 | **Download .md** and open it in a Markdown editor | File opens and looks like the preview | ☐ |
| 51 | Close and restart the app, open **Converter** | Earlier conversions are still listed | ☐ |
| 52 | Convert a two-column paper | Note how much needs cleaning (known weak spot) | ☐ |
| 53 | `bash check_setup.sh` in the project folder | All required lines ✓ (⚠ for optional Tesseract is fine) | ☐ |
| 54 | Delete a chat (⋯ menu) and press **Delete chat** in the confirmation | Chat disappears, and its uploaded files are gone from `documents/` (I tested this in the sandbox; confirm on your machine) | ☐ |

**Optional / only if something is slow or wrong**
| Problem | What to try |
|---|---|
| Answers slow | Close other apps; check `ollama ps`; `ollama stop qwen2.5-coder:7b`; try `ollama pull qwen2.5:1.5b` and set `DEFAULT_MODEL` in `app/config.py` |
| OCR slow | Set `OCR_DPI = 150` in `app/config.py` |
| Wrong/empty OCR text | Printed text only; handwriting is not supported |

---

### v15 additions (items 55–62)

| # | What to do | What you should see | Result |
|---|---|---|---|
| 55 | Left menu → **Activity** | A page with **Active time**, **Study days**, **Questions asked**, **Files added**, **Files converted** | ☐ |
| 56 | Use Study Library for a few minutes (ask 2 questions), open **Activity** → **Today** | Questions asked is 2 more; the Study Library bar grows | ☐ |
| 57 | Scroll to **Work sessions** | One row per working session with From, To and Active time | ☐ |
| 58 | **Everything you did** → filter by "Asked a question" | Your questions with the time of each; **Took** is shown for answers | ☐ |
| 59 | **Download log (CSV)** | A file opens in a spreadsheet | ☐ |
| 60 | Turn off **Save question and file names**, ask a question | The new row has no text in **Detail** | ☐ |
| 61 | **Converter** → convert **your own PDF that has a table** (try both ruled and no-lines tables) | The table keeps its columns; merged cells show as merged in Preview; check the ⚠ notes | ☐ |
| 62 | **Converter** → convert **your own Word file with a merged-cell table** | Same layout as in Word; **Table style** option works (Markdown only / HTML always) | ☐ |

### v16 additions (items 63–73)

| # | What to do | What you should see | Result |
|---|---|---|---|
| 63 | **Activity** → **Model and speed**: open the model list | Your Ollama models are listed; choosing one changes the pill in the other sections | ☐ |
| 64 | Press **Run speed test** twice | First word in ___ s, ___ words per second. **Send me these numbers** | ☐ |
| 65 | Activity → start the **focus timer**, wait a minute, **Stop and save** | The clock counts; the time is saved; the goal bar and streak show | ☐ |
| 66 | **Practice** → add a PDF under **Sources** → **Make cards** (5) | 5 cards with a source page; check 3 against the book | ☐ |
| 67 | **Review** → Show answer → Again / Good / Easy | "Due now" drops; an **Again** card comes back | ☐ |
| 68 | **My cards** → edit one, delete one, **Export for Anki** | Changes saved; the .tsv imports into Anki | ☐ |
| 69 | Study Library → ask a question that uses an exact name or number from your PDF | The right page is cited | ☐ |
| 70 | **Converter** → convert a PDF → **Compare with original** | Original page left, Markdown right | ☐ |
| 71 | Activity → **Prepare backup** → **Download backup** → `unzip -l <file>` | Lists your books, chats and cards | ☐ |
| 72 | `export PSR_PASSWORD=test` then `./run.sh` | A login screen; wrong password refused; right one opens | ☐ |
| 73 | `pip install -r requirements-dev.txt` then `./run_tests.sh` | All tests pass | ☐ |

### v17 additions (items 74–80) — superseded by the v18 list below; still worth a look

| # | What to do | What you should see | Result |
|---|---|---|---|
| 74 | Start the app and open it in the browser | The **Home** page with **no sidebar**; the footer says `v17 · Phase 12`; text is large and easy to read | ☐ |
| 75 | Click **Features**, then **Manual**, then every tab in the Manual | All pages open; nothing is cut off | ☐ |
| 76 | On Home click **Open Converter** | The app opens on the Converter with the sidebar; **Home** (top of the left menu) returns to the Home page | ☐ |
| 77 | Look at Study Library, Dataset Lab, Activity | Cream background, lavender menu, navy buttons; charts use the new colours | ☐ |
| 78 | Follow "Your first five minutes" in the Manual from a fresh terminal | Every command works as written. **Tell me any step that is wrong or unclear** | ☐ |
| 79 | Open the app on a phone or narrow window | No sideways scrolling; buttons are easy to tap | ☐ |
| 80 | Is the text size right? Zoom the browser (Ctrl + / Ctrl −) if not | Tell me if you want it bigger or smaller by default | ☐ |

### v19 additions (items 88–94)

| # | What to do | What you should see | Result |
|---|---|---|---|
| 88 | Click **Docs** in the top bar | A documentation page with a contents list and section 01 | ☐ |
| 89 | Click through sections 01–15 with the contents list and the Next button | Every section opens; nothing is cut off | ☐ |
| 90 | Search for `ocr`, then press **Open section** on a result | The matching section opens | ☐ |
| 91 | Open section 07 and follow it on your machine | Every command works. **Tell me any step that is wrong** | ☐ |
| 92 | Check sections 09 and 10 against what you know | Honest: no invented numbers; tell me anything you disagree with | ☐ |
| 93 | Open the Docs on your phone, section 04 | The diagram scrolls sideways inside its frame; the page itself does not | ☐ |
| 94 | Fill in `GITHUB_URL` and `AUTHOR_NAME` in `app/config.py`, restart | Your name and link appear in the footer and in Docs section 15 | ☐ |

### v18 additions (items 81–87)

| # | What to do | What you should see | Result |
|---|---|---|---|
| 81 | Open the app | Home with the top menu (Home, Features, How it works, User guide, About, Open app) and no sidebar | ☐ |
| 82 | Click **Features** and **How it works** | The page scrolls to that part | ☐ |
| 83 | **Open app**, then click each tool in the top bar | Each opens; the active one is dark navy | ☐ |
| 84 | Click **Library** (top right) | A panel slides in with Sources and Recent chats; add a PDF there and it shows ✓ Ready | ☐ |
| 85 | Read the **User guide** tabs, including Files & limits and Reading results | Clear and correct for your machine. **Tell me any wrong or missing step** | ☐ |
| 86 | Open **About** | Models, preprocessing, evaluation and limits are listed; no invented accuracy numbers | ☐ |
| 87 | Check the text size on your screen and on your phone | Comfortable to read without zooming; tell me if not | ☐ |

If a table still looks wrong, send me the file (or a screenshot of the original table and of the Preview) and tell me which item failed.

---

## 5. Open items (known, not bugs)

- Nothing left to build ( Dataset Lab, converter, polish).
- Viewer: scanned/OCR pages show no highlight; the highlight searches short phrases from the excerpt, so on messy PDFs it can miss.
- OCR cannot read handwriting; about 1–3 s per page; cap of 120 OCR pages per file.
- On phones the page title may start just off-screen (Streamlit scrolls to the bottom on load).
- Hover-to-open sidebar is not possible in Streamlit (uses the collapse arrow).

---

## 6. How to report back

Paste any of these in the chat and I'll update this file:
- the table in section 4 with your results filled in, **or**
- a screenshot, **or**
- the last ~30 lines of the terminal where `./run.sh` is running (for any error).


### v20 additions (items 95–97)
| # | Where | What to check | Status |
|---|---|---|---|
| 95 | Home, right of the headline | Floating pages and a lavender orb appear and move slowly; moving the mouse tilts them | ☐ not tested |
| 96 | Home 3D picture | Click a page: three pages fly forward, caption "Closest passages: pages …", then it resets by itself | ☐ not tested |
| 97 | Home on your phone | The picture fits the width, no sideways scrolling; if the browser has WebGL off a short message shows instead | ☐ not tested |

Tested by me: headless Chromium (desktop 1440 px and phone 390 px), click and reset work, no page errors, no horizontal overflow; 52 automatic tests pass. Not tested: a real GPU, Firefox, Safari, a real phone.

### v21 additions (items 98–99)
| # | Where | What to check | Status |
|---|---|---|---|
| 98 | Any page, scroll down | The top bar stays fixed at the top of the window. On a phone it is one row you can swipe sideways | ☐ not tested |
| 99 | Study Library with no PDF; Export panel; upload box; chat box | Disabled buttons (Clear chat, Generate, suggestions) show dark readable text on a tinted dashed box; the chat box hint and "Limit 200MB" text are easy to read. **Tell me any text that is still too light** | ☐ not tested |

Tested by me: headless Chromium at 1440 px and 390 px: the bar stays at the top after scrolling on Home and inside the app, no sideways page scrolling, 52 automatic tests pass. Not tested: a real phone, Firefox, Safari.

### v22 additions (item 100)
| # | Where | What to check | Status |
|---|---|---|---|
| 100 | Browser tab | The tab shows only the title, with no logo/emoji before it (hard-refresh, Ctrl+Shift+R; Brave may cache the old icon, so close and reopen the tab) | ☐ not tested |

Tested by me: the page icon is now a fully transparent image; page loads with no errors. A browser cannot have *no* icon, so a blank space is the closest possible.

### v22 additions (item 100)
| # | Where | What to check | Status |
|---|---|---|---|
| 100 | Browser tab | The tab shows only the title "Personal Study Room", with no icon. A browser cannot have no icon at all, so a fully transparent one is used. The default icon may flash for a moment while the page loads; Ctrl+Shift+R after restarting clears a cached one | ☐ not tested |

Tested by me: the icon the page serves (fetched in headless Chromium) is 32x32 and fully transparent. Not tested: how Brave, Firefox or Safari draw the tab.

### v23 additions (items 101–102)
| # | Where | What to check | Status |
|---|---|---|---|
| 101 | Open the app, click Converter, then Study Library | Each page opens at the top: the page title is visible under the fixed top bar, not hidden | ☐ not tested |
| 102 | github.com/Shimu-I/personal-study-room | README shows the hero picture, the 2x2 screenshots, the diagram; the root has only code, scripts, LICENSE and README (trackers are in `docs/`) | ☐ not tested |

Tested by me: headless Chromium, pages open at scroll position 0 after switching tools; screenshots in `assets/` taken from a clean copy with no personal data and show empty states (no answers). Not tested: how GitHub renders the README tables.

### v24 additions (items 103–104)
| # | Where | What to check | Status |
|---|---|---|---|
| 103 | **Offline test.** With the model downloaded and one PDF already added: turn Wi-Fi off (or unplug the router), restart the app, add a PDF and ask a question | Everything works with no internet and no long wait when the search model loads. **Tell me what happens** | ☐ not tested |
| 104 | README and `docs/USER_MANUAL.md` on GitHub | Summary, problem (no power or Wi-Fi), features with examples and the manual read correctly; every command in the manual works | ☐ not tested |

Tested by me: the change makes the search model load from local files first and download only if it was never downloaded (the library option exists in sentence-transformers 3.0.1; my sandbox uses a stand-in model, so I could not run the real one). Not tested: a real internet outage, or battery life while running the model.

### v25 addition (item 105)
| # | Where | What to check | Status |
|---|---|---|---|
| 105 | GitHub README and `docs/PORTFOLIO.md` | Read both: every command, number and claim is true for your machine. **Tell me anything wrong or missing** (the Failure Cases table says the v4 problems were not re-tested with the real model) | ☐ not tested |

Documentation only: no code changed in v25.

### v26 addition (item 106)
| # | Where | What to check | Status |
|---|---|---|---|
| 106 | Home, 3D pages | Click a page: three pages come forward. Click empty space: everything goes back at once. Clicking another page asks again. It also goes back by itself after 6 seconds, and Esc works | ☐ not tested |

Tested by me: headless Chromium (page click, empty click, second question, 6-second timeout, no errors). Not tested: touch screens.
