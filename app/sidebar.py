"""
sidebar.py
----------
Left navigation rail (dark workspace theme, Phase 3.8):

1. Brand block
2. Navigation — Study Library / Research Studio / Dataset Lab + New Chat
3. Sources — this chat's private PDFs: upload, status badges, Manage menu
4. Recent chats — compact list, active-chat state, "..." menu with a
   confirmation dialog before anything is deleted

Hover-to-expand isn't possible in Streamlit; the sidebar collapses with
Streamlit's own arrow instead (works on every browser and on mobile).
"""

import streamlit as st

from app.config import APP_VERSION
from app.chat_history import list_all_chats, create_new_chat_id, delete_chat, load_chat
from app.parser.ocr import INSTALL_HINT, tesseract_available
from app.rag.ingest import ingest_pdf, list_saved_files, reingest_saved, remove_source
from app.rag.vector_store import list_ingested_books, delete_chat_sources
from app import activity
from app.cleanup import delete_chat_files
from app.ui.dataset_lab import render_datasets_section
from app.ui.components import badge, esc, section_title, short_title, time_ago

NAV_ITEMS = {
    "study_library": ":material/menu_book: Study Library",
    "research_studio": ":material/science: Research Studio",
    "dataset_lab": ":material/query_stats: Dataset Lab",
    "converter": ":material/swap_horiz: Converter",
    "practice": ":material/style: Practice",
    "activity": ":material/insights: Activity",
}

# Kept for other modules that import it (plain names, no icons)
MODULES = {
    "study_library": "Study Library",
    "research_studio": "Research Studio",
    "dataset_lab": "Dataset Lab",
    "converter": "Converter",
    "practice": "Practice",
    "activity": "Activity",
}

RECENT_CHATS_COLLAPSED = 6


# ----------------------------------------------------------------- dialogs
@st.dialog("Delete this chat?")
def _confirm_delete_chat(chat_id: str, title: str):
    st.write(f"**{title}**")
    st.caption("This permanently deletes the conversation and every source "
               "uploaded to it. This can't be undone.")
    col_cancel, col_delete = st.columns(2)
    if col_cancel.button("Cancel", use_container_width=True):
        st.rerun()
    if col_delete.button("Delete chat", type="primary", use_container_width=True):
        delete_chat(chat_id)
        delete_chat_sources(chat_id)
        delete_chat_files(chat_id)
        if st.session_state.get("current_chat_id") == chat_id:
            st.session_state["current_chat_id"] = create_new_chat_id()
            st.session_state["messages"] = []
        st.rerun()


@st.dialog("Remove this source?")
def _confirm_remove_source(chat_id: str, book_name: str):
    st.write(f"**{book_name}**")
    st.caption("Removes the file and its searchable index from this chat only.")
    col_cancel, col_remove = st.columns(2)
    if col_cancel.button("Cancel", use_container_width=True):
        st.rerun()
    if col_remove.button("Remove", type="primary", use_container_width=True):
        remove_source(book_name, chat_id)
        st.session_state.get("source_errors", {}).get(chat_id, {}).pop(book_name, None)
        st.rerun()


# ----------------------------------------------------------------- sources
def _progress_label(name):
    """Returns a progress callback that updates an st.status label."""
    def make(status):
        def callback(done, total, used_ocr):
            step = "OCR, page" if used_ocr else "Reading page"
            status.update(label=f"{name}: {step} {done}/{total}")
        return callback
    return make


def _run_pipeline(name, errors, run):
    """
    Runs ingest inside an st.status box, shows live page progress, and
    records the outcome. `run` is a function(progress_callback) -> summary.
    """
    with st.status(f"Processing {name}…", expanded=False) as status:
        try:
            result = run(_progress_label(name)(status))
            errors.pop(name, None)
            if result.get("skipped"):
                status.update(label=f"{name}: already added", state="complete")
            elif result.get("no_text_found"):
                if result.get("ocr_available"):
                    errors[name] = ("OCR ran but found no readable text. "
                                    "Handwriting and very blurry scans aren't supported.")
                    status.update(label=f"{name}: no readable text", state="error")
                else:
                    status.update(label=f"{name}: OCR required", state="error")
            else:
                n = result.get("ocr_pages", 0)
                note = f" (OCR on {n} page{'s' if n != 1 else ''})" if n else ""
                status.update(label=f"{name}: ready{note}", state="complete")
        except Exception as exc:  # show the reason instead of crashing the app
            errors[name] = str(exc)[:200]
            status.update(label=f"{name}: failed", state="error")


def _ingest_uploads(chat_id: str, uploaded_files):
    """Runs the existing ingest pipeline for newly added files (once each)."""
    errors = st.session_state.setdefault("source_errors", {}).setdefault(chat_id, {})
    for uploaded_file in uploaded_files:
        done_key = f"ingested_{chat_id}_{uploaded_file.name}_{uploaded_file.size}"
        if st.session_state.get(done_key):
            continue
        _run_pipeline(
            uploaded_file.name, errors,
            lambda progress, f=uploaded_file: ingest_pdf(f, chat_id=chat_id, progress=progress),
        )
        activity.log("add_pdf", uploaded_file.name)
        st.session_state[done_key] = True


def _source_rows(chat_id: str):
    """
    Combines the three places a source can come from into one list of
    (name, kind, chunk_count, detail):
      - indexed in ChromaDB            -> ready
      - failed during this session     -> failed (+ reason)
      - saved on disk, nothing indexed -> OCR required (scanned PDF)
    """
    library = list_ingested_books(chat_id)
    errors = st.session_state.get("source_errors", {}).get(chat_id, {})
    rows = [(name, "ready", count, "") for name, count in library.items()]
    for name in list_saved_files(chat_id):
        if name in library:
            continue
        if name in errors:
            rows.append((name, "failed", 0, errors[name]))
        else:
            if tesseract_available():
                rows.append((name, "ocr", 0, "Scanned PDF with no text layer. Press “Run OCR” below."))
            else:
                rows.append((name, "ocr", 0, f"Scanned PDF. Install OCR once: {INSTALL_HINT}"))
    for name, message in errors.items():
        if name not in library and name not in list_saved_files(chat_id):
            rows.append((name, "failed", 0, message))
    return rows, library


def _render_sources_section():
    chat_id = st.session_state["current_chat_id"]
    research = st.session_state.get("active_module") == "research_studio"
    noun = "paper" if research else "source"

    head_title, head_manage = st.columns([2, 3], vertical_alignment="center")
    with head_title:
        section_title("Papers" if research else "Sources")

    uploaded_files = st.file_uploader(
        "Add sources",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"uploader_{chat_id}",
        label_visibility="collapsed",
        help="PDF files, up to 200 MB each. Sources are private to this chat.",
    )
    st.markdown(
        f'<div class="psr-hint">PDF · up to 200 MB each · private to this chat'
        f'{" · add several papers to compare them" if research else ""}</div>',
        unsafe_allow_html=True,
    )

    if uploaded_files:
        _ingest_uploads(chat_id, uploaded_files)

    rows, library = _source_rows(chat_id)

    # Used by chat_ui.py to decide whether RAG retrieval should run
    st.session_state["current_chat_has_sources"] = len(library) > 0
    st.session_state["current_chat_source_count"] = len(library)

    with head_manage:
        if rows:
            with st.popover("Manage", use_container_width=True):
                st.caption(f"Remove a {noun} from this chat")
                for index, (name, _kind, _count, _detail) in enumerate(rows):
                    st.markdown(f'<div class="psr-source-name">{esc(name)}</div>', unsafe_allow_html=True)
                    if st.button("Remove", key=f"rm_{chat_id}_{index}", use_container_width=True):
                        _confirm_remove_source(chat_id, name)

    if not rows:
        st.markdown(f'<div class="psr-hint">No {noun}s yet. Add a PDF to start asking questions about it.</div>',
                    unsafe_allow_html=True)
        st.session_state.pop("research_focus", None)
        return

    for name, kind, count, detail in rows:
        meta = badge(kind)
        if kind == "ready":
            meta += f'<span class="psr-meta">{count} chunks</span>'
        detail_html = f'<div class="psr-meta" style="margin-top:3px">{esc(detail)}</div>' if detail else ""
        st.markdown(
            f'<div class="psr-source" title="{esc(name)}">'
            f'<div style="color:var(--psr-muted)">📄</div>'
            f'<div style="min-width:0"><div class="psr-source-name">{esc(name)}</div>'
            f'<div class="psr-source-meta">{meta}</div>{detail_html}</div></div>',
            unsafe_allow_html=True,
        )

    # Research Studio: optionally limit questions to some of the papers
    if research and len(library) > 1:
        names = list(library.keys())
        key = f"focus_{chat_id}"
        st.session_state[key] = [n for n in st.session_state.get(key, []) if n in names]
        st.multiselect("Ask about", names, key=key, placeholder="All papers",
                       help="Leave empty to search every paper in this chat.")
    st.session_state["research_focus"] = (
        st.session_state.get(f"focus_{chat_id}", []) if research else []
    )

    # Scanned files that haven't been OCR'd yet get a one-click button
    if tesseract_available():
        errors = st.session_state.setdefault("source_errors", {}).setdefault(chat_id, {})
        for index, (name, kind, _count, _detail) in enumerate(rows):
            if kind == "ocr":
                if st.button(f":material/document_scanner: Run OCR on {name}", key=f"ocr_{chat_id}_{index}",
                             use_container_width=True,
                             help="Reads the scanned pages with Tesseract (about 1–3 s per page)."):
                    _run_pipeline(name, errors, lambda progress, n=name: reingest_saved(n, chat_id, progress))
                    activity.log("ocr", name)
                    st.rerun()



# ------------------------------------------------------------ recent chats
def _render_recent_chats():
    section_title("Recent chats")
    chats = list_all_chats()
    current_id = st.session_state.get("current_chat_id")

    if not chats:
        st.markdown('<div class="psr-meta">No saved chats yet.</div>', unsafe_allow_html=True)
        return

    show_all = st.session_state.get("show_all_chats", False)
    visible = chats if show_all else chats[:RECENT_CHATS_COLLAPSED]

    for chat in visible:
        title = short_title(chat["preview"])
        when = time_ago(chat.get("updated_at", ""))
        section = MODULES.get(chat.get("module"), "")
        if section and chat.get("module") != "study_library":
            when = f"{section} · {when}" if when else section
        col_main, col_menu = st.columns([6, 1.4], vertical_alignment="center")
        with col_main:
            if chat["chat_id"] == current_id:
                st.markdown(
                    f'<div class="psr-chat-active" aria-current="true">'
                    f'<div class="psr-chat-title">{esc(title)}</div>'
                    f'<div class="psr-meta">Current chat · {esc(when)}</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                if st.button(f"{title}\n\n{when}" if when else title,
                             key=f"chat_{chat['chat_id']}", use_container_width=True):
                    st.session_state["current_chat_id"] = chat["chat_id"]
                    st.session_state["active_module"] = chat["module"]
                    loaded = load_chat(chat["chat_id"])
                    st.session_state["messages"] = loaded["messages"] if loaded else []
                    st.rerun()
        with col_menu:
            with st.popover(":material/more_horiz:", help="Chat actions", use_container_width=True):
                if st.button("Delete chat", key=f"del_{chat['chat_id']}", use_container_width=True):
                    _confirm_delete_chat(chat["chat_id"], title)

    if len(chats) > RECENT_CHATS_COLLAPSED:
        label = "Show fewer" if show_all else f"View all ({len(chats)})"
        if st.button(label, key="toggle_all_chats", use_container_width=True):
            st.session_state["show_all_chats"] = not show_all
            st.rerun()


# -------------------------------------------------------------------- main
def render_sidebar():
    """The Library panel: files for this chat + recent chats. Navigation lives in the top bar (app/ui/nav.py)."""
    with st.sidebar:
        st.markdown('<div class="psr-brand-name" style="margin:2px 0 2px">Library</div>'
                    '<div class="psr-brand-sub">Files for this chat and your recent chats.</div>',
                    unsafe_allow_html=True)

        if st.session_state.get("active_module") not in ("converter", "activity") and st.button(
                ":material/add: New chat", key="new_chat", use_container_width=True):
            st.session_state["current_chat_id"] = create_new_chat_id()
            st.session_state["messages"] = []
            st.rerun()

        st.divider()

        if st.session_state.get("active_module") in ("study_library", "research_studio", "practice"):
            _render_sources_section()
            st.divider()
        elif st.session_state.get("active_module") == "dataset_lab":
            render_datasets_section()
            st.divider()
        else:
            st.session_state["current_chat_has_sources"] = False
            st.session_state["current_chat_source_count"] = 0

        _render_recent_chats()

        st.markdown(
            f'<div class="psr-hint" style="margin-top:12px">Version {esc(APP_VERSION)}</div>',
            unsafe_allow_html=True,
        )
