"""Hybrid search against a real (temporary) ChromaDB: the exact-word search must work."""
import tempfile

from app.rag import vector_store


def _fake_embed(text):
    import hashlib
    return [b / 255 for b in hashlib.sha256(text.encode()).digest()[:16]]


def test_exact_word_finds_a_page_with_unrelated_embedding(monkeypatch):
    monkeypatch.setattr(vector_store, "PERSIST_DIR", tempfile.mkdtemp())
    texts = [f"Chapter text number {i} about general machine learning ideas." for i in range(30)]
    texts[17] = "The ZetaNet-9 architecture reaches 94.2 percent on the benchmark."
    chunks = [{"text": t, "chapter": "c", "page_start": i + 1, "page_end": i + 1} for i, t in enumerate(texts)]
    vector_store.add_chunks("book.pdf", chunks, [_fake_embed(t) for t in texts], "chatA")
    vector_store.add_chunks("other.pdf", chunks[:3], [_fake_embed(t) for t in texts[:3]], "chatB")

    question = "What does ZetaNet-9 reach?"
    hits = vector_store.query_hybrid(question, _fake_embed(question), "chatA", n_results=3)
    assert any(h["page_start"] == 18 for h in hits)          # found by the exact word
    assert all(h["book"] == "book.pdf" for h in hits)        # never leaks from another chat

    only_vectors = vector_store.query_similar(_fake_embed(question), "chatA", n_results=3)
    assert not any(h["page_start"] == 18 for h in only_vectors)   # shows why the keyword part is needed


def test_book_filter_is_respected(monkeypatch):
    monkeypatch.setattr(vector_store, "PERSIST_DIR", tempfile.mkdtemp())
    for name in ("a.pdf", "b.pdf"):
        chunks = [{"text": f"{name} mentions Quokka here", "chapter": "c", "page_start": 1, "page_end": 1}]
        vector_store.add_chunks(name, chunks, [_fake_embed(chunks[0]["text"])], "chat")
    hits = vector_store.query_hybrid("Quokka", _fake_embed("Quokka"), "chat", n_results=3, books=["b.pdf"])
    assert hits and all(h["book"] == "b.pdf" for h in hits)
