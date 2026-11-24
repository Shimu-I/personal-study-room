"""
hero3d.py
---------
The interactive 3D picture on the Home page, drawn with three.js.

What you see: pages floating around a lavender "question" orb. Click a page and
the three closest passages fly to the front (like the app finding the pages that
answer a question). It is decoration only; no data leaves your computer.

How it works (simple on purpose)
    app/static/three.min.js    three.js r149 (MIT licence), kept in the project so it works offline
    app/static/hero3d.html     the scene; contains a /*THREE_JS*/ placeholder
    render_hero3d()            reads both files, joins them and shows them with components.html
If a file is missing or the browser has no WebGL, a plain message is shown instead.
"""

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

STATIC = Path(__file__).resolve().parent.parent / "static"
PLACEHOLDER = "/*THREE_JS*/"


@st.cache_resource(show_spinner=False)
def _page_html() -> str:
    """Build the full HTML once per server run (three.js is ~600 KB, so we do not re-read it every rerun)."""
    template = (STATIC / "hero3d.html").read_text(encoding="utf-8")
    library = (STATIC / "three.min.js").read_text(encoding="utf-8")
    # Guard against a stray closing tag inside the library breaking the page.
    return template.replace(PLACEHOLDER, library.replace("</script", "<\\/script"))


def render_hero3d(height: int = 440):
    try:
        html = _page_html()
    except OSError:
        st.markdown('<div class="psr-meta">The 3D picture could not be loaded (app/static files missing).</div>',
                    unsafe_allow_html=True)
        return
    components.html(html, height=height)
    st.markdown('<div class="psr-meta" style="text-align:center;margin-top:6px">'
                'Click a page: the three closest passages fly forward, like an answer with its sources.</div>',
                unsafe_allow_html=True)
