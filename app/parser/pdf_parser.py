"""
pdf_parser.py
-------------
Extracts text from a PDF, page by page, using PyMuPDF. Also does a
lightweight "chapter" detection pass so citations can say something
better than just a page number.

Chapter detection heuristic: we scan each page's text for a line that
looks like "Chapter 4" / "CHAPTER IV" / "Ch. 4" at the start of a line.
This won't be perfect for every book's formatting, but it's a reasonable
best-effort for Phase 3. Books with no detectable chapter headings will
just show "Unknown chapter" in citations, which is still honest.
"""

import re
import pymupdf

from app.config import OCR_MIN_CHARS, MAX_OCR_PAGES
from app.parser.ocr import ocr_page


# Matches lines like: "Chapter 4", "CHAPTER 4:", "Ch. 4", "Chapter IV"
CHAPTER_PATTERN = re.compile(
    r"^\s*(chapter|ch\.)\s+([0-9]+|[ivxlcdm]+)\b.*",
    re.IGNORECASE,
)


def _detect_chapter_heading(page_text: str) -> str | None:
    """Looks at the first few lines of a page for a chapter heading."""
    lines = page_text.splitlines()[:6]  # headings are usually near the top
    for line in lines:
        line = line.strip()
        if CHAPTER_PATTERN.match(line):
            # Trim to a reasonable length in case the whole paragraph
            # got matched (some PDFs don't put headings on their own line)
            return line[:80]
    return None


def extract_pdf_pages(file_path: str, ocr: bool = False, progress=None) -> list:
    """
    Extracts text from every page of a PDF.

    Parameters:
        ocr: if True, pages that have (almost) no text layer — scanned
             pages — are read with OCR (see app/parser/ocr.py). Pages that
             already have text are never OCR'd, so normal PDFs are as fast
             as before.
        progress: optional function(done_pages, total_pages, used_ocr)
                  called after every page, so the UI can show progress.

    Returns:
        list of dicts, one per page:
        {
            "page_number": int (1-indexed, matches what a human would see),
            "text": str,
            "chapter": str or None,
            "ocr": bool  (True if this page's text came from OCR),
        }
    """
    pages = []
    current_chapter = None
    ocr_done = 0

    with pymupdf.open(file_path) as doc:
        total = len(doc)
        for i, page in enumerate(doc):
            text = page.get_text("text")
            used_ocr = False

            if ocr and len(text.strip()) < OCR_MIN_CHARS and ocr_done < MAX_OCR_PAGES:
                text = ocr_page(page)
                used_ocr = True
                ocr_done += 1

            detected = _detect_chapter_heading(text)
            if detected:
                current_chapter = detected

            pages.append(
                {
                    "page_number": i + 1,
                    "text": text,
                    "chapter": current_chapter,
                    "ocr": used_ocr,
                }
            )
            if progress:
                progress(i + 1, total, used_ocr)

    return pages
