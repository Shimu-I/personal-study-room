# User Manual: Personal Study Room

Study from your own PDFs with no internet. This manual covers set-up, daily use, every tool, and fixes for common problems. The same help is inside the app under **User guide**.

**Contents:** [1. Before you need it](#1-before-you-need-it-do-this-once-with-internet) · [2. Start the app](#2-start-the-app) · [3. Your first question](#3-your-first-question) · [4. Study Library and Research Studio](#4-study-library-and-research-studio) · [5. Practice (flashcards)](#5-practice-flashcards) · [6. Converter](#6-converter) · [7. Dataset Lab](#7-dataset-lab) · [8. Activity and backup](#8-activity-goals-and-backup) · [9. Files and limits](#9-files-and-limits) · [10. Reading the results](#10-reading-the-results) · [11. Settings and privacy](#11-settings-and-privacy) · [12. Troubleshooting](#12-troubleshooting)

---

## 1. Before you need it (do this once, with internet)

The app works offline only after these downloads are done. Do them while you still have Wi-Fi.

```bash
curl -fsSL https://ollama.com/install.sh | sh     # install Ollama (the local AI runner)
ollama pull qwen2.5:3b                            # the model, about 2 GB
sudo apt install tesseract-ocr                    # optional: reads scanned pages
git clone https://github.com/Shimu-I/personal-study-room.git
cd personal-study-room
./setup.sh                                        # creates .venv and installs packages
```

Then start the app once and add any PDF. This downloads the search model (about 130 MB) and saves it on your computer.

**Offline checklist**
- ☐ `ollama list` shows `qwen2.5:3b`
- ☐ You added one PDF once and it reached **✓ Ready** (this downloads the search model)
- ☐ Your laptop is charged, and the charger is packed

If all three are ticked, everything after this works without Wi-Fi. Cloud AI tools stop working at that point; this one does not. The offline setup is designed from the code (the app only talks to Ollama on your own computer), but it has **not yet been tested during a real power or Wi-Fi outage**. Test it once by turning Wi-Fi off before you need it.

> A power cut stops a desktop PC. A laptop on battery keeps going. Running the model uses a lot of CPU, so battery life is shorter than normal use.

## 2. Start the app

```bash
cd <your-project-path>
source .venv/bin/activate
ollama serve            # only if Ollama is not already running
./run.sh                # opens http://localhost:8501
```

The status pill next to each chat title tells you if it works: **Connected** (green) is good. **Ollama offline** or **Model missing** means run `ollama serve` or `ollama pull qwen2.5:3b`.

## 3. Your first question

1. Open **Study Library** (top bar).
2. Press **Library** (top right) and add a PDF under **Sources**. Wait for **✓ Ready**.
3. Type a question at the bottom. **Enter** sends, **Shift + Enter** adds a new line.
4. Read the answer. Click a **page button** under it to see the original page with the matching words marked.

*Example:* add your biology notes, then ask "What are the stages of mitosis?" The answer lists the stages and cites, for example, pages 14 and 15.

## 4. Study Library and Research Studio

- **Sources belong to the current chat.** Each chat can have its own books. PDFs up to 200 MB.
- **Status symbols:** ✓ Ready · … Processing · ⚠ OCR required (scanned PDF; press **Run OCR**) · ✕ Failed (the reason is shown).
- **Explanation mode** (Chat settings): *Student* is short and simple, *Professional* is precise, *Research* keeps definitions and caveats.
- **Export** the chat as Markdown, Word, PDF or Excel from the Export panel. **Clear chat** empties the chat but keeps the sources.
- **Research Studio:** add several papers, use **Ask about** to limit a question to some of them, and press **Build table** for a literature-review table (one row per paper, "not stated" when a detail is missing). Export it to Excel or Markdown.

*Example:* in Research Studio, add two papers and ask "Compare the methods of these papers." The answer names each paper.

## 5. Practice (flashcards)

1. Open **Practice**, add a PDF under **Sources**.
2. **Make cards:** pick a source, optionally a topic, how many cards (expect 10 to 30 seconds per card), then **Create cards**.
3. **Review:** read the question, press **Show answer**, then grade yourself: **Again** (see it today), **Good** (next box), **Easy** (skip a box). Boxes wait 1, 3, 7, 14 and 30 days.
4. **My cards:** edit, delete, or **Export for Anki**.

Skim each new card: a small model writes them, so a few may be unclear or wrong.

## 6. Converter

Turn PDF and Word files into Markdown (headings, bold, lists, tables, links, pictures).

1. Open **Converter** and add PDF or `.docx` files.
2. Open **Options** if needed: remove repeated headers and page numbers, mark page breaks, include pictures, read scanned pages with OCR, find tables without lines, choose the table style.
3. Press **Convert**. Check the **Preview**, the raw **Markdown**, and (for PDFs) **Compare with original**.
4. **Download .md** (or **.zip** when pictures are included), or **Download all**.

## 7. Dataset Lab

1. Open **Dataset Lab**, press **Library**, add CSV, Excel, images or a ZIP of images.
2. Read the tabs in order: **Overview** (rows, columns, missing cells), **Quality** (problems found), **Charts**, **Machine learning** (pick the column to predict, then **Run quick baseline**, about 10 to 60 seconds), **Images**.
3. Ask the chat for advice. It uses only facts computed from your file.
4. **Download dataset report (Markdown)** when done.

The numbers are exact. The advice and baseline are a starting point, not a final model.

## 8. Activity, goals and backup

- **Activity** shows estimated study time (a gap of up to 5 minutes between clicks counts as study), streaks, a daily goal, and a focus timer (exact time).
- **Model and speed:** pick any installed Ollama model and press **Run speed test**.
- **Backup:** **Prepare backup**, then **Download backup**. To restore, stop the app and run `unzip -o <backup>.zip` in the project folder.
- **Privacy switches:** stop recording, stop saving question text, or **Clear activity log**.

## 9. Files and limits

| Where | What you can add | Limits |
|---|---|---|
| Study Library, Research, Practice | PDF | 200 MB per file; OCR on at most 120 pages per file |
| Datasets | CSV, TSV, Excel (.xlsx), images, ZIP of images | 200,000 rows |
| Converter | PDF, Word (.docx) | Save old `.doc` as `.docx` first |

Not supported: handwriting, password-protected PDFs, damaged PDFs.

## 10. Reading the results

- An answer has **text** and **page buttons**. The pages are the evidence: open one and check it says what the answer says.
- **Good questions** are specific: "What loss function does the paper use?" **Weak questions** are broad: "Explain everything in this book."
- If the answer says "not stated" or "I am not sure", believe it.
- A small model on a laptop is helpful, not perfect. The cited page is the final judge.

## 11. Settings and privacy

Everything is stored in your project folder and nothing is uploaded:

| Folder | Contents |
|---|---|
| `documents/` | your PDFs, datasets, Markdown results, flashcards |
| `database/` | the search index |
| `chat_history/` | your conversations |
| `activity/` | the activity log and its settings |

- **Change the model:** Activity page, or `DEFAULT_MODEL` in `app/config.py`. Bigger models answer better but are slower.
- **Password (optional):** `export PSR_PASSWORD="a-long-password"` then `./run.sh`. This only keeps casual visitors out; there is no login for internet use.
- **Move to another computer:** copy the project folder; if `.venv` was made elsewhere, delete it and run `./setup.sh` again.

## 12. Troubleshooting

| Problem | Fix |
|---|---|
| "Ollama offline" | `ollama serve` in another terminal, or `sudo systemctl start ollama`. Check `ollama list`. |
| Model missing | `ollama pull qwen2.5:3b` (needs internet once). |
| Answers are slow | A CPU laptop makes roughly 2 to 6 words per second with the 3B model. Close other programs, ask shorter questions, run the speed test. |
| "OCR required" | `sudo apt install tesseract-ocr`, restart the app, press **Run OCR**. Printed text only. |
| A PDF says "Failed" | Read the reason under its name: often a password-protected or damaged file. |
| First PDF fails with no internet | The search model was never downloaded. Connect once, add a PDF, then go offline. |
| Changed a file, nothing changed | Stop the app (Ctrl + C), run `./run.sh`, refresh the browser. |
| Port busy | `streamlit run app.py --server.port 8502` |
| Text too small or large | Browser zoom: Ctrl + Plus, Ctrl + Minus, Ctrl + 0. |
