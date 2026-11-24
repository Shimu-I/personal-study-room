"""
practice.py
-----------
The "Practice" screen: turn your books into flashcards and review them with spaced repetition.

Three tabs
  Review      one due card at a time: see the question, reveal the answer, grade yourself
  Make cards  the AI writes cards from passages of your sources (one passage = one card)
  My cards    look through, fix or delete cards; export for Anki
"""

import time

import pandas as pd
import streamlit as st

from app import activity
from app.llm.model_choice import active_model
from app.llm.ollama_client import complete_text
from app.practice import cards as deck
from app.rag.vector_store import get_book_chunks, list_ingested_books, query_hybrid
from app.rag.embeddings import embed_query
from app.ui.components import esc

MAX_CARDS_PER_RUN = 15


# ---------------------------------------------------------------- review
def _review_tab():
    stats = deck.deck_stats()
    if stats["total"] == 0:
        st.info("You have no cards yet. Open **Make cards**, pick a source and press **Create cards**.")
        return
    due = deck.due_cards()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Due now", stats["due"])
    c2.metric("New", stats["new"])
    c3.metric("Learned (box 3+)", stats["learned"])
    c4.metric("Total cards", stats["total"])

    if not due:
        st.success("✓ All caught up. Nothing is due. Come back tomorrow, or add more cards.")
        return

    card = due[0]
    key = f"reveal_{card['id']}"
    st.markdown(
        f'<div class="psr-card-front"><div class="psr-meta">Question · box {card["box"]}'
        f'{" · " + esc(card["source"]) if card.get("source") else ""}</div>'
        f'<div style="font-size:1.15rem;margin-top:6px">{esc(card["q"])}</div></div>',
        unsafe_allow_html=True)

    if not st.session_state.get(key):
        if st.button("Show answer", type="primary", key=f"show_{card['id']}", use_container_width=True):
            st.session_state[key] = True
            st.rerun()
        return

    st.markdown(f'<div class="psr-card-back"><div class="psr-meta">Answer</div>'
                f'<div style="margin-top:6px">{esc(card["a"])}</div></div>', unsafe_allow_html=True)
    st.caption("How well did you remember it?")
    g1, g2, g3 = st.columns(3)
    for col, grade, label, tip in (
        (g1, "again", "✕ Again", "Back to today's pile"),
        (g2, "good", "✓ Good", "See it again later"),
        (g3, "easy", "✓✓ Easy", "See it much later"),
    ):
        if col.button(label, key=f"{grade}_{card['id']}", use_container_width=True, help=tip,
                      type="primary" if grade == "good" else "secondary"):
            deck.grade_card(card["id"], grade)
            activity.log("card_review", f"{grade}: {card['q']}", section="practice")
            st.session_state.pop(key, None)
            st.rerun()


# ---------------------------------------------------------------- make
def _make_tab():
    chat_id = st.session_state["current_chat_id"]
    library = list_ingested_books(chat_id)
    if not library:
        st.info("Press **Library** (top right), add a PDF under **Sources**, then come back. Cards are made from its text.")
        return
    names = list(library)
    pick = st.multiselect("Make cards from", names, default=names[:1], key="prac_books")
    topic = st.text_input("Focus on a topic (optional)", key="prac_topic",
                          placeholder="e.g. gradient descent. Empty = cover the whole source")
    count = st.slider("How many cards", 3, MAX_CARDS_PER_RUN, 5, key="prac_count")
    st.caption("The AI writes one card per passage, about 10–30 seconds each on a CPU. "
               "Check each card: a small model can make mistakes. Every card shows its source page.")

    if st.button(f"Create {count} cards", type="primary", disabled=not pick, key="prac_go"):
        _generate(chat_id, pick, topic.strip(), count)

    if st.session_state.get("prac_report"):
        report = st.session_state["prac_report"]
        st.success(f"✓ Added {report['added']} card(s) in {report['seconds']:.0f} s."
                   + (f" Skipped {report['skipped']} passage(s) that did not give a usable card." if report["skipped"] else ""))
        for q, a in report["preview"]:
            st.markdown(f"- **{esc(q)}**  \n  {esc(a)}", unsafe_allow_html=True)


def _generate(chat_id, books, topic, count):
    started = time.time()
    model = active_model()
    if topic:
        passages = query_hybrid(topic, embed_query(topic), chat_id, n_results=count, books=books)
        passages = [p for p in passages if len(p["text"].strip()) >= 150]
    else:
        passages = deck.pick_chunks(get_book_chunks(chat_id, books), count)
    if not passages:
        st.warning("No passage with enough text was found. Scanned pages need OCR first.")
        return

    bar = st.progress(0.0, text="Starting…")
    made, skipped, failed = [], 0, False
    for i, p in enumerate(passages):
        bar.progress(i / len(passages), text=f"Writing card {i + 1} of {len(passages)}…")
        reply = complete_text(deck.card_prompt(p["text"]), deck.CARD_SYSTEM, model=model, max_tokens=160)
        parsed = deck.parse_card(reply)
        if not reply:
            failed = True
            break
        if not parsed:
            skipped += 1
            continue
        made.append({"q": parsed[0], "a": parsed[1], "book": p["book"], "page": deck.page_label(p),
                     "source": f"{p['book']} · p.{deck.page_label(p)}"})
        deck.add_cards([made[-1]])          # saved one by one, so stopping loses nothing
    bar.progress(1.0, text="Done")
    if failed and not made:
        st.error("Ollama did not answer. Check that it is running (see the status pill in other sections).")
        return
    seconds = time.time() - started
    activity.log("cards_made", f"{len(made)} card(s) from {', '.join(books)[:50]}", section="practice", seconds=seconds)
    st.session_state["prac_report"] = {"added": len(made), "skipped": skipped, "seconds": seconds,
                                       "preview": [(c["q"], c["a"]) for c in made[:5]]}
    st.rerun()


# ---------------------------------------------------------------- my cards
@st.dialog("Delete these cards?")
def _confirm_delete(ids):
    st.write(f"{len(ids)} card(s) will be deleted. This can't be undone.")
    c1, c2 = st.columns(2)
    if c1.button("Delete", type="primary", use_container_width=True, key="prac_del_yes"):
        deck.delete_cards(ids)
        st.rerun()
    if c2.button("Cancel", use_container_width=True, key="prac_del_no"):
        st.rerun()


def _cards_tab():
    cards = deck.load_cards()
    if not cards:
        st.info("No cards yet.")
        return
    table = pd.DataFrame({
        "ID": [c["id"] for c in cards], "Question": [c["q"] for c in cards], "Answer": [c["a"] for c in cards],
        "Source": [c.get("source", "") for c in cards], "Box": [c["box"] for c in cards],
        "Next review": [c["due"] for c in cards], "Reviews": [c["reviews"] for c in cards],
    })
    st.dataframe(table.drop(columns=["ID"]), use_container_width=True, hide_index=True)

    labels = {c["id"]: f"{c['q'][:70]}" for c in cards}
    with st.expander("Edit or delete a card"):
        chosen = st.selectbox("Card", list(labels), format_func=labels.get, key="prac_edit_pick")
        card = next(c for c in cards if c["id"] == chosen)
        q = st.text_area("Question", card["q"], key=f"prac_q_{chosen}")
        a = st.text_area("Answer", card["a"], key=f"prac_a_{chosen}")
        e1, e2 = st.columns(2)
        if e1.button("Save changes", key="prac_save", use_container_width=True):
            deck.update_card(chosen, q, a)
            st.rerun()
        if e2.button("Delete this card", key="prac_del_one", use_container_width=True):
            _confirm_delete([chosen])

    st.download_button("Export for Anki (.tsv)", data=deck.export_anki_tsv(cards).encode("utf-8"),
                       file_name="study-room-cards.tsv", mime="text/tab-separated-values", key="prac_tsv",
                       on_click=activity.log, args=("export", "cards .tsv", "practice"))
    st.caption("In Anki: File → Import → choose the file; field 1 = Front, field 2 = Back.")


# ---------------------------------------------------------------- page
def render_practice_workspace():
    st.markdown('<h1 class="psr-page-title">Practice</h1>'
                '<div class="psr-page-sub">Turn your books into flashcards and review them with spaced repetition.</div>',
                unsafe_allow_html=True)
    review, make, mine = st.tabs(["Review", "Make cards", "My cards"])
    with review:
        _review_tab()
    with make:
        _make_tab()
    with mine:
        _cards_tab()
