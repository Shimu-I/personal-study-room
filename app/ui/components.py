"""
components.py
-------------
Tiny reusable UI helpers shared by the sidebar, chat and export panel.
All text that comes from user files/chats goes through esc() before it
is placed into HTML, so a weird filename can never break the page.
"""

import html
from datetime import datetime

import streamlit as st


def esc(value) -> str:
    """HTML-escape any value (filenames, chat titles) for safe display."""
    return html.escape(str(value), quote=True)


# Status badges always carry a symbol AND a word, so meaning never
# depends on colour alone.
_BADGES = {
    "ready": ("psr-ready", "✓", "Ready"),
    "processing": ("psr-neutral", "…", "Processing"),
    "failed": ("psr-error", "✕", "Failed"),
    "ocr": ("psr-warn", "⚠", "OCR required"),
}


def badge(kind: str) -> str:
    css, symbol, label = _BADGES[kind]
    return f'<span class="psr-badge {css}">{symbol} {label}</span>'


def time_ago(iso_string: str) -> str:
    """'2026-10-14T17:28:00' -> '3 h ago' / 'Oct 14'. Empty string if unknown."""
    try:
        then = datetime.fromisoformat(iso_string)
    except (ValueError, TypeError):
        return ""
    seconds = (datetime.now() - then).total_seconds()
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{int(seconds // 60)} min ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)} h ago"
    if seconds < 7 * 86400:
        return f"{int(seconds // 86400)} d ago"
    return then.strftime("%b %d")


def short_title(text: str, limit: int = 42) -> str:
    text = " ".join((text or "").split())
    if not text:
        return "New chat"
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def section_title(text: str):
    st.markdown(f'<div class="psr-section-title">{esc(text)}</div>', unsafe_allow_html=True)


# Outline "open book" mark used in the brand block (inline SVG, no files).
BRAND_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M2 5.5C4.5 4.2 8 4 12 6c4-2 7.5-1.8 10-.5V19c-2.5-1.3-6-1.5-10 .5-4-2-7.5-1.8-10-.5z"/>'
    '<path d="M12 6v13.5"/></svg>'
)
