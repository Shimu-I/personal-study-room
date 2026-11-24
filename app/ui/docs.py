"""
docs.py
-------
The Documentation page: a table of contents on the left, one section at a time on the right,
Previous / Next buttons, and a search box that looks through every section.
The text itself lives in docs_content.py.
"""

import re

import streamlit as st

from app.config import AUTHOR_NAME, GITHUB_URL
from app.ui.components import esc
from app.ui.diagrams import architecture_svg, dataflow_svg
from app.ui.docs_content import SECTIONS

DIAGRAMS = {"architecture": (architecture_svg, "Overall architecture: the browser, the Streamlit app and its packages, local storage and Ollama."),
            "dataflow": (dataflow_svg, "Data flow: adding a file (top row) and asking a question (bottom row).")}


def credits_markdown() -> str:
    """Section 15 is built from config.py so it never shows a made-up name."""
    who = []
    if AUTHOR_NAME:
        who.append(f"[{AUTHOR_NAME}]({GITHUB_URL})" if GITHUB_URL else AUTHOR_NAME)
    people = "- " + who[0] + ": design, development and testing (built with Claude as a coding assistant)" if who else (
        "- No name is set yet. Fill in `AUTHOR_NAME` and `GITHUB_URL` in `app/config.py` and they will appear here and in the footer.")
    repo = f"\n**Repository:** <{GITHUB_URL}>\n" if GITHUB_URL else ""
    return f"""
**Contributors**

{people}
{repo}
**Contribution guidelines.** No contribution process is defined yet. If you publish the project, add one (for example: open an issue first,
run `./run_tests.sh`, keep the code commented for beginners).

**License.** MIT. The full text is in the `LICENSE` file in the project folder. Third-party packages keep their own licences (see References).
"""


def section_text(section: dict) -> str:
    """All the text of a section (used by search)."""
    parts = [section["title"]]
    for block in section["blocks"]:
        if block[0] == "md":
            parts.append(credits_markdown() if block[1] == "__CREDITS__" else block[1])
        elif block[0] == "code":
            parts.append(block[2])
    return "\n".join(parts)


def search(query: str, sections=SECTIONS) -> list:
    """[(section, snippet, hits)] for sections containing every word of the query, best first."""
    words = [w for w in re.findall(r"[\w\-\.]+", query.lower()) if w]
    if not words:
        return []
    found = []
    for sec in sections:
        text = section_text(sec)
        low = text.lower()
        if not all(w in low for w in words):
            continue
        hits = sum(low.count(w) for w in words) + (5 if all(w in sec["title"].lower() for w in words) else 0)
        pos = low.find(words[0])
        start = max(0, pos - 70)
        snippet = re.sub(r"[#*`|>_]", "", text[start:pos + 140]).replace("\n", " ").strip()
        found.append((sec, ("… " if start else "") + snippet + " …", hits))
    return sorted(found, key=lambda r: -r[2])


def _render_block(block, key_prefix: str):
    kind = block[0]
    if kind == "md":
        st.markdown(credits_markdown() if block[1] == "__CREDITS__" else block[1])
    elif kind == "code":
        st.code(block[2], language=block[1])
    elif kind == "diagram":
        make, caption = DIAGRAMS[block[1]]
        st.markdown(f'<div class="psr-diagram">{make()}</div>', unsafe_allow_html=True)
        st.caption(caption)
    elif kind == "action":
        from app.ui.site import go
        if st.button(block[1], key=f"{key_prefix}_act", type="primary"):
            go(block[2])


def _open(section_id: str):
    st.session_state["doc_section"] = section_id
    st.session_state.pop("doc_query", None)


def render_docs_body():
    ids = [s["id"] for s in SECTIONS]
    st.session_state.setdefault("doc_section", ids[0])
    if st.session_state["doc_section"] not in ids:
        st.session_state["doc_section"] = ids[0]
    by_id = {s["id"]: s for s in SECTIONS}

    toc, body = st.columns([1, 3.2], gap="large")
    with toc:
        query = st.text_input("Search the documentation", key="doc_query", placeholder="e.g. chunk, OCR, seed",
                              label_visibility="collapsed")
        st.markdown('<div class="psr-toc-title">Contents</div>', unsafe_allow_html=True)
        current = st.radio("Section", ids, key="doc_section", label_visibility="collapsed",
                           format_func=lambda i: f'{by_id[i]["num"]}  {by_id[i]["title"]}')

    with body:
        if query.strip():
            results = search(query)
            st.markdown(f"### Search results for “{esc(query.strip())}”")
            if not results:
                st.info("Nothing found. Try a shorter word, such as “OCR”, “chunk” or “password”.")
            for sec, snippet, _hits in results:
                st.markdown(f'**{sec["num"]} · {esc(sec["title"])}**  \n<span class="psr-meta">{esc(snippet)}</span>',
                            unsafe_allow_html=True)
                st.button(f"Open section {sec['num']}", key=f"doc_hit_{sec['id']}", on_click=_open, args=(sec["id"],))
            return
        sec = by_id[current]
        st.markdown(f'<div class="psr-doc-kicker">{esc(sec["group"])} · Section {sec["num"]} of {len(SECTIONS)}</div>'
                    f'<h2 class="psr-doc-title">{esc(sec["title"])}</h2>', unsafe_allow_html=True)
        for i, block in enumerate(sec["blocks"]):
            _render_block(block, f"{sec['id']}_{i}")
        idx = ids.index(current)
        prev_col, next_col = st.columns(2)
        if idx > 0:
            prev_col.button(f"← {SECTIONS[idx - 1]['title']}", key="doc_prev", use_container_width=True,
                            on_click=_open, args=(ids[idx - 1],))
        if idx < len(ids) - 1:
            next_col.button(f"{SECTIONS[idx + 1]['title']} →", key="doc_next", use_container_width=True,
                            type="primary", on_click=_open, args=(ids[idx + 1],))
