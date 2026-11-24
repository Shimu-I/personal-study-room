"""
chat_history.py
----------------
Handles saving and loading chat conversations to/from local disk.

Why JSON files instead of a database?
For Phase 1 we keep it extremely simple: every chat session is stored as
one .json file inside the /chat_history folder. Later phases can migrate
this to SQLite or ChromaDB metadata if needed, but plain JSON is easy to
read, debug, and never gets deleted automatically (as required).
"""

import json
import os
from datetime import datetime

# Folder where all chat session files live
CHAT_HISTORY_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "chat_history",
)


def _ensure_dir():
    """Make sure the chat_history folder exists before we read/write to it."""
    os.makedirs(CHAT_HISTORY_DIR, exist_ok=True)


def create_new_chat_id() -> str:
    """
    Generates a unique ID for a new chat session, based on the current
    timestamp. Example: 2026-09-10_14-32-05
    """
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def save_chat(chat_id: str, messages: list, module: str = "study_library"):
    """
    Saves a full chat conversation to disk as a JSON file.

    Parameters:
        chat_id (str): unique id for this chat (filename, no extension)
        messages (list): list of dicts like {"role": "user", "content": "..."}
        module (str): which module this chat belongs to
                       ("study_library", "research_studio", "dataset_lab")
    """
    _ensure_dir()
    file_path = os.path.join(CHAT_HISTORY_DIR, f"{chat_id}.json")

    data = {
        "chat_id": chat_id,
        "module": module,
        "updated_at": datetime.now().isoformat(),
        "messages": messages,
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_chat(chat_id: str) -> dict:
    """Loads a single chat session from disk. Returns None if not found."""
    _ensure_dir()
    file_path = os.path.join(CHAT_HISTORY_DIR, f"{chat_id}.json")
    if not os.path.exists(file_path):
        return None
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def delete_chat(chat_id: str) -> bool:
    """Permanently deletes one saved chat file. Returns True if it existed."""
    _ensure_dir()
    file_path = os.path.join(CHAT_HISTORY_DIR, f"{chat_id}.json")
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False


def list_all_chats() -> list:
    """
    Returns a list of all saved chats, sorted by most recently updated first.
    Each entry is a small summary dict (not the full messages) so the
    sidebar can display them quickly.
    """
    _ensure_dir()
    chats = []
    for filename in os.listdir(CHAT_HISTORY_DIR):
        if filename.endswith(".json"):
            file_path = os.path.join(CHAT_HISTORY_DIR, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                first_message = ""
                if data.get("messages"):
                    first_message = data["messages"][0].get("content", "")[:40]
                chats.append(
                    {
                        "chat_id": data["chat_id"],
                        "module": data.get("module", "study_library"),
                        "updated_at": data.get("updated_at", ""),
                        "preview": first_message or "New chat",
                    }
                )

    # Sort newest first
    chats.sort(key=lambda c: c["updated_at"], reverse=True)
    return chats
