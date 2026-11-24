"""
store.py
--------
Runs a conversion and keeps the results on disk in documents/markdown/:

    <name>.md          the Markdown
    <name>.json        small info file (source name, stats, warnings, date)
    <name>_images/     extracted pictures (only if you asked for them)
"""

import io
import json
import os
import re
import shutil
import tempfile
import zipfile
from datetime import datetime

from app.converter.docx_to_md import convert_docx
from app.converter.pdf_to_md import convert_pdf

MARKDOWN_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "documents", "markdown",
)
SUPPORTED = (".pdf", ".docx")


def safe_stem(filename: str) -> str:
    stem = os.path.splitext(os.path.basename(filename.replace("\\", "/")))[0]
    return re.sub(r"[^\w\-. ]+", "_", stem).strip(" .") or "document"


def result_stem(filename: str) -> str:
    """
    Name of the saved result. Normally the file name without its extension; but if
    report.pdf was already converted and now report.docx arrives, the second one gets
    "report-docx" so it does not overwrite the first. Converting the SAME file again
    replaces its old result (that is how re-converting with other options works).
    """
    stem = safe_stem(filename)
    try:
        with open(os.path.join(MARKDOWN_DIR, stem + ".json"), encoding="utf-8") as f:
            source = json.load(f).get("source", filename)
    except (OSError, ValueError):
        return stem
    if source == filename:
        return stem
    return f"{stem}-{os.path.splitext(filename)[1].lower().lstrip('.')}"


def convert_bytes(filename: str, data: bytes, options: dict, progress=None) -> dict:
    """Converts one uploaded file. Raises ValueError with a readable reason."""
    ext = os.path.splitext(filename)[1].lower()
    if ext not in SUPPORTED:
        raise ValueError("only .pdf and .docx files are supported")
    stem = result_stem(filename)
    image_dir = f"{stem}_images"
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "input" + ext)
        with open(path, "wb") as f:
            f.write(data)
        try:
            if ext == ".pdf":
                result = convert_pdf(
                    path, strip_repeats=options.get("strip_repeats", True), use_ocr=options.get("ocr", True),
                    extract_images=options.get("images", False), page_markers=options.get("page_markers", True),
                    image_dir=image_dir, progress=progress, table_style=options.get("table_style", "auto"),
                    borderless=options.get("borderless", True))
                result["source_pdf"] = data          # kept so the Compare view can show the original page
                return result
            return convert_docx(path, extract_images=options.get("images", False), image_dir=image_dir,
                                table_style=options.get("table_style", "auto"))
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"could not read this file ({str(exc)[:120]})")


def save_result(filename: str, result: dict) -> str:
    """Writes a result to documents/markdown/. Returns the stem used."""
    os.makedirs(MARKDOWN_DIR, exist_ok=True)
    stem = result_stem(filename)
    with open(os.path.join(MARKDOWN_DIR, stem + ".md"), "w", encoding="utf-8") as f:
        f.write(result["markdown"])
    image_folder = os.path.join(MARKDOWN_DIR, stem + "_images")
    shutil.rmtree(image_folder, ignore_errors=True)
    if result["images"]:
        os.makedirs(image_folder)
        for name, blob in result["images"].items():
            with open(os.path.join(image_folder, name), "wb") as f:
                f.write(blob)
    if result.get("source_pdf"):
        with open(os.path.join(MARKDOWN_DIR, stem + ".src.pdf"), "wb") as f:
            f.write(result["source_pdf"])
        with open(os.path.join(MARKDOWN_DIR, stem + ".pages.json"), "w", encoding="utf-8") as f:
            json.dump(result.get("pages", []), f, ensure_ascii=False)
    info = {"source": filename, "stats": result["stats"], "warnings": result["warnings"],
            "converted_at": datetime.now().isoformat(timespec="seconds")}
    with open(os.path.join(MARKDOWN_DIR, stem + ".json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    return stem


def list_results() -> list:
    """Saved conversions, newest first: [{stem, source, stats, warnings, converted_at}]"""
    rows = []
    if not os.path.isdir(MARKDOWN_DIR):
        return rows
    for name in os.listdir(MARKDOWN_DIR):
        if not name.endswith(".md"):
            continue
        stem = name[:-3]
        try:
            with open(os.path.join(MARKDOWN_DIR, stem + ".json"), encoding="utf-8") as f:
                info = json.load(f)
        except (OSError, ValueError):
            info = {"source": name, "stats": {}, "warnings": [], "converted_at": ""}
        rows.append({"stem": stem, **info})
    return sorted(rows, key=lambda r: r.get("converted_at", ""), reverse=True)


def read_markdown(stem: str) -> str:
    with open(os.path.join(MARKDOWN_DIR, stem + ".md"), encoding="utf-8") as f:
        return f.read()


def compare_data(stem: str):
    """(path of the original PDF, list of Markdown per page) or None when this result has no original."""
    pdf = os.path.join(MARKDOWN_DIR, stem + ".src.pdf")
    try:
        with open(os.path.join(MARKDOWN_DIR, stem + ".pages.json"), encoding="utf-8") as f:
            pages = json.load(f)
    except (OSError, ValueError):
        return None
    return (pdf, pages) if os.path.exists(pdf) and pages else None


def image_files(stem: str) -> dict:
    folder = os.path.join(MARKDOWN_DIR, stem + "_images")
    if not os.path.isdir(folder):
        return {}
    out = {}
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), "rb") as f:
            out[name] = f.read()
    return out


def remove_result(stem: str):
    for suffix in (".md", ".json", ".src.pdf", ".pages.json"):
        try:
            os.remove(os.path.join(MARKDOWN_DIR, stem + suffix))
        except OSError:
            pass
    shutil.rmtree(os.path.join(MARKDOWN_DIR, stem + "_images"), ignore_errors=True)


def build_zip(stems: list) -> bytes:
    """One ZIP with each .md plus its pictures folder (links stay valid)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for stem in stems:
            z.writestr(stem + ".md", read_markdown(stem))
            for name, blob in image_files(stem).items():
                z.writestr(f"{stem}_images/{name}", blob)
    return buffer.getvalue()
