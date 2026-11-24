"""common.py — small helpers shared by the PDF and DOCX converters."""

import re


def md_table(rows: list) -> str:
    """List of rows (lists of text) -> a Markdown pipe table. First row = header."""
    from app.converter import tables
    return tables.render(tables.from_rows(rows), "markdown")


def wrap_format(text: str, bold: bool, italic: bool, code: bool = False) -> str:
    """Adds ** / * / ` around text but keeps leading/trailing spaces outside the marks."""
    if not text.strip():
        return text
    lead = text[: len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    core = text.strip()
    if code:
        core = f"`{core}`"
    if bold and italic:
        core = f"***{core}***"
    elif bold:
        core = f"**{core}**"
    elif italic:
        core = f"*{core}*"
    return lead + core + trail


def render_segments(segments: list) -> str:
    """
    segments: [(text, bold, italic, code)]. Neighbouring pieces with the same
    format are merged first, so we get **a b** and not **a** **b**.
    """
    merged = []
    for text, bold, italic, code in segments:
        if merged and merged[-1][1:] == (bold, italic, code):
            merged[-1] = (merged[-1][0] + text, bold, italic, code)
        else:
            merged.append((text, bold, italic, code))
    return "".join(wrap_format(t, b, i, c) for t, b, i, c in merged)


def clean_markdown(text: str) -> str:
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


_ITEM = re.compile(r"^\s*(-|\d+\.)\s")


def join_blocks(blocks: list) -> str:
    """Joins Markdown blocks with blank lines, but keeps neighbouring list items of the same kind together."""
    out = []
    for i, block in enumerate(blocks):
        if i:
            a, b = _ITEM.match(blocks[i - 1]), _ITEM.match(block)
            same = a and b and (a.group(1) == "-") == (b.group(1) == "-")
            out.append("\n" if same else "\n\n")
        out.append(block)
    return "".join(out)
