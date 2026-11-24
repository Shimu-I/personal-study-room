"""
ingest.py
---------
Orchestrates the full pipeline for adding a new book to a chat's
private source list: save the uploaded PDF permanently (namespaced by
chat, so the same filename in two chats never collides), extract its
text, chunk it, embed the chunks, and store everything in ChromaDB
tagged with that chat_id.
"""

import os

from app.parser.ocr import tesseract_available
from app.parser.pdf_parser import extract_pdf_pages
from app.rag.chunker import chunk_pages
from app.rag.embeddings import embed_passages
from app.rag.vector_store import add_chunks, is_book_ingested

BOOKS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "documents",
    "books",
)


def save_uploaded_pdf(uploaded_file, chat_id: str) -> str:
    """
    Saves a Streamlit UploadedFile to documents/books/<chat_id>/ — the
    chat_id namespace means the same filename uploaded into two
    different chats never overwrites the other's copy.
    """
    chat_books_dir = os.path.join(BOOKS_DIR, chat_id)
    os.makedirs(chat_books_dir, exist_ok=True)
    dest_path = os.path.join(chat_books_dir, uploaded_file.name)
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return dest_path


def ingest_path(file_path: str, book_name: str, chat_id: str, progress=None) -> dict:
    """
    Core pipeline for a PDF that is already saved on disk: extract text
    (OCR for scanned pages when Tesseract is installed), chunk, embed,
    store in ChromaDB under this chat.

    Returns {"book", "skipped": False, "pages", "chunks", "ocr_pages",
             "ocr_available"} and, when nothing readable was found,
    additionally "no_text_found": True.
    """
    ocr_available = tesseract_available()
    pages = extract_pdf_pages(file_path, ocr=ocr_available, progress=progress)
    chunks = chunk_pages(pages)
    ocr_pages = sum(1 for p in pages if p.get("ocr"))

    summary = {
        "book": book_name,
        "skipped": False,
        "pages": len(pages),
        "chunks": len(chunks),
        "ocr_pages": ocr_pages,
        "ocr_available": ocr_available,
    }
    if not chunks:
        summary["no_text_found"] = True  # scanned and OCR missing, or OCR found nothing
        return summary

    texts = [c["text"] for c in chunks]
    embeddings = embed_passages(texts)
    add_chunks(book_name, chunks, embeddings, chat_id)
    return summary


def ingest_pdf(uploaded_file, chat_id: str, force: bool = False, progress=None) -> dict:
    """
    Runs the full pipeline for one uploaded PDF, scoped to one chat.

    Parameters:
        uploaded_file: a Streamlit UploadedFile object
        chat_id: which chat this source belongs to (its own private library)
        force (bool): re-ingest even if this name was already ingested here
        progress: optional function(done_pages, total_pages, used_ocr)

    Returns a summary dict (see ingest_path), or
    {"book": "...", "skipped": True} if it was already ingested.
    """
    book_name = uploaded_file.name

    if not force and is_book_ingested(book_name, chat_id):
        return {"book": book_name, "skipped": True}

    file_path = save_uploaded_pdf(uploaded_file, chat_id)
    return ingest_path(file_path, book_name, chat_id, progress)


def reingest_saved(book_name: str, chat_id: str, progress=None) -> dict:
    """
    Re-runs the pipeline on a file already saved for this chat — used by
    the "Run OCR" button for PDFs that were uploaded before OCR was
    installed (no need to upload them again).
    """
    file_path = os.path.join(BOOKS_DIR, chat_id, os.path.basename(book_name))
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Saved file for '{book_name}' not found.")
    return ingest_path(file_path, book_name, chat_id, progress)


def list_saved_files(chat_id: str) -> list:
    """
    Names of the PDFs saved on disk for this chat. A file that is saved
    but has NO chunks in the index is a scanned/image-only PDF (nothing
    could be extracted) — the sidebar shows it as "OCR required".
    """
    chat_books_dir = os.path.join(BOOKS_DIR, chat_id)
    if not os.path.isdir(chat_books_dir):
        return []
    return sorted(
        name for name in os.listdir(chat_books_dir)
        if os.path.isfile(os.path.join(chat_books_dir, name))
    )


def remove_source(book_name: str, chat_id: str):
    """Deletes one source completely: its index chunks AND its saved PDF."""
    from app.rag.vector_store import delete_source

    delete_source(book_name, chat_id)
    path = os.path.join(BOOKS_DIR, chat_id, os.path.basename(book_name))
    if os.path.isfile(path):
        os.remove(path)
