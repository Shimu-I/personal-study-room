"""Flashcards: parsing the model's reply, review scheduling and storage."""
import tempfile
from datetime import date, timedelta

import pytest

from app.practice import cards as deck


@pytest.fixture(autouse=True)
def isolated_deck(monkeypatch):
    folder = tempfile.mkdtemp()
    monkeypatch.setattr(deck, "PRACTICE_DIR", folder)
    monkeypatch.setattr(deck, "CARDS_FILE", folder + "/cards.json")


def test_parse_card_normal_and_messy_replies():
    assert deck.parse_card("Q: What is overfitting?\nA: A model that memorises noise.") == (
        "What is overfitting?", "A model that memorises noise.")
    assert deck.parse_card("**Q:** What is a tensor?\n**A:** A multi-dimensional array.")[0] == "What is a tensor?"
    q, a = deck.parse_card("Q: Define bias?\nA: Systematic error.\nQ: Another one?\nA: Extra")
    assert a == "Systematic error."                  # only the first card is kept


@pytest.mark.parametrize("bad", ["", "no format here", "Q: short\nA: x", "Q: Same words here?\nA: Same words here?"])
def test_parse_card_rejects_unusable_replies(bad):
    assert deck.parse_card(bad) is None


def test_next_state_boxes_and_dates():
    today = date(2026, 1, 1)
    assert deck.next_state(3, "again", today) == (0, "2026-01-01")
    assert deck.next_state(0, "good", today) == (1, "2026-01-02")
    assert deck.next_state(1, "easy", today) == (3, "2026-01-08")
    assert deck.next_state(5, "easy", today)[0] == 5          # never above the top box


def test_add_dedupes_and_review_cycle():
    assert deck.add_cards([{"q": "What is a loss function?", "a": "A score of error."}]) == 1
    assert deck.add_cards([{"q": "what is a LOSS function", "a": "dup"}]) == 0
    card = deck.load_cards()[0]
    assert deck.is_due(card)
    deck.grade_card(card["id"], "good")
    after = deck.load_cards()[0]
    assert after["box"] == 1 and after["reviews"] == 1
    assert not deck.is_due(after)
    assert deck.is_due(after, date.today() + timedelta(days=1))
    deck.grade_card(card["id"], "again")
    assert deck.load_cards()[0]["box"] == 0 and deck.load_cards()[0]["lapses"] == 1


def test_due_order_weakest_first_and_stats():
    deck.add_cards([{"q": f"Question number {i}?", "a": "answer"} for i in range(3)])
    ids = [c["id"] for c in deck.load_cards()]
    deck.grade_card(ids[0], "easy")                           # now box 2, not due
    assert [c["id"] for c in deck.due_cards()] == ids[1:]
    stats = deck.deck_stats()
    assert stats == {"total": 3, "due": 2, "new": 2, "learned": 0}


def test_pick_chunks_spreads_over_the_book_and_skips_short():
    chunks = [{"text": "x" * 500, "page_start": i, "page_end": i, "book": "b"} for i in range(1, 41)]
    chunks.append({"text": "tiny", "page_start": 99, "page_end": 99, "book": "b"})
    picked = deck.pick_chunks(chunks, 5, seed=1)
    pages = [c["page_start"] for c in picked]
    assert len(picked) == 5 and pages == sorted(pages) and pages[-1] - pages[0] > 25
    assert all(c["page_start"] != 99 for c in picked)


def test_delete_edit_and_anki_export():
    deck.add_cards([{"q": "First question here?", "a": "one\ttab"}, {"q": "Second question here?", "a": "two"}])
    first = deck.load_cards()[0]["id"]
    deck.update_card(first, a="changed")
    assert deck.load_cards()[0]["a"] == "changed"
    tsv = deck.export_anki_tsv(deck.load_cards())
    assert tsv.count("\n") == 1 and tsv.split("\n")[0].startswith("First question here?\tchanged")
    assert deck.delete_cards([first]) == 1 and len(deck.load_cards()) == 1
