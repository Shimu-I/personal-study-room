"""
tables.py
---------
One place that knows how to write a table as Markdown or HTML.

Why this file exists
  A Markdown pipe table cannot show merged cells. If a table has a cell that
  spans two columns and we simply drop the "extra" cell, every value to its
  right moves one column to the left, and the table no longer looks like the
  original. So tables are kept as a small grid first:

      Grid = list of rows, each row = list of cells
      cell = {"text": str, "colspan": int, "rowspan": int}

  Only the cell that STARTS a merged area is stored (like HTML does).
  Text inside a cell uses "\n" for a real line break.

Table styles (chosen in the Converter options)
  "auto"      Markdown pipe table, or an HTML table when the table has merged
              cells (HTML keeps colspan / rowspan, so the layout stays the same)
  "markdown"  always a Markdown pipe table (merged cells become blank cells,
              so the columns still line up)
  "html"      always an HTML table
"""

import html
import re

TABLE_STYLES = ("auto", "markdown", "html")


# ---------------------------------------------------------------- helpers
def cell(text="", colspan=1, rowspan=1) -> dict:
    return {"text": text or "", "colspan": max(1, int(colspan)), "rowspan": max(1, int(rowspan))}


def from_rows(rows: list) -> list:
    """Plain list of rows of text (no merges) -> grid."""
    return [[cell("" if c is None else str(c)) for c in row] for row in rows]


def has_merges(grid: list) -> bool:
    return any(c["colspan"] > 1 or c["rowspan"] > 1 for row in grid for c in row)


def column_count(grid: list) -> int:
    """Width of the table in grid columns (rowspans from earlier rows are counted)."""
    return len(to_matrix(grid)[0]) if grid else 0


def to_matrix(grid: list) -> list:
    """
    Grid -> rectangular list of text, one entry per grid position.
    The text of a merged cell goes to its first position; the rest stay empty,
    so every value keeps its original column.
    """
    matrix, occupied = [], set()
    for r, row in enumerate(grid):
        out, c = [], 0
        for item in row:
            while (r, c) in occupied:
                out.append("")
                c += 1
            out.append(item["text"])
            for dr in range(item["rowspan"]):
                for dc in range(item["colspan"]):
                    if dr or dc:
                        occupied.add((r + dr, c + dc))
            for _ in range(item["colspan"] - 1):
                out.append("")
            c += item["colspan"]
        while (r, c) in occupied:
            out.append("")
            c += 1
        matrix.append(out)
    width = max((len(r) for r in matrix), default=0)
    return [r + [""] * (width - len(r)) for r in matrix]


def clean_grid(grid: list) -> list:
    """Removes rows with no text at all (and cells' stray spaces)."""
    out = []
    for row in grid:
        for c in row:
            c["text"] = re.sub(r"[ \t]+", " ", c["text"]).strip()
        if any(c["text"] for c in row):
            out.append(row)
    return out


# ---------------------------------------------------------------- Markdown
def _md_cell(text: str) -> str:
    return text.strip().replace("|", "\\|").replace("\n", "<br>")


def to_markdown(grid: list) -> str:
    matrix = to_matrix(grid)
    if not matrix:
        return ""
    width = len(matrix[0])
    lines = ["| " + " | ".join(_md_cell(c) for c in matrix[0]) + " |", "|" + "---|" * width]
    lines += ["| " + " | ".join(_md_cell(c) for c in row) + " |" for row in matrix[1:]]
    return "\n".join(lines)


# ---------------------------------------------------------------- HTML
_BOLD_IT = re.compile(r"\*\*\*(.+?)\*\*\*")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITAL = re.compile(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)")
_CODE = re.compile(r"`([^`]+)`")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def _html_text(text: str) -> str:
    """Escapes the text and turns our simple Markdown marks into HTML tags."""
    safe = html.escape(text.strip(), quote=False)
    safe = _CODE.sub(r"<code>\1</code>", safe)
    safe = _BOLD_IT.sub(r"<b><i>\1</i></b>", safe)
    safe = _BOLD.sub(r"<b>\1</b>", safe)
    safe = _ITAL.sub(r"<i>\1</i>", safe)
    safe = _LINK.sub(lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>', safe)
    return safe.replace("\n", "<br>")


def to_html(grid: list) -> str:
    if not grid:
        return ""
    lines = ["<table>"]
    for r, row in enumerate(grid):
        tag = "th" if r == 0 else "td"
        if r == 0:
            lines.append("<thead>")
        elif r == 1:
            lines.append("<tbody>")
        parts = []
        for item in row:
            attrs = ""
            if item["colspan"] > 1:
                attrs += f' colspan="{item["colspan"]}"'
            if item["rowspan"] > 1:
                attrs += f' rowspan="{item["rowspan"]}"'
            parts.append(f"<{tag}{attrs}>{_html_text(item['text'])}</{tag}>")
        lines.append("<tr>" + "".join(parts) + "</tr>")
        if r == 0:
            lines.append("</thead>")
    if len(grid) > 1:
        lines.append("</tbody>")
    lines.append("</table>")
    return "\n".join(lines)


# ---------------------------------------------------------------- public
def render(grid: list, style: str = "auto") -> str:
    """Grid -> Markdown or HTML text, following the chosen table style."""
    grid = clean_grid(grid)
    if not grid:
        return ""
    if style == "html" or (style == "auto" and has_merges(grid)):
        return to_html(grid)
    return to_markdown(grid)


def same_header(a: list, b: list) -> bool:
    """True when two grids start with the same header text (used to join tables split by a page break)."""
    ma, mb = to_matrix(a[:1]), to_matrix(b[:1])
    norm = lambda m: [re.sub(r"\s+", " ", c).strip().lower() for c in m[0]] if m else []
    return bool(ma and mb) and norm(ma) == norm(mb) and any(norm(ma))
