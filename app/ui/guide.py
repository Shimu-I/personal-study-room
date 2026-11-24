"""
guide.py
--------
The User guide page: step-by-step help, supported formats, limits, how to read results,
and troubleshooting. Pure text, no logic. Opened from the top bar ("User guide" / "Guide").
"""

import streamlit as st


def _note(text: str, kind: str = ""):
    st.markdown(f'<div class="psr-note {kind}"><p>{text}</p></div>', unsafe_allow_html=True)


def _manual_start():
    st.markdown("### Your first five minutes")
    st.markdown("""
1. **Open the project folder** in a terminal and run the app:
""")
    st.code("cd <your-project-path>\n./run.sh", language="bash")
    st.markdown("""
2. **Check that the model server (Ollama) is running.** The app shows a small status pill next to each chat title:
   **Connected** (green) means it works. **Model missing** or **Ollama offline** means you need one of the commands below.
""")
    st.code("ollama list              # lists the models you have\n"
            "ollama serve             # starts the server if it is not running\n"
            "ollama pull qwen2.5:3b   # downloads the default model (once)", language="bash")
    st.markdown("""
3. **Open Study Library**, then press **Library** (top right) and add a PDF under **Sources**. Wait until it says **✓ Ready**.
4. **Ask a question** in the box at the bottom. Press **Enter** to send and **Shift + Enter** for a new line.
5. **Click a page citation** under the answer to see the original page.
""")
    _note("<b>First time on this computer?</b> Run <code>./setup.sh</code> once. It creates the virtual environment and installs "
          "everything. <code>bash check_setup.sh</code> then lists what is installed and what is missing, with ✓ or ✕ on each line.")


def _manual_study():
    st.markdown("### Study Library and Research Studio")
    st.markdown("""
**Add sources.** Press **Library** in the top bar, then use the upload box under **Sources** (or **Papers** in Research). PDFs up to 200 MB each. Sources belong to
the current chat, so each chat can have its own books.

**Source status.** Every file shows a symbol and a word:
- **✓ Ready**: indexed and searchable.
- **… Processing**: still being read.
- **⚠ OCR required**: a scanned PDF with no text. Press **Run OCR** (needs Tesseract, see Troubleshooting).
- **✕ Failed**: the reason is shown under the name.

**Ask well.** Short, specific questions work best: “What loss function does the paper use?” beats “Explain the paper.”
Names, numbers and rare terms are found by exact word as well as by meaning.

**Explanation mode.** *Student* is simple and short, *Professional* is precise, *Research* keeps definitions and caveats.
Change it in **Chat settings** (right panel) or in the **Export** menu on narrow screens. It applies to your next question.

**Check the answer.** The numbered page buttons under an answer open the original page with the matching words marked.
If the answer says it is not sure, believe it.

**Research Studio only.** Add several papers, then use **Ask about** to limit a question to some of them. **Build table for N paper(s)** creates a
literature-review table, one row per paper. Missing information is written as “not stated”.

**Export.** Use the **Export** panel to save an answer or the chat. **Clear chat** empties the conversation but keeps the sources.
""")


def _manual_data():
    st.markdown("### Dataset Lab")
    st.markdown("""
1. Open **Dataset Lab** and press **Library** and add files under **Datasets**: CSV, Excel, images, or a zip of images.
2. Choose the **Table** (and **Sheet** for Excel files).
3. Read the tabs in order:
   - **Overview**: rows, columns, missing cells and duplicate rows.
   - **Quality**: a list of problems found in the file, such as missing values or constant columns.
   - **Charts**: distributions, category counts, correlations, scatter plots and missing values.
   - **Machine learning**: pick the column you want to predict, then **Run quick baseline (about 10–60 s)**. It takes about 10–60 seconds.
   - **Images**: a preview of each image folder.
4. Ask the chat for advice. It only uses the facts computed from your file.
5. Use **Download dataset report (Markdown)** when you are done.
""")
    _note("The numbers are computed by software and are exact. The advice and the baseline are a starting point, not a final model.")


def _manual_converter():
    st.markdown("### Converter")
    st.markdown("""
1. Open **Converter** and add PDF or Word files.
2. Open **Options** if you want to change anything:
   - **Remove repeated headers/footers and page numbers** cleans each page.
   - **Mark page breaks** adds a comment like `<!-- page 3 -->`.
   - **Include pictures** saves images next to the .md file.
   - **Read scanned pages with OCR** for PDFs that are pictures of text.
   - **Find tables that have no lines** looks for tables that are only aligned columns.
   - **Table style**: *Auto* uses plain Markdown tables and switches to HTML only when cells are merged. *Markdown only* never uses HTML.
     *HTML always* keeps every table as HTML.
3. Press **Convert**. Each result shows a preview, the raw Markdown, and (for PDFs) a **Compare with original** tab.
4. **Download .md**, or **.zip** when pictures are included. **Download all** packs every result.
""")
    _note("Always glance at the Compare tab for tables. A table that continues over a page break is joined and shown where it starts.")


def _manual_practice():
    st.markdown("### Practice (flashcards)")
    st.markdown("""
1. Open **Practice**, press **Library** and add a PDF under **Sources**.
2. **Make cards**: choose the source, optionally type a topic, choose how many cards, press **Create cards**.
   Expect 10–30 seconds per card on a normal laptop.
3. **Review**: read the question, press **Show answer**, then grade yourself.
   - **Again**: you will see it again today.
   - **Good**: it moves to the next box.
   - **Easy**: it jumps two boxes ahead.
   Boxes wait 1, 3, 7, 14 and 30 days.
4. **My cards**: read, edit, delete, or **Export for Anki**.

Cards belong to you, not to a chat, so deleting a chat keeps them.
""")
    _note("Skim each new card. If a question is unclear or the answer is wrong, edit or delete it.", "warn")


def _manual_activity():
    st.markdown("### Activity, goals and backup")
    st.markdown("""
**What is recorded.** Which section you used, the questions you asked, files you added or converted, and exports.
It is one text file on your computer: `activity/events.jsonl`.

**How time is counted.** A gap of up to 5 minutes between two clicks counts as study time. A longer gap is a break.
Time on the Activity page itself is not counted. Use the **focus timer** when you want exact time.

**Today.** Set a daily goal in minutes under **Settings**. A day counts for your streak when you were active at least 5 minutes.

**Model and speed.** Pick any Ollama model you have installed. **Run speed test** shows seconds to the first word and words per second.
Run it twice, because the first run includes loading the model.

**Backup.** **Prepare backup** builds one zip with your sources, datasets, search index, chats, cards, converter results and activity log.
To restore: stop the app, then run this in the project folder:
""")
    st.code("unzip -o <your-backup-file>.zip", language="bash")
    st.markdown("""
**Privacy switches.** Turn recording off, stop saving question and file text, or **Clear activity log** at any time.
""")


def _manual_settings():
    st.markdown("### Settings and privacy")
    st.markdown("""
**Where things are stored** (all inside your project folder):

| Folder | What is in it |
|---|---|
| `documents/` | your PDFs, datasets, Markdown results and flashcards |
| `database/` | the search index |
| `chat_history/` | your conversations |
| `activity/` | the activity log and its settings |
| `exports/` | files you exported (not part of the backup) |

**Change the model.** Use the picker on the Activity page, or set `DEFAULT_MODEL` in `app/config.py`.
Bigger models answer better but are slower on a CPU.

**Search mode.** Exact-word search is on by default. Set `HYBRID_RETRIEVAL = False` in `app/config.py` to use meaning search only.

**Password (optional).** Set it before starting the app:
""")
    st.code('export PSR_PASSWORD="a-long-password-you-will-remember"\n./run.sh', language="bash")
    st.markdown("""
After 5 wrong tries the screen locks for 60 seconds. This keeps casual visitors out on a home network.
It is not a replacement for HTTPS if you put the app on the internet.

**Move the app to another computer.** Copy the whole project folder. If the virtual environment (`.venv`) was created on a different
computer or path, delete `.venv` and run `./setup.sh` again.

**Tests.** `pip install -r requirements-dev.txt`, then `./run_tests.sh`.
""")


def _manual_help():
    st.markdown("### Troubleshooting")
    items = [
        ("The status pill says “Ollama offline”",
         "Start it with `ollama serve` in another terminal (or `sudo systemctl start ollama`). Check the model exists with `ollama list`. "
         "If it is missing: `ollama pull qwen2.5:3b`."),
        ("Answers are very slow",
         "A CPU-only laptop makes about 2–6 words per second with the 3B model. Close other heavy programs, ask shorter questions, "
         "and run the speed test on the Activity page. A smaller model is faster but less accurate."),
        ("A PDF says “OCR required”",
         "The PDF is scanned. Install Tesseract once with `sudo apt install tesseract-ocr`, restart the app, then press **Run OCR**. "
         "Printed text works best. Handwriting does not."),
        ("A PDF says “Failed”",
         "Read the reason under its name. Common causes: a password-protected PDF, a damaged file, or a file that is not really a PDF. "
         "Remove it from **Manage** and add it again."),
        ("I changed a file but the app did not change",
         "File watching is turned off to keep things quiet. Stop the app with Ctrl + C, run `./run.sh` again, then refresh the browser tab."),
        ("The page does not open or the port is busy",
         "Another copy is probably running. Stop it with Ctrl + C, or start this one on another port: `streamlit run app.py --server.port 8502`."),
        ("The text is too small or too large",
         "Use your browser zoom: Ctrl + Plus makes everything larger, Ctrl + Minus smaller, Ctrl + 0 resets."),
        ("A converted table looks wrong",
         "Open the **Compare with original** tab. Try the other **Table style**, or turn **Find tables that have no lines** off if the app saw a table that is not one."),
        ("I forgot my password",
         "Stop the app, start it again without `PSR_PASSWORD` set (or with a new one). Your files are unchanged."),
    ]
    for title, body in items:
        with st.expander(title):
            st.markdown(body)




def _manual_formats():
    st.markdown("### Supported files and limits")
    st.markdown("""
| Where | What you can add | Limits |
|---|---|---|
| Study Library, Research, Practice | **PDF** | 200 MB per file. Scanned pages need OCR; at most 120 pages are OCR'd per file |
| Datasets | **CSV, TSV, Excel (.xlsx)**, images (**PNG, JPG, BMP, GIF, WebP**), or a **zip** of images | Tables are cut at 200,000 rows (the app tells you) |
| Converter | **PDF** and **Word (.docx)** | Old `.doc` files: save as `.docx` first |

**Not supported:** handwriting, password-protected PDFs, and PDFs that are damaged.
**Needs internet once:** the first PDF downloads the embedding model (about 130 MB). After that everything works offline.
""")
    _note("Everything is stored in your project folder. Nothing is uploaded to the internet.", "ok")


def _manual_results():
    st.markdown("### Reading the results")
    st.markdown("""
**An answer has two parts:** the text, and the **page buttons** below it. The pages are the evidence. Open one and check that the
original page really says what the answer says.

**Good questions** (specific, one thing at a time):
- “What loss function does the paper use?”
- “Which dataset was used for evaluation, and how big is it?”
- “Explain the second-to-last paragraph on page 12 in simple words.”

**Weak questions** (too broad for a small model):
- “Explain everything in this book.”
- “Is this paper good?”

**If the answer says “not stated” or “I am not sure”**, believe it. The model is told not to guess.
**If the answer looks wrong**, open the cited page, then ask again with a more specific question or switch **Explanation mode**.

**Dataset Lab:** the numbers (rows, missing values, correlations) are exact. The model tips are rules of thumb.
In the baseline, compare the score with the **dummy** score: a model that does not beat the dummy has learned nothing useful.

**Practice:** a card is only as good as the passage it came from. Check the page shown on the card.
""")
    _note("A small model on a laptop is helpful, not perfect. The cited page is always the final judge.", "warn")


MANUAL_TABS = [
    ("Start here", _manual_start),
    ("Study & Research", _manual_study),
    ("Datasets", _manual_data),
    ("Converter", _manual_converter),
    ("Practice", _manual_practice),
    ("Activity & backup", _manual_activity),
    ("Files & limits", _manual_formats),
    ("Reading results", _manual_results),
    ("Settings & privacy", _manual_settings),
    ("Troubleshooting", _manual_help),
]


def render_guide_body():
    tabs = st.tabs([name for name, _ in MANUAL_TABS])
    for tab, (_name, render) in zip(tabs, MANUAL_TABS):
        with tab:
            render()
