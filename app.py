"""
app.py
------
Entry point for Personal Study Room.

Run this file with:  streamlit run app.py

This file only wires things together. All real logic lives in the
app/ package (sidebar.py, chat_ui.py, export_panel.py, ui/theme.py) so
app.py stays short and easy to read.
"""

import streamlit as st

from app.chat_history import create_new_chat_id
from app.chat_ui import (
    get_ollama_state,
    render_header,
    render_conversation,
    render_composer,
    handle_prompt,
)
from app.export_panel import render_export_panel
from app.llm.prompts import EXPLANATION_MODES
from app.sidebar import render_sidebar
from app import activity
from app.auth import require_password
from app.ui.activity_dashboard import render_activity_dashboard
from app.ui.converter import render_converter_workspace
from app.ui.practice import render_practice_workspace
from app.ui.nav import flush_library_toggle, flush_scroll_top, render_app_nav
from app.ui.site import is_site_page, render_about, render_docs, render_guide, render_home
from app.ui.dataset_lab import render_dataset_workspace
from app.ui.theme import inject_theme


# --- Page configuration (must be the first Streamlit call) ---
st.set_page_config(
    page_title="Personal Study Room",
    page_icon="app/static/blank.png",  # fully transparent: the browser tab shows no logo (a browser cannot have "none")
    layout="wide",
    initial_sidebar_state="collapsed",  # the Library panel opens from the top bar
)

# --- Initialize session state defaults on first load ---
if "active_module" not in st.session_state:
    st.session_state["active_module"] = "study_library"

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "current_chat_id" not in st.session_state or not st.session_state["current_chat_id"]:
    # Created eagerly: sources attach to a chat_id, so a chat needs one
    # before you can upload anything.
    st.session_state["current_chat_id"] = create_new_chat_id()

if "explanation_mode" not in st.session_state:
    st.session_state["explanation_mode"] = EXPLANATION_MODES[0]

inject_theme()
require_password()          # optional: only asks when PSR_PASSWORD is set (see app/auth.py)

# --- Home, Features and Manual are plain pages with NO sidebar (see app/ui/site.py) ---
st.session_state.setdefault("page", "home")
if is_site_page():
    flush_scroll_top()
    {"home": render_home, "guide": render_guide, "docs": render_docs, "about": render_about}[st.session_state["page"]]()
    st.stop()

# --- Library panel (closed by default) + top navigation bar ---
render_sidebar()
flush_scroll_top()
render_app_nav()
flush_library_toggle()

# Record that you are working in this section (see app/activity.py)
activity.touch(st.session_state.get("active_module", "study_library"))

# --- Activity dashboard has no chat either ---
if st.session_state.get("active_module") == "activity":
    render_activity_dashboard()
    st.stop()

# --- Practice (flashcards) has no chat either ---
if st.session_state.get("active_module") == "practice":
    render_practice_workspace()
    st.stop()

# --- Converter has no chat: it is a single-page tool ---
if st.session_state.get("active_module") == "converter":
    st.markdown('<h1 class="psr-page-title">Converter</h1>'
                '<div class="psr-page-sub">Turn PDF and Word files into clean Markdown.</div>',
                unsafe_allow_html=True)
    render_converter_workspace()
    st.stop()

# --- Center (conversation) + right (export/settings) ---
ollama = get_ollama_state()

# The composer is called at top level (not inside a column) so Streamlit
# pins it to the bottom. It runs first so we know whether a question is
# about to be answered — then the welcome screen is skipped.
prompt = render_composer(ollama)

main_col, export_col = st.columns([2.7, 1], gap="large")

with main_col:
    render_header(ollama)
    if st.session_state.get("active_module") == "dataset_lab":
        render_dataset_workspace()
    render_conversation(ollama, answering=bool(prompt))

# Drawn before the answer streams so the panel doesn't vanish while the
# model is writing; handle_prompt() re-runs the app when it finishes, which
# refreshes it with the new messages.
with export_col:
    render_export_panel()

if prompt:
    with main_col:
        handle_prompt(prompt, ollama)
