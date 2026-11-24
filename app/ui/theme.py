"""
theme.py
--------
Loads styles/theme.css and injects it into the page. Called once per
run from app.py. If the CSS file is missing the app still works (it just
falls back to the base dark theme from .streamlit/config.toml).
"""

import os
import streamlit as st

CSS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "styles",
    "theme.css",
)


def inject_theme():
    try:
        with open(CSS_PATH, "r", encoding="utf-8") as f:
            css = f.read()
    except OSError:
        return
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
