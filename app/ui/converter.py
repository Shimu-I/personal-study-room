"""
converter.py
------------
Phase 8 screen: "Converter". Upload PDF / Word files, choose a few options,
convert, then preview, copy or download the Markdown.
Results are kept in documents/markdown/ so they survive a restart.
"""

import base64
import os
import re
import time

import streamlit as st

from app import activity

from app.converter.store import (
    compare_data,
    SUPPORTED, build_zip, convert_bytes, image_files, list_results,
    read_markdown, remove_result, save_result,
)
from app.parser.ocr import INSTALL_HINT, tesseract_available
from app.ui.source_viewer import render_page_png

PREVIEW_LIMIT = 30_000   # characters shown in the preview / raw tab


def _inline_images(markdown: str, stem: str) -> str:
    """Preview only: swaps image links for embedded data so they show in the browser."""
    images = image_files(stem)

    def swap(match):
        alt, name = match.group(1), os.path.basename(match.group(2))
        blob = images.get(name)
        if blob is None or len(blob) > 1_500_000:
            return f"*[image: {name}]*"
        mime = "png" if name.lower().endswith("png") else "jpeg"
        return f"![{alt}](data:image/{mime};base64,{base64.b64encode(blob).decode()})"

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", swap, markdown)


_HTML_TABLE = re.compile(r"(<table>.*?</table>)", re.DOTALL)


def _show_preview(markdown: str):
    """
    Shows the Markdown. Only our own <table> blocks (tables with merged cells) are
    rendered as HTML; everything else stays plain Markdown, so a stray "<" in the
    document text can never be treated as HTML.
    """
    for piece in _HTML_TABLE.split(markdown):
        if piece.startswith("<table>"):
            st.markdown(piece, unsafe_allow_html=True)
        elif piece.strip():
            st.markdown(piece)


def _convert_uploads(files, options):
    results_box = st.container()
    bar = st.progress(0.0, text="Starting…")
    for i, f in enumerate(files):
        label = f"Converting {f.name} ({i + 1}/{len(files)})"
        bar.progress(i / len(files), text=label + "…")

        def on_page(done, total, i=i, label=label):
            bar.progress((i + done / max(total, 1)) / len(files), text=f"{label} — page {done}/{total}")

        started = time.time()
        try:
            result = convert_bytes(f.name, f.getvalue(), options, progress=on_page)
            save_result(f.name, result)
            activity.log("convert", f.name, section="converter", seconds=time.time() - started)
        except ValueError as exc:
            results_box.error(f"✕ Failed — {f.name}: {exc}")
    bar.progress(1.0, text="Done")


def _compare_tab(stem: str, pdf_path: str, pages: list):
    """The original PDF page next to the Markdown made from it, to spot a broken table or heading."""
    total = len(pages)
    page = st.number_input("Page", min_value=1, max_value=total, value=1, step=1, key=f"cmp_page_{stem}")
    left, right = st.columns(2)
    with left:
        st.caption("Original page")
        png, _total, _hits, used = render_page_png(pdf_path, page, dpi=110)
        st.image(png, use_column_width=True)
    with right:
        st.caption("Converted Markdown (as rendered)")
        text = pages[used - 1] if used - 1 < total else ""
        if text.strip():
            _show_preview(_inline_images(text, stem))
        else:
            st.info("No text was found on this page. If it is a scanned page, turn on OCR and convert again.")
    st.caption("A table that continues over a page break is joined and shown on the page where it starts.")


def _result_card(row: dict, index: int):
    stem, stats = row["stem"], row.get("stats", {})
    bits = []
    if stats.get("pages"):
        bits.append(f"{stats['pages']} page" + ("" if stats["pages"] == 1 else "s"))
    bits += [f"{stats.get('words', 0):,} words", f"{stats.get('headings', 0)} headings",
             f"{stats.get('tables', 0)} tables"]
    if stats.get("images"):
        bits.append(f"{stats['images']} images")
    if stats.get("ocr_pages"):
        bits.append(f"{stats['ocr_pages']} OCR pages")
    status = "⚠ Check" if row.get("warnings") else "✓ Done"

    with st.expander(f"{status} · {row['source']}  —  " + " · ".join(bits), expanded=(index == 0)):
        for warning in row.get("warnings", []):
            st.markdown(f"**⚠ Warning** — {warning}")
        markdown = read_markdown(stem)
        shown = markdown[:PREVIEW_LIMIT]
        original = compare_data(stem)
        names = ["Preview", "Markdown"] + (["Compare with original"] if original else [])
        tabs = st.tabs(names)
        with tabs[0]:
            _show_preview(_inline_images(shown, stem))
        with tabs[1]:
            st.code(shown, language="markdown")
        if original:
            with tabs[2]:
                _compare_tab(stem, *original)
        if len(markdown) > PREVIEW_LIMIT:
            st.caption(f"Showing the first {PREVIEW_LIMIT:,} characters. Download for everything.")

        c1, c2, c3 = st.columns(3)
        c1.download_button("Download .md", data=markdown.encode("utf-8"), file_name=f"{stem}.md",
                           on_click=activity.log, args=("export", f"{stem}.md", "converter"), mime="text/markdown", type="primary", use_container_width=True, key=f"dl_md_{index}")
        if image_files(stem):
            c2.download_button("Download .zip (with images)", data=build_zip([stem]), file_name=f"{stem}.zip",
                               mime="application/zip", use_container_width=True, key=f"dl_zip_{index}")
        if c3.button(":material/delete: Remove", key=f"rm_conv_{index}", use_container_width=True):
            remove_result(stem)
            st.rerun()


def render_converter_workspace():
    ocr_ready = tesseract_available()
    st.markdown(
        '<div class="psr-hint">Convert PDF and Word files to Markdown (headings, bold/italic, lists, '
        "tables, links). Files stay on your computer.</div>", unsafe_allow_html=True)

    files = st.file_uploader("Add PDF or Word files", type=[e.lstrip(".") for e in SUPPORTED],
                             accept_multiple_files=True, key="conv_uploader")

    with st.expander("Options", expanded=False):
        o1, o2 = st.columns(2)
        strip = o1.checkbox("Remove repeated page headers/footers and page numbers", value=True, key="conv_strip")
        markers = o2.checkbox("Mark page breaks (<!-- page N -->)", value=True, key="conv_markers")
        images = o1.checkbox("Include pictures (saved next to the .md file)", value=False, key="conv_images")
        ocr = o2.checkbox("Read scanned PDF pages with OCR", value=ocr_ready, disabled=not ocr_ready, key="conv_ocr")
        borderless = o1.checkbox("Find tables that have no lines (PDF, by column alignment)", value=True, key="conv_borderless")
        table_style = o2.selectbox(
            "Table style", ["auto", "markdown", "html"], key="conv_table_style",
            format_func=lambda v: {"auto": "Auto: HTML only for merged cells (keeps layout)",
                                   "markdown": "Markdown only (merged cells become blank cells)",
                                   "html": "HTML always"}[v])
        if not ocr_ready:
            st.caption(f"⚠ OCR needs Tesseract: `{INSTALL_HINT}`")

    options = {"strip_repeats": strip, "page_markers": markers, "images": images, "ocr": ocr and ocr_ready,
               "table_style": table_style, "borderless": borderless}
    if st.button(f"Convert {len(files)} file(s)" if files else "Convert", type="primary",
                 disabled=not files, key="conv_go"):
        _convert_uploads(files, options)

    rows = list_results()
    if not rows:
        st.markdown('<div class="psr-hint" style="margin-top:12px">No conversions yet.</div>', unsafe_allow_html=True)
        return
    head, all_zip = st.columns([3, 2], vertical_alignment="center")
    head.markdown(f"**Converted files ({len(rows)})**")
    all_zip.download_button("Download all (.zip)", data=build_zip([r["stem"] for r in rows]),
                            file_name="markdown-files.zip", mime="application/zip",
                            use_container_width=True, key="dl_all_zip")
    for i, row in enumerate(rows):
        _result_card(row, i)
