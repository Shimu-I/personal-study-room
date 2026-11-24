"""
export_panel.py
----------------
Right-hand panel: Export (Markdown / Word / PDF / Excel as four compact rows), Chat settings, and Quick tips. Export logic itself is unchanged
(app/export/chat_export.py); this file only presents it.

Button states are explicit:
  Markdown  -> Download (instant, nothing to generate)
  Others    -> Generate -> (spinner) -> Download
A Download button only exists once a real file has been built from the
CURRENT conversation. The cache key includes a fingerprint of the
messages, so a file built earlier is never offered after the chat grew.
"""

import hashlib
import json

import streamlit as st

from app import activity
from app.llm.model_choice import active_model

from app.config import APP_VERSION, TOP_K_CHUNKS
from app.export.chat_export import (
    make_export_title,
    build_markdown,
    build_docx_bytes,
    build_pdf_bytes,
    build_xlsx_bytes,
)
from app.llm.prompts import EXPLANATION_MODES
from app.ui.review_dialog import render_review_card

# key, material icon, name, tooltip, extension, mime
FORMATS = {
    "docx": ("description", "Word", "Editable Word document (.docx)", "docx",
             "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    "pdf": ("picture_as_pdf", "PDF", "Read-only document (.pdf)", "pdf", "application/pdf"),
    "xlsx": ("table_chart", "Excel", "Spreadsheet, one row per message (.xlsx)", "xlsx",
             "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
}
BUILDERS = {"docx": build_docx_bytes, "pdf": build_pdf_bytes, "xlsx": build_xlsx_bytes}


def _fingerprint(messages) -> str:
    return hashlib.md5(json.dumps(messages, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:10]


def _name_and_action_slot(label_md: str, inline: bool):
    """
    Draws a format's name and returns the place to put its button.
    inline=True : name on the left, button on the right (right-hand panel)
    inline=False: name above the button, no st.columns (Streamlit only
                  allows one level of nested columns, and the header
                  popover already sits inside columns)
    """
    if inline:
        # Wide screens: the label sits above its button. With the larger text a
        # side-by-side row was too narrow and the two overlapped.
        st.markdown(label_md)
        return st.container()
    st.markdown(label_md)
    return st.container()


def _markdown_card(messages, title, safe_name, fingerprint, chat_id, enabled, suffix=""):
    with st.container(border=True):
        with _name_and_action_slot("**:material/article: Markdown**", suffix == ""):
            st.download_button(
                "Download",
                data=build_markdown(messages, title).encode("utf-8") if enabled else b"",
                file_name=f"{safe_name}.md", mime="text/markdown",
                key=f"dl_markdown_{chat_id}_{fingerprint}{suffix}", use_container_width=True,
                on_click=activity.log, args=("export", f"chat {safe_name}.md"),
                type="primary", disabled=not enabled, help="Plain-text Markdown (.md)",
            )


def _generated_card(key, messages, title, safe_name, fingerprint, chat_id, enabled, suffix=""):
    icon, name, tooltip, ext, mime = FORMATS[key]
    cache_key = f"export_{chat_id}_{key}_{fingerprint}"
    error_key = f"export_err_{chat_id}_{key}_{fingerprint}"

    with st.container(border=True):
        with _name_and_action_slot(f"**:material/{icon}: {name}**", suffix == ""):
            if cache_key in st.session_state:
                st.download_button(
                    "Download", data=st.session_state[cache_key],
                    file_name=f"{safe_name}.{ext}", mime=mime,
                    key=f"dl_{cache_key}{suffix}", use_container_width=True, type="primary", help=tooltip,
                    on_click=activity.log, args=("export", f"chat {safe_name}.{ext}"),
                )
            elif st.button("Generate", key=f"gen_{cache_key}{suffix}", use_container_width=True,
                           disabled=not enabled, help=tooltip):
                with st.spinner(f"Building {name} file…"):
                    try:
                        st.session_state[cache_key] = BUILDERS[key](messages, title)
                        st.session_state.pop(error_key, None)
                    except Exception as exc:
                        st.session_state[error_key] = str(exc)[:160]
                st.rerun()
    if error_key in st.session_state:
        st.error(f"Couldn't build the {name} file: {st.session_state[error_key]}")


def _sync_mode_from_narrow():
    st.session_state["explanation_mode"] = st.session_state["explanation_mode_narrow"]


def _sync_mode_from_panel():
    st.session_state["explanation_mode_narrow"] = st.session_state["explanation_mode"]


def _export_state():
    chat_id = st.session_state.get("current_chat_id", "none")
    messages = [m for m in st.session_state.get("messages", []) if not m.get("error")]
    enabled = len(messages) > 0
    if enabled:
        title = make_export_title(messages)
        safe_name = "".join(c if c.isalnum() or c in " -_" else "" for c in title).strip() or "chat"
        fingerprint = _fingerprint(messages)
    else:
        title, safe_name, fingerprint = "", "chat", "empty"
    return chat_id, messages, enabled, title, safe_name, fingerprint


def _export_cards(suffix: str = ""):
    render_review_card(suffix)  # Research Studio only
    chat_id, messages, enabled, title, safe_name, fingerprint = _export_state()
    if enabled:
        st.caption(f"{title} · {len(messages)} messages")
    else:
        st.caption("Start a conversation to enable export.")
    _markdown_card(messages, title, safe_name, fingerprint, chat_id, enabled, suffix)
    for fmt_key in ("docx", "pdf", "xlsx"):
        _generated_card(fmt_key, messages, title, safe_name, fingerprint, chat_id, enabled, suffix)


def render_export_popover():
    """
    Header "Export" menu for tablet/phone widths. At those widths
    theme.css hides the right-hand panel and shows this instead, so the
    conversation stays the main view. (Hidden on large screens.)
    """
    st.markdown('<div class="psr-narrow-only"></div>', unsafe_allow_html=True)
    with st.popover(":material/ios_share: Export", use_container_width=True):
        _export_cards(suffix="_pop")
        if "explanation_mode_narrow" not in st.session_state:
            st.session_state["explanation_mode_narrow"] = st.session_state.get(
                "explanation_mode", EXPLANATION_MODES[0])
        st.selectbox(
            "Explanation mode", EXPLANATION_MODES, key="explanation_mode_narrow",
            on_change=_sync_mode_from_narrow,
            help="Changes the tone and depth of answers. Applies to your next question.",
        )


def render_export_panel():
    """Right-hand panel for large screens: Export + Chat settings + tips."""
    st.markdown('<div class="psr-right-panel"></div>', unsafe_allow_html=True)
    st.markdown("### Export")
    _export_cards()

    # ---- Chat settings (only options that really exist in the backend) ----
    with st.expander("Chat settings"):
        st.selectbox(
            "Explanation mode", EXPLANATION_MODES, key="explanation_mode",
            on_change=_sync_mode_from_panel,
            help="Changes the tone and depth of answers. Applies to your next question.",
        )
        st.caption(f"Model: `{active_model()}` · Excerpts per question: {TOP_K_CHUNKS}")
        st.caption(f"Model and retrieval size are set in `app/config.py`. App {APP_VERSION}.")

    # ---- Quick tips ----
    module = st.session_state.get("active_module")
    if module == "dataset_lab":
        tip = ("• Add data in <b>Datasets</b>, then open the <b>Data explorer</b>.<br>"
               "• Numbers in the explorer are exact; model tips are rules, not guarantees.")
    elif module == "research_studio":
        tip = ("• Add papers in <b>Papers</b>, then ask or build the literature review.<br>"
               "• Check the cited pages before relying on an answer.")
    else:
        tip = ("• Add PDFs in <b>Sources</b>, then ask about them.<br>"
               "• Check the cited pages before relying on an answer.")
    st.markdown(
        '<div class="psr-tips"><div class="psr-section-title" style="margin-top:6px">Quick tips</div>'
        f'<div class="psr-tip">{tip}</div></div>',
        unsafe_allow_html=True,
    )
