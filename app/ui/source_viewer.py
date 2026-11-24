"""
source_viewer.py
----------------
Phase 4: click a citation -> see the real PDF page it came from.

How it works: the cited page is rendered to an image with PyMuPDF (so it
works in every browser, with no PDF plug-in), the retrieved text is
highlighted when the page has a text layer, and you can step to the
previous / next page. The excerpt the AI was given is shown underneath, so
you can check an answer against its source.

Honest limit: highlighting needs a text layer. On scanned pages (read
with OCR) the page image is shown without a highlight.
"""

import os

import pymupdf
import streamlit as st

from app.rag.ingest import BOOKS_DIR

HIGHLIGHT_DPI = 110  # sharp enough to read, small enough to load quickly


def pdf_path(chat_id: str, book: str) -> str:
    """Where a chat's saved copy of a source PDF lives."""
    return os.path.join(BOOKS_DIR, chat_id, os.path.basename(book))


def _candidate_phrases(snippet: str) -> list:
    """
    Short phrases taken from the start, middle and end of the excerpt.
    Searching a few short phrases is more reliable than searching one long
    block (line breaks and hyphenation make long matches fail).
    """
    words = snippet.split()
    if len(words) < 3:
        return [snippet] if snippet.strip() else []
    phrases = []
    for size in (8, 5, 3):
        for start in (0, len(words) // 2, max(0, len(words) - size)):
            phrase = " ".join(words[start:start + size])
            if len(phrase) >= 12 and phrase not in phrases:
                phrases.append(phrase)
    return phrases


def render_page_png(path: str, page_number: int, snippet: str = "", dpi: int = HIGHLIGHT_DPI):
    """
    Renders one PDF page to PNG bytes, highlighting the excerpt if found.

    Returns (png_bytes, total_pages, highlight_count, page_number_used).
    The page number is clamped into the valid range. The PDF file itself
    is never modified (highlights exist only in memory).
    """
    with pymupdf.open(path) as doc:
        total = len(doc)
        page_number = max(1, min(int(page_number), total))
        page = doc[page_number - 1]

        highlights = 0
        # Try phrases from long to short; stop at the first size that matches
        for size_group in (_candidate_phrases(snippet),):
            for phrase in size_group:
                rects = page.search_for(phrase)
                for rect in rects:
                    page.add_highlight_annot(rect)
                    highlights += 1
                if highlights >= 3:
                    break

        png = page.get_pixmap(dpi=dpi).tobytes("png")
    return png, total, highlights, page_number


def _step_page(delta: int):
    """Button callback: move the viewer by one page."""
    st.session_state["_viewer"]["page"] += delta


@st.dialog("Source", width="large")
def open_source_dialog():
    """
    The viewer window. What to show is read from st.session_state["_viewer"]
    (set by the citation button): {"chat_id", "ref", "page"}.
    """
    state = st.session_state.get("_viewer")
    if not state:
        st.caption("Nothing to show.")
        return
    ref = state["ref"]
    path = pdf_path(state["chat_id"], ref["book"])

    if not os.path.isfile(path):
        st.error("This PDF is no longer saved for this chat (it may have been removed from Sources).")
        return

    pages = (f"page {ref['page_start']}" if ref["page_start"] == ref["page_end"]
             else f"pages {ref['page_start']}–{ref['page_end']}")
    st.markdown(f"**{ref['book']}**")
    st.caption(f"Cited: {ref.get('chapter') or 'no chapter detected'} · {pages}")

    # --- page navigation ---
    # on_click callbacks run BEFORE the viewer is drawn again, so the
    # Previous/Next buttons always reflect the new page (a plain
    # "if st.button(...)" would be one click behind).
    with pymupdf.open(path) as doc:
        total = len(doc)
    col_prev, col_page, col_next = st.columns([1, 2, 1], vertical_alignment="center")
    col_prev.button(":material/chevron_left: Previous", use_container_width=True,
                    disabled=state["page"] <= 1, key="viewer_prev",
                    on_click=_step_page, args=(-1,))
    col_next.button("Next :material/chevron_right:", use_container_width=True,
                    disabled=state["page"] >= total, key="viewer_next",
                    on_click=_step_page, args=(1,))

    try:
        png, total, highlights, shown = render_page_png(path, state["page"], ref.get("snippet", ""))
    except Exception as exc:
        st.error(f"Couldn't display this page: {exc}")
        return
    state["page"] = shown
    col_page.markdown(f"<div style='text-align:center'>Page {shown} of {total}</div>", unsafe_allow_html=True)

    st.image(png, use_column_width=True)

    in_cited_range = ref["page_start"] <= shown <= ref["page_end"]
    if not in_cited_range:
        st.caption("This page is outside the cited range.")
    elif highlights:
        st.caption(f"Highlighted: {highlights} matching passage(s) on this page.")
    else:
        st.caption("No highlight on this page — it may be a scanned (OCR) page, "
                   "or the text spans a page break. The excerpt is shown below.")

    if ref.get("snippet"):
        with st.expander("Excerpt the AI was given"):
            st.write(ref["snippet"])


def open_source(chat_id: str, ref: dict):
    """Called by a citation button: remembers what to show, then opens the viewer."""
    st.session_state["_viewer"] = {"chat_id": chat_id, "ref": ref, "page": ref["page_start"]}
    open_source_dialog()
