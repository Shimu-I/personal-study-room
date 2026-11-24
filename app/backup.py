"""
backup.py
---------
One ZIP with everything of yours: uploaded books and datasets, the search index, chats,
flashcards, converter results, the activity log and settings.

To restore on this or another computer (the app must be stopped):
    cd <your-project-path>
    unzip -o <path-to-backup>/study-room-backup-YYYY-MM-DD.zip
"""

import io
import os
import zipfile
from datetime import date

from app.config import APP_VERSION

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# folders / files that hold your data (exports/ is left out: it can be made again)
INCLUDE = ["documents", "database", "chat_history", "activity", "settings.json"]
SKIP_SUFFIXES = (".tmp",)


def _files(root: str = ROOT) -> list:
    found = []
    for item in INCLUDE:
        path = os.path.join(root, item)
        if os.path.isfile(path):
            found.append(path)
        for folder, _dirs, names in os.walk(path):
            found += [os.path.join(folder, n) for n in names if not n.endswith(SKIP_SUFFIXES)]
    return found


def backup_size(root: str = ROOT) -> int:
    """Bytes of data that would go into the backup (before compression)."""
    return sum(os.path.getsize(p) for p in _files(root) if os.path.exists(p))


def human_size(num: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024 or unit == "GB":
            return f"{num:.0f} {unit}" if unit == "B" else f"{num:.1f} {unit}"
        num /= 1024


def build_backup(root: str = ROOT) -> bytes:
    """The backup ZIP as bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for path in _files(root):
            try:
                z.write(path, os.path.relpath(path, root))
            except OSError:
                continue                    # a file that vanished while zipping is skipped
        z.writestr("BACKUP_INFO.txt",
                   f"Personal Study Room backup\nApp version: {APP_VERSION}\nDate: {date.today()}\n\n"
                   "Restore (stop the app first):\n  cd <your-project-path>\n  unzip -o <this-file>\n")
    return buffer.getvalue()
