"""
review_dialog.py
----------------
Phase 6 UI: the "Literature review" card (Research Studio only) and the
large window it opens:

  1. Build   - the local model reads each paper and fills in a table
               (progress bar; each finished paper is saved immediately)
  2. Edit    - fix any cell by double-clicking it
  3. Export  - Excel (.xlsx) or Markdown (.md), built from your edits
"""

import pandas as pd
import streamlit as st

from app import activity

from app.llm.ollama_client import check_ollama_status
from app.rag.vector_store import list_ingested_books
from app.research.review import (
    COLUMNS, build_review_markdown, build_review_xlsx,
    extract_paper, load_review, ordered_rows, save_review,
)

XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _build(chat_id: str, papers: list, rows: dict) -> list:
    """Reads the given papers with the model. Returns a list of error texts."""
    errors = []
    bar = st.progress(0.0, text="Starting…")
    for index, paper in enumerate(papers):
        bar.progress(index / len(papers), text=f"Reading {paper} ({index + 1}/{len(papers)})…")
        try:
            rows[paper] = extract_paper(chat_id, paper)
            activity.log("review", paper, section="research_studio")
            save_review(chat_id, rows)  # saved per paper, so stopping loses nothing
        except Exception as exc:
            errors.append(f"{paper}: {str(exc)[:160]}")
    bar.progress(1.0, text="Done")
    st.session_state["review_ver"] = st.session_state.get("review_ver", 0) + 1
    return errors


@st.dialog("Literature review", width="large")
def _review_dialog(chat_id: str):
    papers = list(list_ingested_books(chat_id).keys())
    rows = load_review(chat_id)
    todo = [p for p in papers if p not in rows]
    ollama_ok = check_ollama_status()["running"]

    errors = []
    if todo:
        holder = st.empty()  # emptied after building, so no stale banner remains
        with holder.container():
            st.info(f"**{len(todo)} of {len(papers)}** paper(s) not read yet. "
                    "Takes about 1–2 minutes per paper on a CPU. You can stop at any time; "
                    "finished papers are kept.")
            if not ollama_ok:
                st.warning("Ollama isn't running. Start it with `ollama serve`, then reopen this window.")
            build_now = st.button(f"Build table for {len(todo)} paper(s)", type="primary",
                                  disabled=not ollama_ok, key="review_build")
            if build_now:
                errors = _build(chat_id, todo, rows)
        if build_now:
            holder.empty()
            rows = load_review(chat_id)
    for message in errors:
        st.error(message)

    current = ordered_rows(rows, papers)
    if not current:
        return

    st.caption("Double-click a cell to edit it. Every cell is an AI draft: check it "
               "against the pages listed in **Pages used**.")
    ver = st.session_state.get("review_ver", 0)
    edited = st.data_editor(
        pd.DataFrame(current, columns=COLUMNS), hide_index=True, use_container_width=True,
        disabled=["Paper", "Pages used"], key=f"review_editor_{chat_id}_{ver}",
    )
    records = edited.fillna("").to_dict("records")
    if records != current:  # keep the user's edits
        for record in records:
            rows[record["Paper"]] = {c: str(record[c]) for c in COLUMNS}
        save_review(chat_id, rows)

    col_x, col_m, col_r = st.columns(3)
    col_x.download_button("Download Excel", data=build_review_xlsx(records),
                          on_click=activity.log, args=("export", "literature-review.xlsx", "research_studio"),
                          file_name="literature-review.xlsx", mime=XLSX_MIME,
                          type="primary", use_container_width=True, key="review_dl_xlsx")
    col_m.download_button("Download Markdown", data=build_review_markdown(records).encode("utf-8"),
                          file_name="literature-review.md", mime="text/markdown",
                          use_container_width=True, key="review_dl_md")
    if col_r.button("Re-read all papers", use_container_width=True, disabled=not ollama_ok,
                    help="Runs the AI on every paper again and replaces your edits.",
                    key="review_rebuild"):
        errors = _build(chat_id, papers, {})
        for message in errors:
            st.error(message)
        st.rerun()


def render_review_card(suffix: str = ""):
    """The card shown above the chat export in Research Studio."""
    if st.session_state.get("active_module") != "research_studio":
        return
    chat_id = st.session_state.get("current_chat_id", "none")
    papers = list(list_ingested_books(chat_id).keys())
    with st.container(border=True):
        st.markdown("**:material/fact_check: Literature review**")
        if papers:
            st.caption(f"{len(papers)} paper(s). Build a comparison table; export to Excel or Markdown.")
        else:
            st.caption("Add papers first, then build a comparison table.")
        if st.button("Open table", key=f"open_review{suffix}", use_container_width=True,
                     type="primary", disabled=not papers):
            _review_dialog(chat_id)
