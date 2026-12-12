# Offline RAG study assistant with page-level citations

**Primary Category:** AI Engineering | **Secondary:** NLP & LLM, Software Engineering
**Nature:** Personal Project | **Status:** In Progress (real-model evaluation pending)

## Tech Stack & Demo
- **Language:** Python
- **ML / AI:** Ollama (qwen2.5:3b), BGE-small-en-v1.5, scikit-learn
- **Data & Storage:** ChromaDB, PyMuPDF, Tesseract OCR
- **Deployment & Tooling:** Streamlit, pytest, local only
- **Demo:** ![Home page](../assets/home.png)

## 01. Overview
Built an offline retrieval-augmented study assistant that answers questions from a student's own PDFs, with page citations, on a CPU-only laptop.

## 02. Problem
Cloud AI study tools stop working without internet, require uploading private notes, and charge fees. Study stops during Wi-Fi or power outages.

## 03. Solution
Files are chunked, embedded and stored locally. Each question runs hybrid search, and a small local model answers from the top excerpts. Citations open the original page with matching text marked.

## 04. My Contribution
- Built the pipeline, interface and six study tools, with Claude as coding assistant
- Wrote 52 automated tests; checked layouts in a headless browser

## 05. Technical Decisions
- Chose local Ollama over cloud APIs because it must work offline and keep files private.
- Chose hybrid search over meaning-only search so exact names and numbers are found.
- Chose 450-word chunks with overlap to keep passages whole inside a 4096-token context.

## 06. Data & Evaluation
Input is the user's own PDFs; no training dataset. Checked with 52 unit and screen tests plus browser checks using a stand-in model. No answer-quality benchmark or baseline yet.

## 07. Results
- 52 automated tests pass
- No horizontal overflow at 1440, 900 and 390 px widths
- Answer quality and speed: not measured yet

## 08. Challenges & Limitations
- Early answers ignored the PDF and ran slowly; fixed by placing excerpts beside the question and trimming history.
- A 3B model on a CPU can miss details; the cited page must be checked.

## 09. Links
- GitHub: https://github.com/Shimu-I/personal-study-room
- Documentation: https://github.com/Shimu-I/personal-study-room/tree/main/docs
