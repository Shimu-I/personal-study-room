"""
cards.py
--------
Flashcards with spaced repetition (a simple Leitner system).

How review scheduling works
  Every card sits in a "box" 0-5. A card in a higher box is reviewed less often:
        box:      0     1     2     3      4      5
        wait:   today  1 day 3 days 7 days 14 days 30 days
  You grade a card after seeing the answer:
        Again -> back to box 0 (see it again today)
        Good  -> one box up
        Easy  -> two boxes up
  So things you know fade into the background and weak spots come back.

Where cards live
  documents/practice/cards.json  (one deck for you, shared by all chats).
  Deleting a chat does NOT delete your cards: they are your own study material.
"""

import json
import os
import random
import re
import uuid
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRACTICE_DIR = os.path.join(ROOT, "documents", "practice")
CARDS_FILE = os.path.join(PRACTICE_DIR, "cards.json")

INTERVAL_DAYS = [0, 1, 3, 7, 14, 30]
MAX_BOX = len(INTERVAL_DAYS) - 1
GRADES = {"again": None, "good": 1, "easy": 2}      # box change (None = back to box 0)

MIN_CHUNK_CHARS = 350       # shorter passages are headings / page furniture, not worth a card
Q_MAX, A_MAX = 220, 400


# ------------------------------------------------------------------ storage
def load_cards() -> list:
    try:
        with open(CARDS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save_cards(cards: list) -> None:
    os.makedirs(PRACTICE_DIR, exist_ok=True)
    tmp = CARDS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CARDS_FILE)             # a crash never leaves a half-written deck


def _norm(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def add_cards(new_cards: list) -> int:
    """Adds cards that are not already in the deck (same question). Returns how many were added."""
    cards = load_cards()
    known = {_norm(c["q"]) for c in cards}
    added = 0
    for c in new_cards:
        if _norm(c["q"]) in known:
            continue
        known.add(_norm(c["q"]))
        cards.append({
            "id": uuid.uuid4().hex[:8], "q": c["q"], "a": c["a"],
            "book": c.get("book", ""), "page": c.get("page", ""), "source": c.get("source", ""),
            "box": 0, "due": date.today().isoformat(),
            "created": datetime.now().isoformat(timespec="seconds"), "reviews": 0, "lapses": 0,
        })
        added += 1
    if added:
        save_cards(cards)
    return added


def delete_cards(ids: list) -> int:
    cards = load_cards()
    keep = [c for c in cards if c["id"] not in set(ids)]
    if len(keep) != len(cards):
        save_cards(keep)
    return len(cards) - len(keep)


def update_card(card_id: str, q: str = None, a: str = None) -> None:
    cards = load_cards()
    for c in cards:
        if c["id"] == card_id:
            if q is not None:
                c["q"] = q.strip()
            if a is not None:
                c["a"] = a.strip()
    save_cards(cards)


# ------------------------------------------------------------------ review
def is_due(card: dict, today: date = None) -> bool:
    today = today or date.today()
    try:
        return date.fromisoformat(card["due"]) <= today
    except (KeyError, ValueError):
        return True


def due_cards(cards: list = None, today: date = None) -> list:
    """Due cards, weakest boxes first, then oldest due date."""
    cards = load_cards() if cards is None else cards
    return sorted((c for c in cards if is_due(c, today)), key=lambda c: (c["box"], c["due"]))


def next_state(box: int, grade: str, today: date = None) -> tuple:
    """(new_box, due_date_iso) after a grade. Pure function, used by grade_card and the tests."""
    today = today or date.today()
    step = GRADES[grade]
    new_box = 0 if step is None else min(MAX_BOX, box + step)
    return new_box, (today + timedelta(days=INTERVAL_DAYS[new_box])).isoformat()


def grade_card(card_id: str, grade: str, today: date = None) -> None:
    cards = load_cards()
    for c in cards:
        if c["id"] == card_id:
            c["box"], c["due"] = next_state(c["box"], grade, today)
            c["reviews"] += 1
            c["lapses"] += grade == "again"
            c["last_review"] = datetime.now().isoformat(timespec="seconds")
    save_cards(cards)


def deck_stats(cards: list = None, today: date = None) -> dict:
    cards = load_cards() if cards is None else cards
    due = [c for c in cards if is_due(c, today)]
    return {"total": len(cards), "due": len(due), "new": sum(1 for c in cards if c["reviews"] == 0),
            "learned": sum(1 for c in cards if c["box"] >= 3)}


# ------------------------------------------------------------------ making cards
CARD_SYSTEM = ("You write flashcards for students. Use ONLY the excerpt. "
               "Write one clear question and a short answer (one or two sentences).")


def card_prompt(excerpt: str) -> str:
    return ("Excerpt:\n" + excerpt.strip()[:1800] + "\n\n"
            "Write ONE flashcard about the most important fact or idea in the excerpt.\n"
            "Reply in exactly this format and nothing else:\n"
            "Q: <the question>\nA: <the short answer>")


_CARD_RE = re.compile(r"Q\s*[:：]\s*(.+?)\s*\n+\s*A\s*[:：]\s*(.+)", re.IGNORECASE | re.DOTALL)


def parse_card(reply: str):
    """Reads 'Q: ... A: ...' from the model's reply. Returns (question, answer) or None if unusable."""
    reply = (reply or "").replace("**", "").strip()
    m = _CARD_RE.search(reply)
    if not m:
        return None
    q = " ".join(m.group(1).split())
    a = " ".join(m.group(2).split())
    # a model sometimes starts a second card or adds notes: keep the first one only
    a = re.split(r"\n?\s*Q\s*[:：]", a, maxsplit=1)[0].strip()
    if len(q) < 8:
        return None
    if len(a) < 2 or len(q) > Q_MAX or len(a) > A_MAX:
        return None
    if _norm(q) == _norm(a):
        return None
    return q, a


def pick_chunks(chunks: list, count: int, seed: int = None) -> list:
    """
    Chooses `count` passages spread evenly through the material, skipping very short ones,
    so the cards cover the whole book and not only its first chapter.
    """
    usable = [c for c in chunks if len(c["text"].strip()) >= MIN_CHUNK_CHARS]
    if not usable:
        return []
    if len(usable) <= count:
        return usable
    step = len(usable) / count
    rng = random.Random(seed)
    picked = []
    for i in range(count):
        lo, hi = int(i * step), max(int(i * step), int((i + 1) * step) - 1)
        picked.append(usable[rng.randint(lo, hi)])
    return picked


def page_label(chunk: dict) -> str:
    a, b = chunk["page_start"], chunk["page_end"]
    return str(a) if a == b else f"{a}-{b}"


def export_anki_tsv(cards: list) -> str:
    """Tab-separated text: front, back, source. Anki: File > Import."""
    def clean(t):
        return t.replace("\t", " ").replace("\n", "<br>")
    return "\n".join(f"{clean(c['q'])}\t{clean(c['a'])}\t{clean(c.get('source', ''))}" for c in cards)
