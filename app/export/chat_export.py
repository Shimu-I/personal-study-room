"""
chat_export.py
--------------
Turns a saved conversation (list of {"role", "content", ...} dicts) into
a downloadable file, in four formats. This exports the RAW conversation
transcript — it is NOT the same as Research Studio's structured
literature-review Excel export (that's a different, paper-specific
template that arrives in a later phase).

Each build_* function returns raw bytes, ready to hand to Streamlit's
st.download_button(data=...).
"""

import io
import textwrap
from datetime import datetime


def _clean_title(raw_title: str) -> str:
    """Makes a safe-ish filename/heading out of the first user message."""
    title = raw_title.strip().replace("\n", " ")
    return title[:60] + ("..." if len(title) > 60 else "")


def make_export_title(messages: list) -> str:
    """Derives a short title from the first user message, for filenames."""
    for msg in messages:
        if msg["role"] == "user":
            return _clean_title(msg["content"])
    return "Personal Study Room Chat"


def build_markdown(messages: list, title: str) -> str:
    """Builds a clean Markdown transcript of the conversation."""
    lines = [f"# {title}", "", f"_Exported {datetime.now().strftime('%Y-%m-%d %H:%M')}_", ""]

    for msg in messages:
        speaker = "🧑 You" if msg["role"] == "user" else "🤖 Assistant"
        lines.append(f"### {speaker}")
        lines.append(msg["content"])
        if msg.get("sources"):
            lines.append("")
            lines.append("**Sources:**")
            for src in msg["sources"]:
                lines.append(f"- {src}")
        lines.append("")

    return "\n".join(lines)


def build_docx_bytes(messages: list, title: str) -> bytes:
    """Builds a Word document (.docx) transcript of the conversation."""
    from docx import Document

    doc = Document()
    doc.add_heading(title, level=1)
    doc.add_paragraph(f"Exported {datetime.now().strftime('%Y-%m-%d %H:%M')}").italic = True

    for msg in messages:
        speaker = "You" if msg["role"] == "user" else "Assistant"
        doc.add_heading(speaker, level=3)
        doc.add_paragraph(msg["content"])
        if msg.get("sources"):
            doc.add_paragraph("Sources:", style="Intense Quote")
            for src in msg["sources"]:
                doc.add_paragraph(src, style="List Bullet")

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def build_pdf_bytes(messages: list, title: str) -> bytes:
    """
    Builds a simple PDF transcript using PyMuPDF (already a project
    dependency, so this needs no extra library). Text is wrapped and
    paginated manually — this keeps the logic easy to follow, even
    though a templating library could do fancier layout.
    """
    import pymupdf

    PAGE_WIDTH, PAGE_HEIGHT = 595, 842  # A4 in points
    MARGIN = 50
    LINE_HEIGHT = 14
    FONT_SIZE = 10
    WRAP_WIDTH = 95  # characters per line, tuned for this font/size/margins

    doc = pymupdf.open()
    page = doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)
    y = MARGIN

    def new_page():
        nonlocal page, y
        page = doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)
        y = MARGIN

    def write_line(text, bold=False):
        nonlocal y
        if y > PAGE_HEIGHT - MARGIN:
            new_page()
        page.insert_text(
            (MARGIN, y), text, fontsize=FONT_SIZE + (1 if bold else 0), fontname="helv"
        )
        y += LINE_HEIGHT

    write_line(title, bold=True)
    write_line(f"Exported {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y += LINE_HEIGHT  # blank line

    for msg in messages:
        speaker = "You" if msg["role"] == "user" else "Assistant"
        write_line(f"--- {speaker} ---", bold=True)
        for paragraph in msg["content"].split("\n"):
            wrapped = textwrap.wrap(paragraph, width=WRAP_WIDTH) or [""]
            for line in wrapped:
                write_line(line)
        if msg.get("sources"):
            write_line("Sources:")
            for src in msg["sources"]:
                for line in textwrap.wrap(f"- {src}", width=WRAP_WIDTH):
                    write_line(line)
        y += LINE_HEIGHT  # spacing between messages

    buffer = io.BytesIO()
    doc.save(buffer)
    doc.close()
    return buffer.getvalue()


def build_xlsx_bytes(messages: list, title: str) -> bytes:
    """Builds a simple Excel log of the conversation: one row per message."""
    from openpyxl import Workbook
    from openpyxl.styles import Font

    wb = Workbook()
    ws = wb.active
    ws.title = "Conversation"

    headers = ["#", "Role", "Message", "Sources"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for i, msg in enumerate(messages, start=1):
        role = "You" if msg["role"] == "user" else "Assistant"
        sources_text = "; ".join(msg.get("sources", []))
        ws.append([i, role, msg["content"], sources_text])

    # Reasonable column widths so the sheet is readable without manual resizing
    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 12
    ws.column_dimensions["C"].width = 80
    ws.column_dimensions["D"].width = 40

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
