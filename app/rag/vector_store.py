"""
vector_store.py
----------------
Wraps ChromaDB — our local, persistent vector database — for the Study
Library module.

IMPORTANT (Phase 3.6): sources are now scoped PER CHAT, like NotebookLM
notebooks — each chat has its own private set of uploaded books. This
is a deliberate design change from earlier Phase 3, which had one
shared library across every chat. Every chunk is tagged with the
chat_id it belongs to, and every read (list/query) filters by it, so
chats never see each other's sources.

Research Studio and Dataset Lab will get their own collections under
database/research and database/datasets in later phases.
"""

import os
import chromadb
from chromadb.config import Settings

PERSIST_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "database",
    "study",
)
COLLECTION_NAME = "study_library"


def _get_collection():
    os.makedirs(PERSIST_DIR, exist_ok=True)
    client = chromadb.PersistentClient(
        path=PERSIST_DIR,
        settings=Settings(anonymized_telemetry=False),  # keep it fully local & quiet
    )
    return client.get_or_create_collection(COLLECTION_NAME)


def add_chunks(book_name: str, chunks: list, embeddings: list, chat_id: str):
    """
    Stores one chat's book chunks + their embeddings permanently.
    IDs include chat_id so the same book uploaded into two different
    chats never collides — each chat's copy is independent.
    Uses `upsert` so re-uploading the same book into the SAME chat
    overwrites its old chunks instead of erroring on duplicate IDs.
    """
    collection = _get_collection()

    ids = [f"{chat_id}::{book_name}::chunk::{i}" for i in range(len(chunks))]
    documents = [c["text"] for c in chunks]
    metadatas = [
        {
            "chat_id": chat_id,
            "book": book_name,
            "chapter": c["chapter"] or "Unknown chapter",
            "page_start": c["page_start"],
            "page_end": c["page_end"],
        }
        for c in chunks
    ]

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )


def _where(chat_id: str, books=None) -> dict:
    """Filter: this chat, and optionally only the named books/papers."""
    if not books:
        return {"chat_id": chat_id}
    if len(books) == 1:
        return {"$and": [{"chat_id": chat_id}, {"book": books[0]}]}
    return {"$and": [{"chat_id": chat_id}, {"book": {"$in": list(books)}}]}


def query_similar(query_embedding: list, chat_id: str, n_results: int = 5, books=None) -> list:
    """
    Finds the most relevant chunks among THIS CHAT's sources only.

    Returns a list of dicts, best match first:
        {"text", "book", "chapter", "page_start", "page_end", "distance"}
    Returns [] if this chat has no sources uploaded yet.
    """
    collection = _get_collection()
    total_count = collection.count()
    if total_count == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, total_count),
        where=_where(chat_id, books),
    )

    # With a "where" filter, Chroma may still return empty lists if
    # nothing in this chat matched, even though other chats have data.
    if not results["documents"] or not results["documents"][0]:
        return []

    matches = []
    for doc, meta, dist in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        matches.append(
            {
                "text": doc,
                "book": meta["book"],
                "chapter": meta["chapter"],
                "page_start": meta["page_start"],
                "page_end": meta["page_end"],
                "distance": dist,
            }
        )
    return matches


def keyword_candidates(terms: list, chat_id: str, books=None, per_term: int = 6) -> list:
    """
    Passages of THIS CHAT that contain one of the question's words exactly
    (the database's own text search). Same dict shape as query_similar().
    """
    from app.rag.hybrid import term_variants
    collection = _get_collection()
    if collection.count() == 0 or not terms:
        return []
    found, seen = [], set()
    for term in terms[:4]:
        for variant in term_variants(term):
            try:
                result = collection.get(where=_where(chat_id, books),
                                        where_document={"$contains": variant}, limit=per_term)
            except Exception:
                continue                    # a text-search problem must never break a question
            for doc, meta in zip(result["documents"] or [], result["metadatas"] or []):
                key = (meta["book"], meta["page_start"], meta["page_end"], doc[:80])
                if key in seen:
                    continue
                seen.add(key)
                found.append({"text": doc, "book": meta["book"], "chapter": meta["chapter"],
                              "page_start": meta["page_start"], "page_end": meta["page_end"]})
    return found


def query_hybrid(query_text: str, query_embedding: list, chat_id: str, n_results: int = 5, books=None) -> list:
    """
    Meaning search (embeddings) + exact word search, merged (see rag/hybrid.py).
    Falls back to the plain meaning search when HYBRID_RETRIEVAL is off or
    the question has no searchable words.
    """
    from app.config import HYBRID_RETRIEVAL
    from app.rag import hybrid
    terms = hybrid.query_terms(query_text)
    if not HYBRID_RETRIEVAL or not terms:
        return query_similar(query_embedding, chat_id, n_results=n_results, books=books)
    vector_hits = query_similar(query_embedding, chat_id, n_results=max(n_results * 3, 10), books=books)
    keyword_hits = keyword_candidates(terms, chat_id, books)
    return hybrid.fuse(vector_hits, keyword_hits, terms, n_results)


def get_book_chunks(chat_id: str, books=None) -> list:
    """Every chunk of the chosen sources of this chat, in reading order (book, then page)."""
    collection = _get_collection()
    if collection.count() == 0:
        return []
    result = collection.get(where=_where(chat_id, books))
    rows = [{"text": d, "book": m["book"], "chapter": m["chapter"],
             "page_start": m["page_start"], "page_end": m["page_end"]}
            for d, m in zip(result["documents"] or [], result["metadatas"] or [])]
    rows.sort(key=lambda r: (r["book"], r["page_start"], r["page_end"]))
    return rows


def list_ingested_books(chat_id: str) -> dict:
    """Returns {book_name: chunk_count} for THIS CHAT's sources only."""
    collection = _get_collection()
    if collection.count() == 0:
        return {}

    result = collection.get(where={"chat_id": chat_id})
    books = {}
    for meta in result["metadatas"]:
        books[meta["book"]] = books.get(meta["book"], 0) + 1
    return books


def is_book_ingested(book_name: str, chat_id: str) -> bool:
    return book_name in list_ingested_books(chat_id)


def query_per_book(query_embedding: list, chat_id: str, books: list, per_book: int = 1) -> list:
    """
    The best `per_book` chunks from EACH named book/paper (Research Studio).
    Guarantees every paper is represented, which plain similarity search
    does not (one paper can crowd out the others).
    """
    rows = []
    for book in books:
        rows.extend(query_similar(query_embedding, chat_id, n_results=per_book, books=[book]))
    return rows


def get_opening_chunks(chat_id: str, chunks_per_book: int = 2, max_page: int = 5, books=None) -> list:
    """
    Returns the first few chunks (from the opening pages) of every source
    in this chat, in reading order.

    Why this exists: a question like "what is this PDF about?" contains no
    keywords from the document, so similarity search returns near-random
    chunks. The opening pages (title, abstract, table of contents, intro)
    are what actually answers an overview question, so for those we go
    straight to the start of each book instead of searching.
    """
    collection = _get_collection()
    if collection.count() == 0:
        return []

    result = collection.get(
        where={"$and": [_where(chat_id, books), {"page_start": {"$lte": max_page}}]},
    )
    if not result["documents"]:
        return []

    rows = []
    for doc, meta in zip(result["documents"], result["metadatas"]):
        rows.append(
            {
                "text": doc,
                "book": meta["book"],
                "chapter": meta["chapter"],
                "page_start": meta["page_start"],
                "page_end": meta["page_end"],
                "distance": 0.0,
            }
        )

    # Reading order: by book, then by page; keep only the first N per book
    rows.sort(key=lambda r: (r["book"], r["page_start"], r["page_end"]))
    kept, seen = [], {}
    for row in rows:
        if seen.get(row["book"], 0) < chunks_per_book:
            kept.append(row)
            seen[row["book"]] = seen.get(row["book"], 0) + 1
    return kept


def delete_chat_sources(chat_id: str):
    """
    Permanently removes every chunk belonging to one chat. Called when
    a chat is deleted from the sidebar, so its sources don't linger
    forever as orphaned data.
    """
    collection = _get_collection()
    if collection.count() == 0:
        return
    collection.delete(where={"chat_id": chat_id})


def delete_source(book_name: str, chat_id: str):
    """
    Removes ONE book's chunks from ONE chat (used by Sources > Manage >
    Remove). Other books in the chat, and other chats, are untouched.
    """
    collection = _get_collection()
    if collection.count() == 0:
        return
    collection.delete(where={"$and": [{"chat_id": chat_id}, {"book": book_name}]})
