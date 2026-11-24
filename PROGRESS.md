# 📊 PROGRESS — Personal Study Room

**Last updated:** 2026-11-24 · **Current build:** v20 · Phase 15 · **Zip to use:** `personal-study-room-v20-full.zip` (full project)

This is the one-page dashboard. Details live in `RUN_LOG.md` (what to run)
and `TESTING_STATUS.md` (every test). Tick the boxes yourself.

---

## 1. How far are we?

**Phases built: 15 of 15 (Phases 1–15, counting 3.5–3.9 as part of Phase 3). Tested by you: 3 of 15.**

`[████████████████████]  100 % built`

| Phase | What | Built | Tested by you |
|---|---|---|---|
| 1 | Skeleton, chat UI, local history | ✅ | ✅ |
| 2 | Ollama chat + streaming | ✅ | ✅ |
| 3 | Study Library: PDF → embeddings → RAG | ✅ | ✅ (v3–v4 only) |
| 3.5–3.9 | Answer fixes, speed, dark UI, OCR (v5–v8) | ✅ | ⏳ not yet |
| 4 | Clickable citations + PDF page viewer (v9) | ✅ | ⏳ not yet |
| 5 | Research Studio (multi-paper RAG) (v10) | ✅ | ⏳ not yet |
| 6 | Literature-review table + Excel / Markdown export (v11) | ✅ | ⏳ not yet |
| 7 | Dataset Lab (CSV/XLSX/images/ZIP, ML tips) (v12) | ✅ | ⏳ not yet |
| 8 | PDF/DOCX → Markdown converter (v13) | ✅ | ⏳ not yet |
| 9 | Final polish (v14) | ✅ | ⏳ not yet |
| 10 | Activity dashboard + Converter table-layout fixes (v15) | ✅ | ⏳ not yet |
| 11 | Practice flashcards, hybrid search, goals/streak/timer, speed test + model picker, Converter compare, backup, password option, tests (v16) | ✅ | ⏳ not yet |
| 12 | Home / Features / Manual pages (no sidebar), new colour theme, larger text (v17) | ✅ | ⏳ not yet |
| 13 | Top navigation everywhere, Library panel, scrolling Home, User guide, About with technical info (v18) | ✅ | ⏳ not yet |
| 14 | Documentation section (15 parts, search, diagrams), LICENSE, README/portfolio fixes, phone fixes (v19) | ✅ | ⏳ not yet |
| 15 | Interactive 3D Home picture (three.js, offline), folder-structure check, README tree, test counts (v20) | ✅ | ⏳ not yet |

---

## 2. Test counters

| Counter | Number |
|---|---|
| ✅ Checks passed by **you** (real machine) | **4** |
| ❌ Problems **you** found (all fixed in code, not re-tested by you) | **3** |
| ✅ Checks passed by **me** (sandbox, fake Ollama) | **85** (+ **52** automatic tests inside the project) |
| ☐ **Items left for you to test (v20 checklist)** | **97** |
| ☐ One-time setup steps pending (see `RUN_LOG.md`) | **6** |

**Your remaining work in total: 6 setup steps + 97 tests.** The tests take
roughly 110–150 minutes once the app is running.

---

## 3. What you still need to do (in order)

1. ☐ `sudo apt install tesseract-ocr`
2. ☐ Use the v20 full zip (commands in `RUN_LOG.md`)
3. ☐ Restart the app, hard-refresh (Ctrl+Shift+R); check the footer says `Version v20 · Phase 15`
4. ☐ Re-upload your PDFs in the chat you want; press **Run OCR** on scanned ones
5. ☐ Work through the 97-item checklist in `TESTING_STATUS.md` §4
6. ☐ Tell me results (screenshots / "item 7 failed") so I can fix before Phase 5

---

## 4. Known not-verified-yet (biggest risks)

- Real `qwen2.5:3b` **speed** and **answer quality** (earlier ones were bad; fixed in theory only)
- Real BGE retrieval quality
- Highlight accuracy on your own PDFs; very large PDFs; non-English OCR

## 5. History of zips

v1 ✅ ran · v2 ✅ ran · v3 ✅ ran · v4 ✅ applied · v5–v19 ⏳ superseded by v20 · **v20 = full project zip (adds the interactive 3D Home picture), use this one**
