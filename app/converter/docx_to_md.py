"""
docx_to_md.py
-------------
Converts a Word (.docx) file to Markdown with python-docx.

Handled: Title/Heading styles, bold/italic/code, hyperlinks, bullet and
numbered lists (with nesting), tables, and embedded pictures (optional).
Not handled: text boxes, footnotes, comments, equations (these are listed
as warnings when found).
"""

from docx import Document
from docx.text.paragraph import Paragraph

from app.converter import tables as T
from app.converter.common import clean_markdown, join_blocks, render_segments

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
R_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
A_BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
MONO = ("courier", "consolas", "mono", "menlo")


def _run_segment(run) -> tuple:
    font = (run.font.name or "").lower()
    return (run.text, bool(run.bold), bool(run.italic), any(m in font for m in MONO))


def _list_info(doc, paragraph):
    """(is_list, ordered, level) from the style name or Word's numbering definition."""
    style = (paragraph.style.name if paragraph.style is not None else "") or ""
    lowered = style.lower()
    level = 0
    if lowered.startswith("list"):
        tail = style.split()[-1]
        level = int(tail) - 1 if tail.isdigit() else 0
        return True, "number" in lowered, level
    pr = paragraph._p.pPr
    num_pr = pr.numPr if pr is not None else None
    if num_pr is None or num_pr.numId is None:
        return False, False, 0
    num_id = num_pr.numId.val
    level = num_pr.ilvl.val if num_pr.ilvl is not None else 0
    ordered = False
    try:
        numbering = doc.part.numbering_part.element
        abstract = numbering.xpath(f'w:num[@w:numId="{num_id}"]/w:abstractNumId/@w:val')
        fmt = numbering.xpath(
            f'w:abstractNum[@w:abstractNumId="{abstract[0]}"]/w:lvl[@w:ilvl="{level}"]/w:numFmt/@w:val')
        ordered = bool(fmt) and fmt[0] != "bullet"
    except Exception:
        pass
    return True, ordered, level


def _paragraph_text(paragraph, plain: bool, images: dict, image_dir: str, counter: list) -> str:
    """Text of one paragraph, in order, with formatting, links and pictures."""
    segments = []

    def add_run(r_elm, link=None):
        from docx.text.run import Run
        run = Run(r_elm, paragraph)
        text, bold, italic, code = _run_segment(run)
        for blip in r_elm.iter(A_BLIP):
            counter[0] += 1
            rid = blip.get(R_EMBED)
            part = paragraph.part.related_parts.get(rid)
            if part is not None and images is not None:
                name = f"image{counter[0]}.{part.partname.ext}"
                images[name] = part.blob
                text += f" ![Image {counter[0]}]({image_dir}/{name}) "
        if link:
            text = f"[{text}]({link})" if text.strip() else text
            bold = italic = code = False
        if plain:
            bold = italic = False
        segments.append((text, bold, italic, code))

    for child in paragraph._p.iterchildren():
        if child.tag == W + "r":
            add_run(child)
        elif child.tag == W + "hyperlink":
            rid = child.get(R_ID)
            url = paragraph.part.rels[rid].target_ref if rid and rid in paragraph.part.rels else None
            for r in child.iterchildren(W + "r"):
                add_run(r, url)
    return render_segments(segments).strip()


def _cell_text(tc, doc, images, image_dir, counter) -> str:
    """Text of one table cell: its paragraphs (bold, italic, links kept), one per line."""
    lines = []
    for child in tc.iterchildren():
        if child.tag == W + "p":
            text = _paragraph_text(Paragraph(child, doc), plain=False, images=images,
                                   image_dir=image_dir, counter=counter)
            if text:
                lines.append(text)
        elif child.tag == W + "tbl":      # a table inside a cell: flatten its text
            for row in child.iter(W + "tr"):
                bits = []
                for inner in row.iter(W + "p"):
                    t = "".join(x.text or "" for x in inner.iter(W + "t")).strip()
                    if t:
                        bits.append(t)
                if bits:
                    lines.append(" · ".join(bits))
    return "\n".join(lines)


def _table_grid(tbl, doc, images, image_dir, counter) -> list:
    """
    Reads the table XML directly so merged cells are kept as merged cells:
      w:gridSpan   = the cell is wider than one column  -> colspan
      w:vMerge     = the cell continues the one above   -> rowspan of the first one
    """
    grid, open_merge = [], {}          # open_merge: grid column -> the cell that started the merge
    for tr in tbl.iterchildren(W + "tr"):
        row, col = [], 0
        for tc in tr.iterchildren(W + "tc"):
            pr = tc.tcPr
            span = 1
            vmerge = None
            if pr is not None:
                gs = pr.find(W + "gridSpan")
                if gs is not None and gs.get(W + "val", "").isdigit():
                    span = max(1, int(gs.get(W + "val")))
                vm = pr.find(W + "vMerge")
                if vm is not None:
                    vmerge = vm.get(W + "val") or "continue"
            if vmerge == "continue" and col in open_merge:
                open_merge[col]["rowspan"] += 1       # continuation: grow the cell above
            else:
                item = T.cell(_cell_text(tc, doc, images, image_dir, counter), colspan=span)
                row.append(item)
                if vmerge == "restart":
                    open_merge[col] = item
                else:
                    open_merge.pop(col, None)
            col += span
        grid.append(row)
    return grid


def convert_docx(path: str, extract_images: bool = False, image_dir: str = "images",
                 table_style: str = "auto") -> dict:
    doc = Document(path)
    images = {} if extract_images else None
    counter = [0]
    stats = {"headings": 0, "tables": 0, "images": 0, "words": 0}
    warnings = []
    merged_tables = 0
    out = []          # (is_list_item, text)

    for child in doc.element.body.iterchildren():
        if child.tag == W + "p":
            p = Paragraph(child, doc)
            style = (p.style.name if p.style is not None else "") or ""
            heading = style.lower().startswith("heading") and style.split()[-1].isdigit()
            level = int(style.split()[-1]) if heading else (1 if style == "Title" else 2 if style == "Subtitle" else 0)
            text = _paragraph_text(p, plain=bool(level), images=images, image_dir=image_dir, counter=counter)
            if not text:
                continue
            if level:
                out.append((False, "#" * min(level, 6) + " " + text))
                stats["headings"] += 1
                continue
            is_list, ordered, depth = _list_info(doc, p)
            if is_list:
                out.append((True, "  " * depth + ("1. " if ordered else "- ") + text))
            else:
                out.append((False, text))
        elif child.tag == W + "tbl":
            grid = _table_grid(child, doc, images, image_dir, counter)
            md = T.render(grid, table_style)
            if md:
                out.append((False, md))
                stats["tables"] += 1
                if table_style == "auto" and T.has_merges(T.clean_grid(grid)):
                    merged_tables += 1
        elif child.tag == W + "sdt":
            warnings.append("A content control (for example a table of contents) was skipped.")

    markdown = clean_markdown(join_blocks([text for _item, text in out]))
    if merged_tables:
        warnings.append(f"{merged_tables} table(s) have merged cells and were written as HTML tables to keep their layout.")

    if doc.element.body.xpath(".//w:txbxContent"):
        warnings.append("This document has text boxes, which are not converted.")
    stats["images"] = len(images) if images is not None else counter[0]
    if images is None and counter[0]:
        warnings.append(f"{counter[0]} picture(s) skipped (turn on 'Include images' to keep them).")
    stats["words"] = len(markdown.split())
    if stats["words"] == 0:
        warnings.append("No text could be extracted.")
    return {"markdown": markdown, "images": images or {}, "warnings": warnings, "stats": stats}
