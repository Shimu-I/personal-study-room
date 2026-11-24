"""Hybrid retrieval: the merge logic (no database needed)."""
from app.rag import hybrid


def chunk(text, page, dist=None):
    c = {"text": text, "book": "b.pdf", "chapter": "", "page_start": page, "page_end": page}
    if dist is not None:
        c["distance"] = dist
    return c


def test_query_terms_drop_stop_words_and_keep_specific_words():
    terms = hybrid.query_terms("What is the accuracy of BERT-base on Table 3?")
    assert "bert-base" in terms and "accuracy" in terms and "3" in terms
    assert "what" not in terms and "the" not in terms


def test_exact_term_rescues_a_passage_the_vectors_missed():
    vector = [chunk(f"general text about models {i}", i, 0.2 + i / 100) for i in range(1, 7)]
    exact = chunk("The BERT-base model reaches 94.2% accuracy.", 40)
    out = hybrid.fuse(vector, [exact], hybrid.query_terms("BERT-base accuracy"), 3)
    assert any(c["page_start"] == 40 for c in out)


def test_good_in_both_lists_wins():
    both = chunk("gradient descent minimises the loss", 5, 0.1)
    vector_only = chunk("optimisation is hard", 6, 0.05)
    out = hybrid.fuse([vector_only, both], [both], hybrid.query_terms("gradient descent loss"), 2)
    assert out[0]["page_start"] == 5


def test_empty_inputs():
    assert hybrid.fuse([], [], [], 3) == []


def test_keyword_only_hits_get_a_distance():
    out = hybrid.fuse([chunk("a", 1, 0.3)], [chunk("rare-term here", 2)], ["rare-term"], 2)
    assert all("distance" in c for c in out)
