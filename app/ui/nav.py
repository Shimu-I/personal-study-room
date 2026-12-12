"""
nav.py
------
The top navigation bar INSIDE the workspace (there is no permanent left sidebar).

    [Study Room]  Study Library · Research · Datasets · Converter · Practice · Activity   Guide · Library

"Library" opens a slide-in panel (Streamlit's own sidebar, closed by default) that
holds the files you added to this chat (Sources / Papers / Datasets) and your recent chats.
It is opened with a tiny script because Streamlit has no Python call for it.
"""

import streamlit as st
import streamlit.components.v1 as components

from app.chat_history import create_new_chat_id

# key -> short label for the top bar
APP_SECTIONS = {
    "study_library": "Study Library",
    "research_studio": "Research",
    "dataset_lab": "Datasets",
    "converter": "Converter",
    "practice": "Practice",
    "activity": "Activity",
}


def run_script(js: str):
    """Runs a small script in the parent page (used for scrolling and for the Library panel)."""
    components.html(f"<script>{js}</script>", height=0)


_TOGGLE_JS = """
setTimeout(function () {
  var d = window.parent.document;
  var sb = d.querySelector('[data-testid="stSidebar"]');
  var open = sb && sb.getAttribute('aria-expanded') === 'true';
  var btn = open
    ? (d.querySelector('[data-testid="stSidebarCollapseButton"] button') || d.querySelector('[data-testid="stSidebarHeader"] button'))
    : (d.querySelector('[data-testid="stSidebarCollapsedControl"] button') || d.querySelector('[data-testid="collapsedControl"] button'));
  if (btn) { btn.click(); }
}, 150);
"""


def flush_scroll_top():
    """After a page change, start at the top (on phones Streamlit otherwise keeps the old scroll position)."""
    if st.session_state.pop("_to_top", False):
        # Repeated a few times: Streamlit scrolls a page with a chat box to its bottom a moment after drawing it,
        # which would hide the title behind the fixed top bar.
        run_script("""[120, 500, 1200].forEach(function (ms) { setTimeout(function () {
          var d = window.parent.document, m = d.querySelector('.main') || d.querySelector('[data-testid="stMain"]');
          if (m) { m.scrollTo(0, 0); } window.parent.scrollTo(0, 0);
        }, ms); });""")


def library_button(label: str, key: str, **kwargs):
    """A button that opens / closes the Library panel."""
    if st.button(label, key=key, **kwargs):
        st.session_state["_toggle_library"] = st.session_state.get("_toggle_library", 0) + 1
        st.rerun()


def flush_library_toggle():
    """Call once per run, after the page is drawn: opens the panel if a button asked for it."""
    count = st.session_state.pop("_toggle_library", 0)
    if count:
        run_script(f"/* {count} */" + _TOGGLE_JS)


def render_app_nav():
    current = st.session_state.get("active_module", "study_library")
    widths = [1.9] + [1.5, 1.2, 1.2, 1.3, 1.2, 1.2] + [0.9, 1.15]
    cols = st.columns(widths, vertical_alignment="center")

    cols[0].markdown('<span class="psr-appnav"></span>', unsafe_allow_html=True)
    if cols[0].button(":material/home: Study Room", key="nav_brand", use_container_width=True,
                      help="Back to the Home page"):
        st.session_state["page"] = "home"
        st.session_state["_to_top"] = True
        st.rerun()
    for col, (key, label) in zip(cols[1:7], APP_SECTIONS.items()):
        if col.button(label, key=f"nav_{key}", use_container_width=True,
                      type="primary" if key == current else "secondary"):
            if key != current:
                st.session_state["_to_top"] = True
                st.session_state["active_module"] = key
                st.session_state["current_chat_id"] = create_new_chat_id()
                st.session_state["messages"] = []
            st.rerun()
    if cols[7].button("Guide", key="nav_guide", use_container_width=True, help="Open the user guide"):
        st.session_state["page"] = "guide"
        st.session_state["_to_top"] = True
        st.rerun()
    with cols[8]:
        library_button(":material/folder_open: Library", "nav_library", use_container_width=True,
                       help="Your files for this chat and your recent chats")
