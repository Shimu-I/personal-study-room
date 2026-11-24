"""
about.py
--------
The About page: the project in plain words, then the technical details kept apart from the
everyday screens (how answers are made, models, files, evaluation, limits).
Numbers come from app/config.py so this page never disagrees with the app.
"""

import streamlit as st

from app import config
from app.rag.chunker import CHUNK_SIZE_WORDS
from app.rag.embeddings import EMBEDDING_MODEL_NAME


def render_about_body():
    st.markdown("""
### The project
**Problem.** Cloud AI study tools need your private books uploaded, re-read whole documents on every question, and cost money.
**Solution.** Personal Study Room is a local-first study workspace. It reads your files once on your own computer, finds the few passages
that matter for each question, and lets a small free model answer from them with page citations.
**Purpose.** Help students and researchers study, compare papers, explore datasets and convert documents without a paid service or a GPU.
""")

    st.markdown("### How an answer is made")
    st.markdown(f"""
1. **Read:** text is taken from the PDF (pages with no text are read with OCR).
2. **Split:** the text is cut into chunks of about {CHUNK_SIZE_WORDS} words. Each chunk remembers its page.
3. **Index:** each chunk becomes a vector with `{EMBEDDING_MODEL_NAME}` and is stored in a local ChromaDB database (once per file).
4. **Retrieve:** for a question, the best chunks are found by *meaning* and by *exact words*, and the two rankings are merged
   (reciprocal rank fusion). {config.TOP_K_CHUNKS} excerpts are used in Study Library and {config.RESEARCH_TOP_K} in Research Studio.
5. **Answer:** the excerpts and your question go to the local model, `{config.DEFAULT_MODEL}`, through Ollama
   (context {config.NUM_CTX} tokens, answers up to {config.MAX_ANSWER_TOKENS} tokens).
6. **Cite:** the answer lists the pages used. A click opens the original page with the matching words marked.
""")

    st.markdown("### Models and tools")
    st.markdown(f"""
| Part | What is used | Notes |
|---|---|---|
| Answer model | `{config.DEFAULT_MODEL}` via Ollama | Can be changed on the Activity page |
| Embeddings | `{EMBEDDING_MODEL_NAME}` | Downloaded once (about 130 MB) |
| Search | ChromaDB + exact-word search | Exact-word search can be turned off (`HYBRID_RETRIEVAL`) |
| PDF reading | PyMuPDF | OCR with Tesseract (optional) |
| Word, Excel | python-docx, openpyxl | |
| Data and charts | pandas, Plotly, scikit-learn | Quick baseline model in Dataset Lab |
| Interface | Streamlit | |
""")

    st.markdown("### Data and preprocessing")
    st.markdown(f"""
- **No dataset is bundled.** The app only works on files you add. Nothing is trained on your data.
- **PDF preprocessing:** text extraction per page, OCR for pages with fewer than {config.OCR_MIN_CHARS} characters, chunking with page tracking.
- **Converter preprocessing:** repeated headers, footers and page numbers are removed; wrapped lines are joined; headings are guessed from font sizes;
  tables are rebuilt as a grid so merged cells keep their layout.
- **Dataset Lab preprocessing:** type detection per column, missing-value and duplicate checks; tables are cut at 200,000 rows.
""")

    st.markdown("### Evaluation")
    st.markdown("""
There is **no accuracy benchmark yet**, and this page will not claim one. What exists today:

- **Automated tests** (`./run_tests.sh`) check the logic: search, flashcards, activity maths, the converter, and that every screen opens.
- **A speed test** on the Activity page measures seconds to the first word and words per second on *your* computer.
- **Answer quality** depends on the model and your documents. The cited pages are how you measure it yourself.
""")

    st.markdown("### Known limitations")
    st.markdown("""
- A 3B model on a CPU can misread, miss details or write a weak flashcard. Always check the cited page.
- OCR reads printed text only. Handwriting and very blurry scans do not work.
- PDF layout is guessed. Two-column papers, formulas and complicated tables may need cleaning.
- Time on the Activity page is an estimate from your clicks.
- The optional password screen keeps casual visitors out. It is not a replacement for HTTPS on the internet.
""")

    st.markdown("### Project")
    from app.ui.site import go
    if st.button("Read the full documentation", key="about_docs"):
        go("docs")
    lines = [f"Version **{config.APP_VERSION}**"]
    if config.AUTHOR_NAME:
        lines.append(f"Built by **{config.AUTHOR_NAME}**")
    if config.GITHUB_URL:
        lines.append(f"[GitHub repository]({config.GITHUB_URL})")
    else:
        lines.append("Add your repository link in `app/config.py` (`GITHUB_URL`) and it will appear here and in the footer.")
    st.markdown("  \n".join(lines))
