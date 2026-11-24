"""
loader.py
---------
Saves uploaded dataset files (CSV, TSV, Excel, images, ZIP) inside the
project, per chat, and loads tables back as pandas DataFrames.

Files live in  documents/datasets/<chat_id>/ . ZIP files are unpacked
there (safely: no path tricks, capped size and file count).
"""

import io
import os
import shutil
import zipfile

from app import activity

import pandas as pd
import streamlit as st

DATASETS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "documents", "datasets",
)
TABLE_EXT = {".csv", ".tsv", ".xlsx"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}

MAX_ROWS = 200_000          # tables are cut here (the app says so)
MAX_ZIP_FILES = 3000
MAX_ZIP_BYTES = 500 * 1024 * 1024


def chat_dir(chat_id: str) -> str:
    return os.path.join(DATASETS_DIR, chat_id)


def _safe_name(name: str) -> str:
    return os.path.basename(name.replace("\\", "/")) or "file"


def _ext(path: str) -> str:
    return os.path.splitext(path)[1].lower()


# ------------------------------------------------------------------ saving
def save_upload(chat_id: str, filename: str, data: bytes) -> dict:
    """
    Stores one uploaded file. Returns {"saved": [relative paths], "skipped": [reasons]}.
    """
    base = chat_dir(chat_id)
    os.makedirs(base, exist_ok=True)
    filename = _safe_name(filename)
    ext = _ext(filename)
    activity.log("add_dataset", filename, section="dataset_lab")
    if ext == ".zip":
        return _save_zip(base, filename, data)
    if ext in TABLE_EXT:
        folder = ""
    elif ext in IMAGE_EXT:
        folder = "images"
    else:
        return {"saved": [], "skipped": [f"{filename}: unsupported type"]}
    target_dir = os.path.join(base, folder)
    os.makedirs(target_dir, exist_ok=True)
    with open(os.path.join(target_dir, filename), "wb") as f:
        f.write(data)
    return {"saved": [os.path.join(folder, filename) if folder else filename], "skipped": []}


def _save_zip(base: str, zip_name: str, data: bytes) -> dict:
    saved, skipped = [], []
    root = os.path.splitext(zip_name)[0]
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        return {"saved": [], "skipped": [f"{zip_name}: not a valid ZIP file"]}
    members = [m for m in archive.infolist() if not m.is_dir()]
    if len(members) > MAX_ZIP_FILES:
        return {"saved": [], "skipped": [f"{zip_name}: more than {MAX_ZIP_FILES} files"]}
    if sum(m.file_size for m in members) > MAX_ZIP_BYTES:
        return {"saved": [], "skipped": [f"{zip_name}: unpacks to more than 500 MB"]}
    for member in members:
        parts = [p for p in member.filename.replace("\\", "/").split("/") if p not in ("", ".", "..")]
        if not parts or parts[0] == "__MACOSX" or parts[-1].startswith("."):
            continue
        if _ext(parts[-1]) not in TABLE_EXT | IMAGE_EXT:
            continue
        rel = os.path.join(root, *parts)
        dest = os.path.abspath(os.path.join(base, rel))
        if not dest.startswith(os.path.abspath(base) + os.sep):  # zip-slip guard
            skipped.append(f"{member.filename}: unsafe path")
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with archive.open(member) as src, open(dest, "wb") as out:
            shutil.copyfileobj(src, out)
        saved.append(rel)
    if not saved:
        skipped.append(f"{zip_name}: no tables or images inside")
    return {"saved": saved, "skipped": skipped}


# ----------------------------------------------------------------- listing
def list_items(chat_id: str) -> dict:
    """{"tables": [rel paths], "image_groups": {folder rel path: [rel image paths]}}"""
    base = chat_dir(chat_id)
    tables, groups = [], {}
    for folder, _dirs, files in os.walk(base):
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(folder, name), base)
            if _ext(name) in TABLE_EXT:
                tables.append(rel)
            elif _ext(name) in IMAGE_EXT:
                groups.setdefault(os.path.dirname(rel) or ".", []).append(rel)
    return {"tables": sorted(tables), "image_groups": dict(sorted(groups.items()))}


def remove_item(chat_id: str, rel_path: str):
    """Removes one file or one whole image folder (inside this chat only)."""
    base = os.path.abspath(chat_dir(chat_id))
    target = os.path.abspath(os.path.join(base, rel_path))
    if not target.startswith(base + os.sep):
        return
    if os.path.isdir(target):
        shutil.rmtree(target, ignore_errors=True)
    elif os.path.exists(target):
        os.remove(target)


def abs_path(chat_id: str, rel_path: str) -> str:
    return os.path.join(chat_dir(chat_id), rel_path)


# ----------------------------------------------------------------- loading
def excel_sheets(path: str) -> list:
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True)
    try:
        return list(wb.sheetnames)
    finally:
        wb.close()


@st.cache_data(show_spinner=False)
def _load_cached(path: str, mtime: float, sheet):
    ext = _ext(path)
    if ext == ".xlsx":
        df = pd.read_excel(path, sheet_name=sheet or 0, nrows=MAX_ROWS + 1)
    else:
        sep = "\t" if ext == ".tsv" else ","
        df = None
        for encoding in ("utf-8", "latin-1"):
            try:
                df = pd.read_csv(path, sep=sep, nrows=MAX_ROWS + 1, encoding=encoding)
                if df.shape[1] == 1 and ext == ".csv":  # maybe ; or | separated
                    df = pd.read_csv(path, sep=None, engine="python", nrows=MAX_ROWS + 1, encoding=encoding)
                break
            except UnicodeDecodeError:
                continue
        if df is None:
            raise ValueError("could not read the file as text")
    truncated = len(df) > MAX_ROWS
    return df.iloc[:MAX_ROWS].copy(), truncated


def load_table(path: str, sheet=None):
    """Returns (DataFrame, truncated_flag). Raises ValueError with a readable message."""
    try:
        return _load_cached(path, os.path.getmtime(path), sheet)
    except pd.errors.EmptyDataError:
        raise ValueError("the file is empty")
    except Exception as exc:
        raise ValueError(str(exc)[:200])
