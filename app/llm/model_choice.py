"""
model_choice.py
---------------
Which Ollama model the app uses. The default is DEFAULT_MODEL in config.py; you can
pick another installed model on the Activity page ("Model and speed"), and the choice
is remembered in settings.json next to app.py.
"""

import json
import os

from app.config import DEFAULT_MODEL

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SETTINGS_FILE = os.path.join(ROOT, "settings.json")


def _load() -> dict:
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def active_model() -> str:
    return _load().get("model") or DEFAULT_MODEL


def set_model(name: str) -> None:
    data = _load()
    if name and name != DEFAULT_MODEL:
        data["model"] = name
    else:
        data.pop("model", None)              # back to the default
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)
