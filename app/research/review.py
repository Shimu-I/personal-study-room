"""
review.py
---------
Phase 6: builds a literature-review table from the papers in one chat.

For every paper we:
  1. pick a few short excerpts (opening pages + passages about datasets,
     metrics, results and limitations),
  2. ask the local model to fill in a fixed list of fields,
  3. parse its answer into a dict and save it (so a finished paper is
     never re-processed if you stop half way).

Then the table can be edited in the app and exported to Excel / Markdown.
The model is small, so every cell is a DRAFT: the "Pages used" column
tells you where to double-check it.
"""

import io
import json
import os
import re
from datetime import datetime

from app.llm.model_choice import active_model
from app.llm.ollama_client import stream_chat_response
from app.rag.embeddings import embed_query
from app.rag.vector_store import get_opening_chunks, query_similar

REVIEWS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "documents", "reviews",
)

# Columns of the table, in order ("Paper" and "Pages used" are added by us)
FIELDS = [
    "Title", "Authors", "Year", "Research problem", "Method",
    "Dataset", "Metrics", "Key results", "Limitations", "Future work",
]
COLUMNS = ["Paper"] + FIELDS + ["Pages used"]
NOT_STATED = "not stated"

# Longest excerpt (characters) sent per chunk, so the prompt fits the context window
MAX_CHARS_PER_CHUNK = 1500

SYSTEM_PROMPT = (
    "You extract facts from academic papers for a literature review. "
    "Use ONLY the excerpts you are given. Never invent facts. "
    "If something is not in the excerpts, write: not stated."
)


# ------------------------------------------------------------------ storage
def _path(chat_id: str) -> str:
    return os.path.join(REVIEWS_DIR, f"{chat_id}.json")


def load_review(chat_id: str) -> dict:
    """Saved rows for this chat: {paper_file_name: {column: text}}."""
    try:
        with open(_path(chat_id), "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_review(chat_id: str, rows: dict):
    os.makedirs(REVIEWS_DIR, exist_ok=True)
    with open(_path(chat_id), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)


# --------------------------------------------------------------- extraction
def _pages_label(chunks: list) -> str:
    pages = []
    for c in chunks:
        label = (f"p.{c['page_start']}" if c["page_start"] == c["page_end"]
                 else f"pp.{c['page_start']}-{c['page_end']}")
        if label not in pages:
            pages.append(label)
    return ", ".join(pages)


def _pick_excerpts(chat_id: str, paper: str) -> list:
    """Opening pages (title, abstract) + passages about the other fields."""
    chunks = get_opening_chunks(chat_id, chunks_per_book=1, books=[paper])
    seen = {(c["page_start"], c["page_end"]) for c in chunks}
    queries = [
        "datasets, evaluation metrics and experimental results",
        "limitations, weaknesses and future work",
    ]
    for q in queries:
        for c in query_similar(embed_query(q), chat_id, n_results=1, books=[paper]):
            if (c["page_start"], c["page_end"]) not in seen:
                chunks.append(c)
                seen.add((c["page_start"], c["page_end"]))
    return chunks[:3]


def build_prompt(paper: str, chunks: list) -> str:
    excerpts = "\n\n".join(
        f"[{i}] ({_pages_label([c])}):\n{c['text'][:MAX_CHARS_PER_CHUNK]}"
        for i, c in enumerate(chunks, start=1)
    )
    lines = "\n".join(f"{name}: " for name in FIELDS)
    return (
        f"Excerpts from ONE research paper (file: {paper}):\n\n{excerpts}\n\n"
        "Fill in these fields from the excerpts. Reply with exactly these "
        "lines and nothing else. Keep each value to one or two short "
        f"sentences. Write '{NOT_STATED}' when the excerpts do not say.\n\n{lines}"
    )


def parse_fields(text: str) -> dict:
    """
    Turns 'Field: value' lines into a dict. Tolerates bullets, bold
    markers and values that continue on the next line.
    """
    result = {name: "" for name in FIELDS}
    current = None
    pattern = re.compile(
        r"^\s*[-*•#]*\s*\**\s*(" + "|".join(re.escape(n) for n in FIELDS) + r")\s*\**\s*:\s*\**\s*(.*)$",
        re.IGNORECASE,
    )
    canonical = {n.lower(): n for n in FIELDS}
    for line in text.splitlines():
        m = pattern.match(line)
        if m:
            current = canonical[m.group(1).lower()]
            result[current] = m.group(2).strip()
        elif current and line.strip():
            result[current] = (result[current] + " " + line.strip()).strip()
    for name in FIELDS:
        result[name] = result[name].strip(" *_") or NOT_STATED
    return result


def extract_paper(chat_id: str, paper: str) -> dict:
    """
    Fills one table row for one paper. Raises RuntimeError with a
    readable message if Ollama can't be reached.
    """
    chunks = _pick_excerpts(chat_id, paper)
    if not chunks:
        raise RuntimeError("no searchable text in this paper")
    reply = "".join(stream_chat_response(
        messages=[{"role": "user", "content": build_prompt(paper, chunks)}],
        system_prompt=SYSTEM_PROMPT, model=active_model(),
    ))
    if reply.startswith("⚠️"):
        raise RuntimeError(reply.lstrip("⚠️ ").strip())
    row = parse_fields(reply)
    if row["Title"] == NOT_STATED:
        row["Title"] = os.path.splitext(paper)[0]
    row["Paper"] = paper
    row["Pages used"] = _pages_label(chunks)
    return row


# ------------------------------------------------------------------ exports
def ordered_rows(rows: dict, papers: list) -> list:
    """Rows for the papers that still exist, in the sidebar order."""
    out = []
    for p in papers:
        if p in rows:
            out.append({c: str(rows[p].get(c, "")) for c in COLUMNS})
    return out


def build_review_markdown(rows: list, title: str = "Literature review") -> str:
    def cell(text):
        return str(text).replace("|", "/").replace("\n", " ")

    lines = [f"# {title}", "",
             f"_Exported {datetime.now().strftime('%Y-%m-%d %H:%M')} · drafted by a local AI model "
             "from excerpts — verify each cell against the cited pages._", ""]
    short = ["Paper", "Year", "Method", "Dataset", "Metrics", "Key results"]
    lines.append("| " + " | ".join(short) + " |")
    lines.append("|" + "---|" * len(short))
    for r in rows:
        lines.append("| " + " | ".join(cell(r[c]) for c in short) + " |")
    lines.append("")
    for r in rows:
        lines.append(f"## {r['Title']}")
        lines.append(f"*File: {r['Paper']} · Pages used: {r['Pages used']}*")
        lines.append("")
        for name in FIELDS[1:]:
            lines.append(f"- **{name}:** {r[name]}")
        lines.append("")
    return "\n".join(lines)


def build_review_xlsx(rows: list, title: str = "Literature review") -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side

    wb = Workbook()
    ws = wb.active
    ws.title = "Literature review"
    ws.append(COLUMNS)
    for r in rows:
        ws.append([r[c] for c in COLUMNS])

    head_fill = PatternFill("solid", fgColor="1E3A8A")
    thin = Side(style="thin", color="BFC8DA")
    widths = {"Paper": 28, "Title": 34, "Authors": 26, "Year": 8, "Pages used": 14}
    for col_index, name in enumerate(COLUMNS, start=1):
        letter = ws.cell(row=1, column=col_index).column_letter
        ws.column_dimensions[letter].width = widths.get(name, 38)
        head = ws.cell(row=1, column=col_index)
        head.font = Font(bold=True, color="FFFFFF")
        head.fill = head_fill
        head.alignment = Alignment(vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions

    notes = wb.create_sheet("About")
    notes.append([title])
    notes.append([f"Exported {datetime.now().strftime('%Y-%m-%d %H:%M')}"])
    notes.append(["Drafted by a local AI model from short excerpts of each paper. "
                  "Treat every cell as a draft and check it against the pages listed in 'Pages used'."])
    notes["A1"].font = Font(bold=True, size=14)
    notes.column_dimensions["A"].width = 110
    notes["A3"].alignment = Alignment(wrap_text=True)

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
