"""
chunker.py
----------
Splits a book's extracted pages into small overlapping chunks, so each
chunk is small enough to embed and retrieve precisely, while still
knowing which page(s) and chapter it came from (for citations).

Why word-count chunking instead of exact tokens?
Counting real LLM tokens needs a tokenizer per-model, which adds a
dependency for little benefit here. ~1 word ≈ 1.3 tokens on average
English text, so a 450-word chunk is roughly 550-650 tokens — solidly
inside the project's 500-800 token target.
"""

CHUNK_SIZE_WORDS = 450
CHUNK_OVERLAP_WORDS = 60


def chunk_pages(pages: list, chunk_size_words: int = CHUNK_SIZE_WORDS,
                 overlap_words: int = CHUNK_OVERLAP_WORDS) -> list:
    """
    Parameters:
        pages: output of pdf_parser.extract_pdf_pages()

    Returns:
        list of dicts:
        {
            "text": str,
            "page_start": int,
            "page_end": int,
            "chapter": str or None,
        }
    """
    # Step 1: flatten every page into a single list of
    # (word, page_number, chapter) tuples, so a chunk can cleanly span
    # a page boundary without losing track of where each word came from.
    tagged_words = []
    for page in pages:
        for word in page["text"].split():
            tagged_words.append((word, page["page_number"], page["chapter"]))

    if not tagged_words:
        return []

    # Step 2: slide a window across the flattened word list.
    chunks = []
    start = 0
    total = len(tagged_words)

    while start < total:
        end = min(start + chunk_size_words, total)
        window = tagged_words[start:end]

        chunk_text = " ".join(word for word, _, _ in window)
        page_numbers = [p for _, p, _ in window]
        chapters_seen = [c for _, _, c in window if c]

        chunks.append(
            {
                "text": chunk_text,
                "page_start": min(page_numbers),
                "page_end": max(page_numbers),
                # Use the first chapter heading seen in this chunk, if any
                "chapter": chapters_seen[0] if chapters_seen else None,
            }
        )

        if end == total:
            break
        # Step forward, but re-include the last `overlap_words` words so
        # context isn't lost right at the chunk boundary.
        start = end - overlap_words

    return chunks
