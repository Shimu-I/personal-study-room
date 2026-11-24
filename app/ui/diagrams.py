"""
diagrams.py
-----------
The two documentation diagrams, drawn as plain SVG (no extra library).
They use the app palette and are also exported to assets/*.png for the README.

    architecture_svg()  boxes: browser, Streamlit app, the packages inside app/, local storage, Ollama
    dataflow_svg()      two rows: "adding a file" and "asking a question"
"""

NAVY, TEXT = "#4C5A7D", "#2A3350"
LAV, BLUSH, SAGE, CREAM = "#E9E2F6", "#FCE3DC", "#E4EBDC", "#FFFBF5"
LINE = "#8E7CC3"


def _box(x, y, w, h, title, sub="", fill=CREAM, stroke=LINE, bold=True):
    lines = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>']
    ty = y + (h / 2 + 5 if not sub else h / 2 - 3)
    weight = "700" if bold else "500"
    lines.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="15" font-weight="{weight}" fill="{TEXT}">{title}</text>')
    if sub:
        lines.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 15}" text-anchor="middle" font-size="12.5" fill="{TEXT}">{sub}</text>')
    return "".join(lines)


def _arrow(x1, y1, x2, y2, label=""):
    out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{NAVY}" stroke-width="2" marker-end="url(#ah)"/>'
    if label:
        out += (f'<text x="{(x1 + x2) / 2 + 6}" y="{(y1 + y2) / 2 - 4}" font-size="12" fill="{TEXT}">{label}</text>')
    return out


def _wrap(width, height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{title}" '
        f'font-family="Inter, system-ui, Arial, sans-serif">'
        f'<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">'
        f'<path d="M0,0 L10,4 L0,8 z" fill="{NAVY}"/></marker></defs>'
        f'<rect width="{width}" height="{height}" fill="#FFF4E6" rx="14"/>{body}</svg>'
    )


def architecture_svg() -> str:
    b = []
    b.append(_box(330, 16, 240, 48, "You (web browser)", fill=BLUSH))
    b.append(_arrow(450, 64, 450, 94))
    # Streamlit app container
    b.append(f'<rect x="30" y="94" width="840" height="236" rx="16" fill="{LAV}" stroke="{LINE}" stroke-width="1.6"/>')
    b.append(f'<text x="48" y="120" font-size="14" font-weight="700" fill="{TEXT}">Streamlit app  (app.py  +  app/ui: top bar, pages, theme)</text>')
    mods = [
        ("parser/", "PDF text, OCR"), ("rag/", "chunks, embeddings, search"), ("llm/", "prompts, Ollama client"),
        ("datasets/", "profile, advice, baseline"), ("converter/", "PDF, Word to Markdown"),
        ("research/  practice/", "review table, flashcards"), ("activity  backup  auth", "log, zip, password"),
    ]
    for i, (t, s) in enumerate(mods):
        col, row = i % 4, i // 4
        b.append(_box(48 + col * 204, 138 + row * 90, 190, 76, t, s, fill=CREAM))
    # storage and ollama
    b.append(_arrow(300, 330, 300, 372, "files and index"))
    b.append(_box(60, 372, 480, 120, "", fill=SAGE))
    b.append(f'<text x="300" y="398" text-anchor="middle" font-size="15" font-weight="700" fill="{TEXT}">Local storage (your project folder)</text>')
    for i, t in enumerate(["documents/", "database/ (ChromaDB)", "chat_history/", "activity/"]):
        b.append(_box(76 + (i % 2) * 230, 410 + (i // 2) * 40, 210, 32, t, fill=CREAM, bold=False))
    b.append(_arrow(640, 330, 640, 372, "HTTP, localhost:11434"))
    b.append(_box(580, 372, 280, 120, "Ollama", "local model  qwen2.5:3b", fill=BLUSH))
    return _wrap(900, 510, "".join(b), "System architecture")


def dataflow_svg() -> str:
    b = []
    b.append(f'<text x="20" y="28" font-size="15" font-weight="700" fill="{TEXT}">A. Adding a file (once per file)</text>')
    row1 = [("PDF file", "uploaded"), ("Page text", "OCR if under 20 chars"), ("Chunks", "450 words, 60 overlap"),
            ("Embeddings", "BGE-small-en-v1.5"), ("ChromaDB", "per chat, on disk")]
    w, gap = 150, 22
    for i, (t, s) in enumerate(row1):
        x = 20 + i * (w + gap)
        b.append(_box(x, 44, w, 62, t, s, fill=LAV if i % 2 == 0 else CREAM))
        if i:
            b.append(_arrow(x - gap + 2, 75, x - 2, 75))
    b.append(f'<text x="20" y="162" font-size="15" font-weight="700" fill="{TEXT}">B. Asking a question</text>')
    row2 = [("Question", "your words"), ("Two searches", "meaning + exact words"), ("Merge", "rank fusion, top 3"),
            ("Prompt", "mode + excerpts + chat"), ("Ollama", "streams the answer")]
    for i, (t, s) in enumerate(row2):
        x = 20 + i * (w + gap)
        b.append(_box(x, 178, w, 62, t, s, fill=BLUSH if i % 2 == 0 else CREAM))
        if i:
            b.append(_arrow(x - gap + 2, 209, x - 2, 209))
    b.append(_arrow(826 - 78, 240, 826 - 78, 270))
    b.append(_box(560, 270, 266, 56, "Answer + page citations", "click a page to open it", fill=SAGE))
    b.append(_arrow(560, 298, 420, 298))
    b.append(_box(150, 270, 270, 56, "Page viewer", "original page, words marked", fill=CREAM))
    return _wrap(900, 346, "".join(b), "Data flow")
