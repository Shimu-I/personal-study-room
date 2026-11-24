"""
chat_ui.py
----------
The center workspace: header (section name, live Ollama status, model,
Clear chat), the conversation (or a welcome state), the composer, and
the streaming answer pipeline.

app.py calls these in this order so the composer stays pinned to the
bottom of the page (Streamlit only pins st.chat_input when it is NOT
inside a column):

    with main_col: render_header(...); render_conversation(...)
    prompt = render_composer(...)              # top level
    with main_col: handle_prompt(prompt, ...)  # streams into the column

Backend behaviour is unchanged from Phase 3.7: retrieval scoped to this
chat's sources, excerpts injected next to the question, trimmed history,
streaming from Ollama. New in 3.8: the visible Stop button (clicking it
interrupts the run; whatever was already written is kept), welcome
screen with suggested prompts, and clear connection/error states.
"""

import time

import streamlit as st

from app.ui.nav import library_button

from app import activity
from app.llm.model_choice import active_model

from app.chat_history import save_chat, delete_chat
from app.config import TOP_K_CHUNKS, MAX_HISTORY_MESSAGES, RESEARCH_TOP_K
from app.llm.ollama_client import (
    check_ollama_status,
    is_model_available,
    stream_chat_response,
)
from app.llm.prompts import build_system_prompt, build_augmented_user_message, build_dataset_user_message
from app.ui.dataset_lab import dataset_context
from app.rag.embeddings import embed_query
from app.rag.vector_store import query_similar, query_hybrid, get_opening_chunks, query_per_book, list_ingested_books
from app.export_panel import render_export_popover
from app.ui.components import esc
from app.ui.source_viewer import open_source

# Words that signal an "overview" question ("what is this PDF about?").
# Those have no keywords to match, so we fetch each source's opening
# pages instead of (or in addition to) similarity search.
OVERVIEW_HINTS = (
    "about", "summar", "overview", "what is this", "what's this",
    "tell me what", "explain this", "what does this", "describe this",
    "main idea", "what is written", "read this", "read the",
)

MODULE_INFO = {
    "study_library": ("Study Library", "Ask questions about the PDFs in this chat's Sources."),
    "research_studio": ("Research Studio", "Ask across several research papers at once — every paper is cited."),
    "converter": ("Converter", "Turn PDF and Word files into clean Markdown."),
    "dataset_lab": ("Dataset Lab", "Explore tables and images, check data quality, get machine-learning advice."),
}

# (label, prompt text, needs an uploaded source?)
SUGGESTED_PROMPTS = [
    ("Summarize my uploaded PDF", "Summarize my uploaded PDF in a few clear points.", True),
    ("Explain this topic simply", "Explain the main topic of my document in simple terms.", True),
    ("Generate exam questions", "Generate 5 exam-style questions from my uploaded notes.", True),
    ("Compare two research papers", "Compare the uploaded research papers: methods, results and limitations.", True),
]


RESEARCH_PROMPTS = [
    ("Summarize each paper", "Summarize each paper separately: problem, method and main result.", True),
    ("Compare methods", "Compare the methods used in these papers. Name each paper.", True),
    ("Datasets & metrics", "List the datasets and evaluation metrics each paper uses. Write 'not stated' if missing.", True),
    ("Limitations & future work", "What limitations and future work does each paper mention?", True),
]

DATASET_PROMPTS = [
    ("Explain this dataset", "Explain this dataset in simple words: what each column means and what it could be used for.", True),
    ("What to clean first?", "What data-quality problems should I fix first, and how?", True),
    ("Which column to predict?", "Which column would make the best prediction target, and why?", True),
    ("Which model to start with?", "Which machine-learning model should I start with for this data, and what steps come before it?", True),
]

# Words that mean "look at every paper" rather than one topic
COMPARE_HINTS = ("compar", "differ", "each paper", "every paper", "all papers",
                 "versus", " vs ", "contrast", "similar")


def _avatar(role: str) -> str:
    return ":material/person:" if role == "user" else ":material/auto_awesome:"


def _is_overview_question(text: str) -> bool:
    lowered = text.lower()
    return any(hint in lowered for hint in OVERVIEW_HINTS)


# ------------------------------------------------------------ connection
def get_ollama_state() -> dict:
    """
    Real connection state (checked on every run, never hard-coded):
      {"state": "ok"|"no_model"|"offline", "model": ..., "detail": ...}
    """
    model_name = active_model()
    status = check_ollama_status()
    if not status["running"]:
        return {"state": "offline", "model": model_name, "detail": status["error"]}
    if not is_model_available(model_name):
        return {
            "state": "no_model",
            "model": model_name,
            "detail": f"Ollama is running, but `{model_name}` isn't pulled yet. "
                      f"Run `ollama pull {model_name}` in a terminal, then refresh.",
        }
    return {"state": "ok", "model": model_name, "detail": ""}


def _pill(ollama: dict) -> str:
    if ollama["state"] == "ok":
        return f'<span class="psr-pill ok"><span class="dot"></span>Connected · {esc(ollama["model"])}</span>'
    if ollama["state"] == "no_model":
        return f'<span class="psr-pill warn"><span class="dot"></span>Model missing · {esc(ollama["model"])}</span>'
    return '<span class="psr-pill err"><span class="dot"></span>Ollama offline</span>'


# ---------------------------------------------------------------- dialogs
@st.dialog("Clear this conversation?")
def _confirm_clear_chat():
    st.caption("Removes the messages from this chat. Your uploaded sources are kept.")
    col_cancel, col_clear = st.columns(2)
    if col_cancel.button("Cancel", use_container_width=True):
        st.rerun()
    if col_clear.button("Clear chat", type="primary", use_container_width=True):
        delete_chat(st.session_state["current_chat_id"])
        st.session_state["messages"] = []
        st.rerun()


# ----------------------------------------------------------------- header
def render_header(ollama: dict):
    module = st.session_state.get("active_module", "study_library")
    title, subtitle = MODULE_INFO.get(module, ("Chat", ""))

    col_title, col_status, col_export, col_clear = st.columns(
        [4.6, 3.6, 2.2, 2.4], vertical_alignment="center"
    )
    with col_title:
        st.markdown(f'<h1 class="psr-page-title">{esc(title)}</h1>', unsafe_allow_html=True)
    with col_status:
        st.markdown(_pill(ollama), unsafe_allow_html=True)
    with col_export:
        render_export_popover()  # only visible on narrow screens (see theme.css)
    with col_clear:
        if st.button(":material/delete_sweep: Clear chat", key="clear_chat",
                     use_container_width=True,
                     disabled=not st.session_state.get("messages")):
            _confirm_clear_chat()
    st.markdown(f'<div class="psr-page-sub">{esc(subtitle)}</div>', unsafe_allow_html=True)

    if ollama["state"] == "offline":
        st.error(f"**Ollama isn't running.** {ollama['detail']}\n\nStart it with `ollama serve`, then refresh this page.")
    elif ollama["state"] == "no_model":
        st.warning(ollama["detail"])


# ----------------------------------------------------------- conversation
def _recover_stopped_reply():
    """
    If the user pressed Stop (which interrupts the run mid-stream), keep
    the partial answer that was already written instead of losing it.
    """
    partial = st.session_state.pop("_partial_reply", None)
    messages = st.session_state.get("messages", [])
    if not partial or not partial.get("text") or not messages:
        return
    if partial.get("chat_id") != st.session_state.get("current_chat_id"):
        return
    if messages[-1]["role"] != "user":
        return
    messages.append({
        "role": "assistant",
        "content": partial["text"] + "\n\n*— generation stopped*",
        "sources": partial.get("sources", []),
        "source_refs": partial.get("refs", []),
    })
    save_chat(
        chat_id=st.session_state["current_chat_id"],
        messages=messages,
        module=st.session_state.get("active_module", "study_library"),
    )


def _render_welcome(ollama: dict):
    has_sources = st.session_state.get("current_chat_has_sources", False)
    module = st.session_state.get("active_module", "study_library")
    research = module == "research_studio"
    dataset = module == "dataset_lab"
    st.markdown(
        '<div class="psr-empty"><h2>'
        + ("Which papers are you reading?" if research else "What data are you exploring?" if dataset else "What would you like to study today?")
        + "</h2><p>Ask a question below, or start with one of these.</p></div>",
        unsafe_allow_html=True,
    )
    if module not in ("study_library", "research_studio", "dataset_lab"):
        return
    if not has_sources:
        where = "**Papers**" if research else "**Datasets**" if dataset else "**Sources**"
        st.caption(f"Add {'data' if dataset else 'a PDF'} in {where} to enable these suggestions.")
        library_button(f":material/folder_open: Open Library to add {'data' if dataset else 'a PDF'}", "welcome_library")
    cols = st.columns(2)
    prompts = RESEARCH_PROMPTS if research else DATASET_PROMPTS if dataset else SUGGESTED_PROMPTS
    for index, (label, prompt, needs_source) in enumerate(prompts):
        disabled = ollama["state"] != "ok" or (needs_source and not has_sources)
        with cols[index % 2]:
            if st.button(label, key=f"suggest_{index}", use_container_width=True, disabled=disabled):
                st.session_state["pending_prompt"] = prompt
                st.rerun()


def render_conversation(ollama: dict, answering: bool = False):
    _recover_stopped_reply()
    messages = st.session_state.get("messages", [])

    if not messages:
        if not answering:  # while a first question is being answered, skip the welcome screen
            _render_welcome(ollama)
        return

    chat_id = st.session_state.get("current_chat_id")
    for index, msg in enumerate(messages):
        with st.chat_message(msg["role"], avatar=_avatar(msg["role"])):
            if msg.get("error"):
                st.error(msg["content"])
            else:
                st.markdown(msg["content"])
            refs = msg.get("source_refs")
            if refs:
                # Phase 4: each citation is a button that opens the PDF page
                with st.expander(f"Sources ({len(refs)}) — click to open the page"):
                    for ref_index, ref in enumerate(refs):
                        pages = (f"p.{ref['page_start']}" if ref["page_start"] == ref["page_end"]
                                 else f"pp.{ref['page_start']}-{ref['page_end']}")
                        label = f":material/open_in_new: {ref['book']} · {pages}"
                        if st.button(label, key=f"cite_{chat_id}_{index}_{ref_index}",
                                     use_container_width=True,
                                     help=f"{ref.get('chapter') or 'No chapter'} — open this page"):
                            open_source(chat_id, ref)
            elif msg.get("sources"):  # older saved chats: plain text citations
                with st.expander(f"Sources ({len(msg['sources'])})"):
                    for src in msg["sources"]:
                        st.markdown(f"- {src}")


# --------------------------------------------------------------- composer
def render_composer(ollama: dict):
    """Top-level chat input. Returns the text to send (typed or suggested)."""
    module = st.session_state.get("active_module", "study_library")
    placeholder = {
        "study_library": "Ask a question about your documents...",
        "research_studio": "Ask a question about your papers...",
        "dataset_lab": "Ask a question about your data...",
    }.get(module, "Ask a question...")
    if ollama["state"] != "ok":
        placeholder = "Fix the Ollama connection to chat"

    typed = st.chat_input(placeholder, disabled=ollama["state"] != "ok")
    pending = st.session_state.pop("pending_prompt", None)
    return typed or pending


# ----------------------------------------------------------- answer flow
def _retrieve(user_input: str, chat_id: str) -> list:
    """Same retrieval as Phase 3.7: scoped to THIS chat's sources."""
    module = st.session_state.get("active_module")
    if module not in ("study_library", "research_studio"):
        return []
    if not st.session_state.get("current_chat_has_sources"):
        return []
    if module == "research_studio":
        return _retrieve_research(user_input, chat_id)

    with st.spinner("Searching this chat's sources..."):
        if _is_overview_question(user_input):
            chunks = get_opening_chunks(chat_id, chunks_per_book=2)
            extra = query_similar(embed_query(user_input), chat_id=chat_id, n_results=TOP_K_CHUNKS)
            seen = {(c["book"], c["page_start"], c["page_end"]) for c in chunks}
            for c in extra:
                if len(chunks) >= TOP_K_CHUNKS:
                    break
                if (c["book"], c["page_start"], c["page_end"]) not in seen:
                    chunks.append(c)
            return chunks
        return query_hybrid(user_input, embed_query(user_input), chat_id=chat_id, n_results=TOP_K_CHUNKS)


def _retrieve_research(user_input: str, chat_id: str) -> list:
    """
    Research Studio retrieval. Works on the papers chosen in "Ask about"
    (or all of them). When the question compares papers, or there are only
    a few papers, every paper contributes at least its best excerpt, so no
    paper is silently left out of the answer.
    """
    papers = list(list_ingested_books(chat_id).keys())
    focus = [p for p in st.session_state.get("research_focus", []) if p in papers]
    scope = focus or papers

    with st.spinner("Searching your papers..."):
        query_vec = embed_query(user_input)
        lowered = user_input.lower()
        wants_all = any(h in lowered for h in COMPARE_HINTS)
        if _is_overview_question(user_input) or (wants_all and len(scope) > 1):
            # one opening/overview excerpt per paper for "summarize" questions
            chunks = get_opening_chunks(chat_id, chunks_per_book=1, books=scope) \
                if _is_overview_question(user_input) else []
            seen = {(c["book"], c["page_start"], c["page_end"]) for c in chunks}
            have = {c["book"] for c in chunks}
            missing = [p for p in scope if p not in have]
            for c in query_per_book(query_vec, chat_id, missing, per_book=1):
                if (c["book"], c["page_start"], c["page_end"]) not in seen:
                    chunks.append(c)
            return chunks[:max(RESEARCH_TOP_K, len(scope))] if len(scope) <= 6 else chunks[:RESEARCH_TOP_K]

        best = query_hybrid(user_input, query_vec, chat_id=chat_id, n_results=RESEARCH_TOP_K, books=scope or None)
        # make sure a small set of papers are all represented
        if 1 < len(scope) <= RESEARCH_TOP_K:
            have = {c["book"] for c in best}
            for c in query_per_book(query_vec, chat_id, [p for p in scope if p not in have], per_book=1):
                best = best[:RESEARCH_TOP_K - 1] + [c] if len(best) >= RESEARCH_TOP_K else best + [c]
        return best


def _source_labels(chunks: list) -> list:
    labels = []
    for chunk in chunks:
        pages = (
            f"p.{chunk['page_start']}" if chunk["page_start"] == chunk["page_end"]
            else f"pp.{chunk['page_start']}-{chunk['page_end']}"
        )
        labels.append(f"**{chunk['book']}** — {chunk['chapter']}, {pages}")
    return labels


def _source_refs(chunks: list) -> list:
    """
    Structured citations (used by the clickable viewer). `snippet` is the
    start of the excerpt the AI was given, kept short so saved chats stay small.
    Duplicate (book, pages) entries are merged.
    """
    refs, seen = [], set()
    for chunk in chunks:
        key = (chunk["book"], chunk["page_start"], chunk["page_end"])
        if key in seen:
            continue
        seen.add(key)
        refs.append({
            "book": chunk["book"], "chapter": chunk["chapter"],
            "page_start": chunk["page_start"], "page_end": chunk["page_end"],
            "snippet": chunk["text"][:500],
        })
    return refs


def handle_prompt(user_input: str, ollama: dict):
    if ollama["state"] != "ok":
        return

    chat_id = st.session_state["current_chat_id"]
    module = st.session_state.get("active_module", "study_library")
    messages = st.session_state["messages"]
    activity.log("question", user_input, section=module)
    started = time.time()

    # 1. Show and store the user's message
    messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar=_avatar("user")):
        st.markdown(user_input)

    # 2. Retrieve excerpts, build the prompt (system = tone only)
    retrieved = _retrieve(user_input, chat_id)
    labels = _source_labels(retrieved)
    refs = _source_refs(retrieved)
    system_prompt = build_system_prompt(st.session_state.get("explanation_mode", "Student"), module)
    previous = [m for m in messages[:-1] if not m.get("error")][-MAX_HISTORY_MESSAGES:]
    ollama_messages = [{"role": m["role"], "content": m["content"]} for m in previous]
    ollama_messages.append(
        {"role": "user", "content": (
            build_dataset_user_message(user_input, dataset_context(chat_id)
                                       if st.session_state.get("current_chat_has_sources") else "")
            if module == "dataset_lab"
            else build_augmented_user_message(user_input, retrieved, module))}
    )

    # 3. Stream the answer. The Stop button is a normal Streamlit button:
    #    clicking it re-runs the app, which interrupts this loop. The text
    #    written so far lives in "_partial_reply" and is rescued by
    #    _recover_stopped_reply() on the next run.
    with st.chat_message("assistant", avatar=_avatar("assistant")):
        answer_box = st.empty()
        stop_box = st.empty()
        stop_box.button(":material/stop_circle: Stop generating", key=f"stop_{len(messages)}")

        text = ""
        st.session_state["_partial_reply"] = {"chat_id": chat_id, "text": "", "sources": labels, "refs": refs}
        answer_box.markdown("Thinking…")
        for piece in stream_chat_response(
            messages=ollama_messages, system_prompt=system_prompt, model=active_model()
        ):
            text += piece
            st.session_state["_partial_reply"]["text"] = text
            answer_box.markdown(text + "▌")
        stop_box.empty()

        is_error = text.startswith("⚠️")
        if is_error:
            answer_box.error(text)
        else:
            answer_box.markdown(text)
            if labels:
                with st.expander(f"Sources ({len(labels)})"):
                    for label in labels:
                        st.markdown(f"- {label}")

    st.session_state.pop("_partial_reply", None)
    activity.log("answer", f"{len(labels)} source(s)" + (" · failed" if is_error else ""),
                 section=module, seconds=time.time() - started)
    messages.append({
        "role": "assistant", "content": text,
        "sources": [] if is_error else labels, "error": is_error,
        "source_refs": [] if is_error else refs,
    })

    # 4. Persist so the chat survives restarts
    save_chat(chat_id=chat_id, messages=messages, module=module)

    # 5. Re-run once so the sidebar (Recent chats) and the export panel,
    #    which were drawn before this answer existed, pick up the new chat.
    st.rerun()
