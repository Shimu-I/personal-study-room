# Personal Study Room

## 1. Project Summary

A free, local study app that answers questions from the user's own PDFs and cites the pages it used. It runs on a normal CPU-only computer with no internet needed after set-up, so studying can continue during a Wi-Fi or power outage (on battery). No document leaves the machine.

## 2. Problem Statement

Most AI study tools stop working without internet, need private books and notes uploaded to a website, and often charge a monthly fee. When the Wi-Fi or power is out, studying with them stops. AI answers are also hard to trust without a source to check.

## 3. Solution

The app reads each file once and stores it in a local search index (ChromaDB). For each question it finds the most relevant passages and sends only those to a small local model (`qwen2.5:3b` via Ollama). The answer cites file and page, and clicking a citation opens the original page with the text marked.

## 4. Key Features

- Study Library: PDF question answering with page citations and a page viewer
- OCR for scanned PDFs (printed text)
- Research Studio: multi-paper questions and a literature-review table
- Dataset Lab: data checks, charts, rule-based ML advice and a quick baseline
- Converter: PDF and Word to Markdown
- Practice: flashcards with spaced review
- Activity dashboard, backup, optional password
- Chat export to Markdown, Word, PDF and Excel
- 52 automated tests

## 5. Technology Stack

- Python, Streamlit, Plotly, three.js
- Ollama (`qwen2.5:3b`), BGE-small embeddings, ChromaDB
- PyMuPDF, python-docx, openpyxl, Tesseract OCR
- pandas, scikit-learn, pytest

## 6. Limitations

- Answer quality and speed are **not measured**; the 3B model can be wrong, so citations must be checked.
- Offline use is designed in but not yet tested during a real outage.
- Tested with a fake model in a sandbox; not yet verified on other devices and browsers.
- OCR reads printed text only.
- English-oriented embeddings; single local user.

## 7. Future Work

Proposed, not implemented:

- Measure answer quality and speed on real documents
- Add multilingual support
- Improve table handling in the Converter
- Package for easier installation

## 8. Project Outcome

A working, tested local study app with six tools that lets a student question their own documents privately and for free. Its real-world answer quality still needs to be measured.
