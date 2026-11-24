"""
pdf_to_md.py
------------
Converts a PDF to Markdown with PyMuPDF.

What is detected
  headings   - lines clearly larger than the body text (biggest = #, then ##, ###)
  bold/italic- from the font of each piece of text
  lists      - lines starting with a bullet or a number
  tables     - ruled tables found by PyMuPDF AND tables without lines (found by
               column alignment); merged cells are kept (see tables.py); a table
               split by a page break is joined back into one table
  repeated page headers/footers and bare page numbers are removed
  scanned pages are read with OCR (Tesseract) when it is installed
Layout is guessed, so complicated PDFs (multi-column papers, forms) may need
a quick manual clean-up. Warnings tell you what to look at.
"""

import re
from collections import Counter

import pymupdf

from app.config import MAX_OCR_PAGES, OCR_MIN_CHARS
from app.converter import tables as T
from app.converter.common import clean_markdown, join_blocks, render_segments
from app.parser.ocr import INSTALL_HINT, ocr_page, tesseract_available

BULLET = re.compile(r"^\s*[•●▪◦·‣∙○■□\-–—\*]\s+(.*)$")
NUMBERED = re.compile(r"^\s*(\(?\d{1,3}[.)])\s+(.*)$")
PAGE_NUMBER = re.compile(r"^\s*(page\s*)?\d{1,4}(\s*(of|/)\s*\d{1,4})?\s*$", re.IGNORECASE)
MARGIN = 0.07  # top/bottom 7% of the page = header/footer zone


def _is_bold(span) -> bool:
    return bool(span["flags"] & 16) or "bold" in span["font"].lower()


def _is_italic(span) -> bool:
    f = span["font"].lower()
    return bool(span["flags"] & 2) or "italic" in f or "oblique" in f


def _collect_lines(page) -> list:
    """Text lines of one page in reading order, each with size/format/position."""
    lines = []
    data = page.get_text("dict")
    height = page.rect.height
    for block in data["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            spans = [s for s in line["spans"] if s["text"].strip() or s["text"] == " "]
            plain = "".join(s["text"] for s in spans).strip()
            if not plain:
                continue
            chars = sum(len(s["text"]) for s in spans) or 1
            size = max(spans, key=lambda s: len(s["text"]))["size"]
            segments = [(s["text"], _is_bold(s), _is_italic(s), "mono" in s["font"].lower()
                         or "courier" in s["font"].lower()) for s in spans]
            x0, y0, x1, y1 = line["bbox"]
            lines.append({
                "text": plain, "size": round(size * 2) / 2, "chars": chars,
                "all_bold": all(b for _t, b, _i, _c in segments if _t.strip()),
                "segments": segments, "bbox": (x0, y0, x1, y1),
                "block": block["number"],
                "margin": y1 < height * MARGIN or y0 > height * (1 - MARGIN),
            })
    return lines


def _heading_levels(pages_lines: list) -> dict:
    """Maps font size -> heading level (1..4) for sizes clearly above body size."""
    sizes = Counter()
    for lines in pages_lines:
        for ln in lines:
            sizes[ln["size"]] += ln["chars"]
    if not sizes:
        return {}
    body = sizes.most_common(1)[0][0]
    big = sorted({s for s in sizes if s >= body * 1.15 and s >= body + 1.0}, reverse=True)
    # a "heading size" must not be most of the document (that would be the body)
    total = sum(sizes.values())
    big = [s for s in big if sizes[s] < total * 0.25]
    return {s: min(i + 1, 4) for i, s in enumerate(big[:4])}


def _repeated_margin_text(pages_lines: list) -> set:
    """Normalised header/footer lines that appear on at least half of the pages."""
    if len(pages_lines) < 3:
        return set()
    seen = Counter()
    for lines in pages_lines:
        seen.update({re.sub(r"\d+", "#", ln["text"].lower()) for ln in lines if ln["margin"]})
    return {t for t, n in seen.items() if n >= max(3, len(pages_lines) * 0.5)}


def _unwrap(text) -> str:
    """Text of a PDF table cell: lines that were only wrapped by the cell width are joined again."""
    if not text:
        return ""
    lines = [ln.strip() for ln in str(text).split("\n") if ln.strip()]
    if any(BULLET.match(ln) or NUMBERED.match(ln) for ln in lines):
        return "\n".join(lines)          # a list inside a cell keeps its line breaks
    out = ""
    for ln in lines:
        if out.endswith("-") and ln[:1].islower():
            out = out[:-1] + ln
        else:
            out = (out + " " + ln) if out else ln
    return out


def _grid_from_table(table) -> list:
    """
    PyMuPDF table -> grid with merged cells (colspan / rowspan) worked out from the
    cell rectangles: a merged cell has one wide/tall rectangle and None for the
    positions it covers.
    """
    text, rows = table.extract(), table.rows
    n_rows, n_cols = len(rows), table.col_count
    col_x0 = [min((r.cells[j][0] for r in rows if j < len(r.cells) and r.cells[j] is not None), default=None)
              for j in range(n_cols)]
    covered, grid = set(), []
    for i, row in enumerate(rows):
        out, j = [], 0
        while j < n_cols:
            if (i, j) in covered:
                j += 1
                continue
            box = row.cells[j] if j < len(row.cells) else None
            if box is None:
                out.append(T.cell(""))
                j += 1
                continue
            rs = 1
            while i + rs < n_rows and (rows[i + rs].bbox[1] + rows[i + rs].bbox[3]) / 2 < box[3] - 0.5:
                rs += 1
            cs = 1
            while (j + cs < n_cols and (i, j + cs) not in covered
                   and (row.cells[j + cs] if j + cs < len(row.cells) else None) is None
                   and (col_x0[j + cs] is None or col_x0[j + cs] < box[2] - 1)):
                cs += 1
            for dr in range(rs):
                for dc in range(cs):
                    if dr or dc:
                        covered.add((i + dr, j + dc))
            value = text[i][j] if i < len(text) and j < len(text[i]) else ""
            out.append(T.cell(_unwrap(value), cs, rs))
            j += cs
        grid.append(out)
    return grid


def _ruled_tables(page) -> list:
    """[{"rect", "grid", "kind"}] for tables drawn with lines."""
    found = []
    try:
        for table in page.find_tables().tables:
            if table.row_count < 2 or table.col_count < 2:
                continue
            grid = _grid_from_table(table)
            if T.clean_grid(grid):
                found.append({"rect": pymupdf.Rect(table.bbox), "grid": grid, "kind": "ruled"})
    except Exception:
        pass
    return found


def _word_rows(page, skip_rects) -> list:
    """Text lines of the page as cells: words are grouped into lines, and a wide gap starts a new cell."""
    words = [w for w in page.get_text("words")
             if not any(_inside(r, w[:4]) for r in skip_rects)]
    words.sort(key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    lines = []
    for w in words:
        mid, h = (w[1] + w[3]) / 2, w[3] - w[1]
        if lines and abs(mid - lines[-1]["mid"]) <= max(2.0, 0.5 * h):
            lines[-1]["words"].append(w)
        else:
            lines.append({"mid": mid, "words": [w]})
    rows = []
    for line in lines:
        ws = sorted(line["words"], key=lambda w: w[0])
        h = max(w[3] - w[1] for w in ws)
        gap_limit = max(6.0, 0.5 * h)
        cells = [[ws[0][0], ws[0][2], ws[0][4]]]
        for w in ws[1:]:
            if w[0] - cells[-1][1] >= gap_limit:
                cells.append([w[0], w[2], w[4]])
            else:
                cells[-1][1] = w[2]
                cells[-1][2] += " " + w[4]
        rows.append({"y0": min(w[1] for w in ws), "y1": max(w[3] for w in ws), "h": h, "cells": cells})
    return rows


def _aligned(values) -> bool:
    return max(values) - min(values) <= 6.0


def _borderless_from_run(run: list):
    """Checks one run of consecutive multi-cell lines. Returns (rect, grid) or None."""
    counts = Counter(len(r["cells"]) for r in run)
    ncols = counts.most_common(1)[0][0]
    if ncols < 2 or len(run) < 3:
        return None
    full = [r for r in run if len(r["cells"]) == ncols]
    if len(full) < max(3, int(len(run) * 0.6)):
        return None
    lengths = [len(c[2]) for r in run for c in r["cells"]]
    if sum(lengths) / len(lengths) > 28 or max(lengths) > 70:      # prose, not table cells
        return None
    # every column must line up on its left edge, right edge or centre
    anchors = []
    for j in range(ncols):
        x0 = [r["cells"][j][0] for r in full]
        x1 = [r["cells"][j][1] for r in full]
        mid = [(a + b) / 2 for a, b in zip(x0, x1)]
        if not (_aligned(x0) or _aligned(x1) or _aligned(mid)):
            return None
        anchors.append((sorted(x0)[len(x0) // 2], sorted(x1)[len(x1) // 2]))
    grid = []
    for r in run:
        if len(r["cells"]) == ncols:
            grid.append([T.cell(c[2]) for c in r["cells"]])
            continue
        row, used = [T.cell("") for _ in range(ncols)], set()
        for c in r["cells"]:                                       # a row with empty cells: place by position
            j = min(range(ncols), key=lambda k: min(abs(c[0] - anchors[k][0]), abs(c[1] - anchors[k][1])))
            if j in used:
                return None
            used.add(j)
            row[j] = T.cell(c[2])
        grid.append(row)
    rect = pymupdf.Rect(min(c[0] for r in run for c in r["cells"]), min(r["y0"] for r in run),
                        max(c[1] for r in run for c in r["cells"]), max(r["y1"] for r in run))
    return rect, grid


def _borderless_tables(page, skip_rects) -> list:
    """Tables with no ruling lines, found by aligned columns of short text. Deliberately strict."""
    rows = _word_rows(page, skip_rects)
    found, run = [], []

    def close():
        nonlocal run
        if run:
            hit = _borderless_from_run(run)
            if hit:
                found.append({"rect": hit[0], "grid": hit[1], "kind": "borderless"})
        run = []

    for r in rows:
        multi = len(r["cells"]) >= 2
        if multi and run and r["y0"] - run[-1]["y1"] <= 1.8 * r["h"]:
            run.append(r)
        elif multi:
            close()
            run = [r]
        else:
            close()
    close()
    return found


def _inside(rect, bbox) -> bool:
    cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    return rect.x0 - 1 <= cx <= rect.x1 + 1 and rect.y0 - 1 <= cy <= rect.y1 + 1


def _lines_to_markdown(lines: list, levels: dict) -> list:
    """Groups lines into Markdown blocks (headings, list items, paragraphs)."""
    out, current, kind = [], "", None  # kind: None / "para" / "item"

    def flush():
        nonlocal current, kind
        if current.strip():
            out.append(current.strip())
        current, kind = "", None

    last_block, last_heading = None, None
    for ln in lines:
        level = levels.get(ln["size"])
        if level and len(ln["text"]) <= 160:
            if last_heading and last_heading[0] == level and last_heading[1] == ln["block"] and out:
                out[-1] += " " + ln["text"]   # a heading that wraps onto a second line
            else:
                flush()
                out.append("#" * level + " " + ln["text"])
            last_heading = (level, ln["block"])
            last_block = ln["block"]
            continue
        last_heading = None
        formatted = render_segments(ln["segments"]).strip()
        if ln["all_bold"]:  # keep a single ** pair around fully bold lines
            formatted = f"**{ln['text']}**"
        bullet, numbered = BULLET.match(ln["text"]), NUMBERED.match(ln["text"])
        if bullet:
            flush()
            current, kind = "- " + re.sub(BULLET, r"\1", formatted).strip(), "item"
        elif numbered:
            flush()
            digits = re.sub(r"\D", "", numbered.group(1))
            current, kind = f"{digits}. {numbered.group(2)}", "item"
        elif kind and ln["block"] == last_block:
            joiner = "" if current.endswith("-") and ln["text"][:1].islower() else " "
            current = (current[:-1] if joiner == "" else current) + joiner + formatted
        else:
            flush()
            current, kind = formatted, "para"
        last_block = ln["block"]
    flush()
    return out


PAGE_MARKER = re.compile(r"^<!-- page \d+ -->[ \t]*\n?", re.MULTILINE)


def _split_pages(markdown: str, total: int) -> list:
    """Markdown of each page, in page order (index 0 = page 1). A page with no text gives ''."""
    pages = [""] * total
    pieces = re.split(r"^<!-- page (\d+) -->[ \t]*$", markdown, flags=re.MULTILINE)
    for number, text in zip(pieces[1::2], pieces[2::2]):
        i = int(number) - 1
        if 0 <= i < total:
            pages[i] = text.strip()
    return pages


def _table_part(table: dict, page_index: int, page) -> dict:
    """A table waiting to be written (written at the very end, after tables split by a page break are joined)."""
    return {"grid": table["grid"], "kind": table["kind"], "page": page_index,
            "top": table["rect"].y0, "bottom": table["rect"].y1, "page_h": page.rect.height}


def _finish_parts(parts: list, table_style: str, stats: dict, warnings: list) -> list:
    """Joins tables split by a page break, then writes every table as Markdown / HTML text."""
    out, joined = [], []
    for part in parts:
        if isinstance(part, dict):
            k = len(out) - 1
            while k >= 0 and isinstance(out[k], str) and out[k].startswith("<!-- page "):
                k -= 1
            prev = out[k] if k >= 0 and isinstance(out[k], dict) else None
            if (prev and part["page"] == prev["page"] + 1 and prev["bottom"] > 0.75 * prev["page_h"]
                    and part["top"] < 0.25 * part["page_h"]
                    and T.column_count(prev["grid"]) == T.column_count(part["grid"])):
                rows = part["grid"][1:] if T.same_header(prev["grid"], part["grid"]) else part["grid"]
                prev["grid"] = prev["grid"] + rows
                joined.append(f"{prev['first']}–{part['page'] + 1}" if "first" in prev else f"{prev['page'] + 1}–{part['page'] + 1}")
                prev["page"], prev["bottom"] = part["page"], part["bottom"]
                del out[k + 1:]                   # a page marker cannot sit inside a table
                continue
        out.append(part)
    written, merged_html, borderless = [], 0, 0
    for item in out:
        if not isinstance(item, dict):
            written.append(item)
            continue
        text = T.render(item["grid"], table_style)
        if not text:
            continue
        written.append(text)
        stats["tables"] += 1
        borderless += item["kind"] == "borderless"
        merged_html += table_style == "auto" and T.has_merges(T.clean_grid(item["grid"]))
    if joined:
        warnings.append("A table that continued over a page break was joined into one table (pages " + ", ".join(joined) + ").")
    if borderless:
        warnings.append(f"{borderless} table(s) without lines were found by column alignment: check their columns.")
    if merged_html:
        warnings.append(f"{merged_html} table(s) have merged cells and were written as HTML tables to keep their layout.")
    return written


def convert_pdf(path: str, strip_repeats: bool = True, use_ocr: bool = True,
                extract_images: bool = False, page_markers: bool = True,
                image_dir: str = "images", progress=None,
                table_style: str = "auto", borderless: bool = True) -> dict:
    """
    Returns {"markdown", "images": {file name: bytes}, "warnings": [...], "stats": {...}}.
    progress(done_pages, total_pages) is called after every page (optional).
    """
    doc = pymupdf.open(path)
    total = len(doc)
    warnings, images = [], {}
    stats = {"pages": total, "headings": 0, "tables": 0, "images": 0, "ocr_pages": 0, "words": 0}
    if doc.needs_pass:
        raise ValueError("this PDF is password protected")

    pages_lines = [_collect_lines(doc[i]) for i in range(total)]
    levels = _heading_levels(pages_lines)
    repeated = _repeated_margin_text(pages_lines) if strip_repeats else set()
    can_ocr = use_ocr and tesseract_available()
    ocr_budget = MAX_OCR_PAGES
    scanned_without_ocr = []
    parts = []

    for index in range(total):
        page = doc[index]
        lines = [ln for ln in pages_lines[index]
                 if not (ln["margin"] and (PAGE_NUMBER.match(ln["text"])
                         or re.sub(r"\d+", "#", ln["text"].lower()) in repeated))]
        text_chars = sum(len(ln["text"]) for ln in lines)
        blocks = []

        if text_chars < OCR_MIN_CHARS:
            # no text layer: scanned page (or an image-only page)
            if can_ocr and ocr_budget > 0:
                try:
                    ocr_text = ocr_page(page)
                    ocr_budget -= 1
                    stats["ocr_pages"] += 1
                    blocks = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", ocr_text) if p.strip()]
                except RuntimeError as exc:
                    warnings.append(f"Page {index + 1}: {exc}")
            elif page.get_images():
                scanned_without_ocr.append(index + 1)
        else:
            tables = _ruled_tables(page)
            if borderless:
                tables += _borderless_tables(page, [t["rect"] for t in tables])
            emitted, run = set(), []
            # walk the lines; a table replaces the text lines that lie inside it
            for ln in lines:
                hit = next((i for i, t in enumerate(tables) if _inside(t["rect"], ln["bbox"])), None)
                if hit is None:
                    run.append(ln)
                    continue
                if hit not in emitted:
                    blocks += _lines_to_markdown(run, levels)
                    run = []
                    blocks.append(_table_part(tables[hit], index, page))
                    emitted.add(hit)
            blocks += _lines_to_markdown(run, levels)
            for i, t in enumerate(tables):
                if i not in emitted:
                    blocks.append(_table_part(t, index, page))

        if extract_images:
            for k, info in enumerate(page.get_images(full=True), start=1):
                xref = info[0]
                try:
                    img = doc.extract_image(xref)
                    if not img or img["width"] < 50 or img["height"] < 50 or len(img["image"]) < 3000:
                        continue
                    data, ext = img["image"], img["ext"].lower()
                    if ext not in ("png", "jpg", "jpeg"):
                        pix = pymupdf.Pixmap(doc, xref)
                        if pix.n - pix.alpha >= 4:
                            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                        data, ext = pix.tobytes("png"), "png"
                    name = f"page{index + 1}_img{k}.{ext}"
                    if name not in images:
                        images[name] = data
                        stats["images"] += 1
                        blocks.append(f"![Image from page {index + 1}]({image_dir}/{name})")
                except Exception:
                    continue

        stats["headings"] += sum(1 for b in blocks if isinstance(b, str) and b.startswith("#"))
        parts.append(f"<!-- page {index + 1} -->")      # always kept while converting: the Compare view needs them
        parts.extend(blocks)
        if progress:
            progress(index + 1, total)

    if scanned_without_ocr:
        shown = ", ".join(map(str, scanned_without_ocr[:8])) + ("…" if len(scanned_without_ocr) > 8 else "")
        hint = f"Install Tesseract: {INSTALL_HINT}" if use_ocr and not can_ocr else "OCR is switched off"
        warnings.append(f"{len(scanned_without_ocr)} page(s) are scanned images with no text (pages {shown}). {hint}.")
    if stats["ocr_pages"]:
        warnings.append(f"{stats['ocr_pages']} page(s) were read with OCR: no headings or formatting, check the text.")
    if not levels:
        warnings.append("No headings detected (all text has the same size).")
    if total > 0 and ocr_budget == 0 and can_ocr:
        warnings.append(f"OCR stopped after {MAX_OCR_PAGES} pages.")

    with_markers = clean_markdown(join_blocks(_finish_parts(parts, table_style, stats, warnings)))
    pages = _split_pages(with_markers, total)
    markdown = with_markers if page_markers else clean_markdown(PAGE_MARKER.sub("", with_markers))
    stats["words"] = len(markdown.split())
    if stats["words"] == 0:
        warnings.append("No text could be extracted.")
    doc.close()
    return {"markdown": markdown, "images": images, "warnings": warnings, "stats": stats, "pages": pages}
