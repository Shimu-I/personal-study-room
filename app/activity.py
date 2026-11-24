"""
activity.py
-----------
Your personal activity log. It answers: what did I do, when, and for how long?

How it works (simple on purpose)
  * Every action (open a section, ask a question, add a file, convert, export ...)
    is added as ONE line to  activity/events.jsonl  on your own computer.
    Nothing is sent anywhere.
  * Time spent is ESTIMATED from the gaps between your actions:
        - a gap of up to 5 minutes counts as time spent in the section you were in
        - a longer gap is treated as a break (only 1 minute is credited at the end)
    The app cannot see your screen, so reading a long answer without clicking
    is counted only up to 5 minutes. The dashboard says "estimated" for that reason.
  * You control it: switch recording off, hide question text, or clear everything.

Event line (JSON):  {"t": "2026-11-21T14:05:09", "kind": "question",
                     "section": "study_library", "detail": "What is overfitting?", "seconds": 12.4}
"""

import json
import os
import threading
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACTIVITY_DIR = os.path.join(ROOT, "activity")
EVENTS_FILE = os.path.join(ACTIVITY_DIR, "events.jsonl")
SETTINGS_FILE = os.path.join(ACTIVITY_DIR, "settings.json")

IDLE_GAP_SECONDS = 5 * 60      # longer than this between two actions = a break
TAIL_SECONDS = 60              # credit given to the last action before a break
VIEW_EVERY_SECONDS = 60        # a "view" heartbeat is written at most once a minute per section
DETAIL_MAX = 80                # question / file text is cut to this length

SECTION_NAMES = {
    "study_library": "Study Library",
    "research_studio": "Research Studio",
    "dataset_lab": "Dataset Lab",
    "converter": "Converter",
    "practice": "Practice",
    "activity": "Activity",
}

# kind -> label shown in the dashboard
KIND_LABELS = {
    "app_open": "Opened the app",
    "view": "Working in section",
    "section": "Switched section",
    "question": "Asked a question",
    "answer": "Got an answer",
    "add_pdf": "Added a PDF",
    "add_dataset": "Added a dataset file",
    "convert": "Converted a file",
    "review": "Built a literature-review row",
    "baseline": "Ran an ML baseline",
    "export": "Exported / downloaded",
    "ocr": "Ran OCR",
    "cards_made": "Made flashcards",
    "card_review": "Reviewed a flashcard",
    "focus": "Focus timer session",
    "speed_test": "Ran a speed test",
}

_lock = threading.Lock()
_DEFAULTS = {"enabled": True, "save_text": True, "goal_minutes": 30}


# ---------------------------------------------------------------- settings
def get_settings() -> dict:
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return {**_DEFAULTS, **json.load(f)}
    except (OSError, ValueError):
        return dict(_DEFAULTS)


def set_settings(**changes) -> None:
    os.makedirs(ACTIVITY_DIR, exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump({**get_settings(), **changes}, f)


# ---------------------------------------------------------------- writing
def _current_section() -> str:
    try:
        import streamlit as st
        return st.session_state.get("active_module", "study_library")
    except Exception:
        return "study_library"


def log(kind: str, detail: str = "", section: str = None, seconds: float = None) -> None:
    """Adds one event. Never raises: a logging problem must not break the app."""
    try:
        settings = get_settings()
        if not settings["enabled"]:
            return
        text = " ".join(str(detail).split())[:DETAIL_MAX] if settings["save_text"] else ""
        event = {"t": datetime.now().isoformat(timespec="seconds"), "kind": kind,
                 "section": section or _current_section(), "detail": text}
        if seconds is not None:
            event["seconds"] = round(float(seconds), 1)
        os.makedirs(ACTIVITY_DIR, exist_ok=True)
        with _lock, open(EVENTS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
    except Exception:
        pass


def touch(section: str) -> None:
    """
    Called on every screen draw. Writes "app_open" once per browser session, "section"
    when you switch, and a "view" heartbeat at most once a minute while you keep working.
    """
    try:
        import streamlit as st
        state = st.session_state
        now = datetime.now()
        if "_act_session" not in state:
            state["_act_session"] = now.isoformat()
            state["_act_section"], state["_act_view_at"] = section, now
            log("app_open", section=section)
            return
        if state.get("_act_section") != section:
            state["_act_section"], state["_act_view_at"] = section, now
            log("section", SECTION_NAMES.get(section, section), section=section)
            return
        if (now - state.get("_act_view_at", now)).total_seconds() >= VIEW_EVERY_SECONDS:
            state["_act_view_at"] = now
            log("view", section=section)
    except Exception:
        pass


def clear_log() -> None:
    try:
        os.remove(EVENTS_FILE)
    except OSError:
        pass


# ---------------------------------------------------------------- reading
def load_events():
    """All events as a pandas DataFrame with the estimated active seconds of each event."""
    import pandas as pd
    rows = []
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    continue            # a half-written line is skipped
    except OSError:
        pass
    columns = ["t", "kind", "section", "detail", "seconds"]
    if not rows:
        return pd.DataFrame(columns=columns + ["active", "session"])
    df = pd.DataFrame(rows)
    for col in columns:
        if col not in df:
            df[col] = None
    df["t"] = pd.to_datetime(df["t"], errors="coerce")
    df = df.dropna(subset=["t"]).sort_values("t").reset_index(drop=True)
    df["detail"] = df["detail"].fillna("")
    df["section"] = df["section"].fillna("study_library")
    return add_active_time(df[columns])


def add_active_time(df):
    """Adds  active  (seconds credited to each event) and  session  (a number) columns."""
    gaps = df["t"].shift(-1) - df["t"]
    seconds = gaps.dt.total_seconds()
    active = seconds.where(seconds <= IDLE_GAP_SECONDS, TAIL_SECONDS).fillna(TAIL_SECONDS)
    df = df.copy()
    df["active"] = active.clip(lower=0)
    df.loc[df["section"] == "activity", "active"] = 0      # looking at this dashboard is not study time
    # a new session starts after a break (the previous event got only the tail credit)
    new_session = (seconds.shift(1) > IDLE_GAP_SECONDS).fillna(False)
    df["session"] = new_session.cumsum() + 1
    return df


def filter_range(df, days: int = None):
    """days=None -> everything; days=1 -> since midnight today; days=7 -> today and the 6 days before."""
    if df.empty or days is None:
        return df
    start = (datetime.now() - timedelta(days=days - 1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return df[df["t"] >= start]


def format_duration(seconds: float) -> str:
    seconds = int(round(seconds))
    if seconds < 60:
        return f"{seconds} s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min"
    return f"{minutes // 60} h {minutes % 60:02d} min"


def summary(df) -> dict:
    """Numbers for the top cards."""
    if df.empty:
        return {"active": 0, "sessions": 0, "questions": 0, "files": 0, "converted": 0, "days": 0}
    count = lambda *kinds: int(df["kind"].isin(kinds).sum())
    return {
        "active": float(df["active"].sum()),
        "sessions": int(df["session"].nunique()),
        "questions": count("question"),
        "files": count("add_pdf", "add_dataset"),
        "converted": count("convert"),
        "days": int(df["t"].dt.date.nunique()),
    }


# ---------------------------------------------------------------- goals and streaks
STREAK_MIN_MINUTES = 5          # a day counts for the streak when you were active at least this long


def minutes_by_day(df) -> dict:
    """{date: active minutes} (the Activity page itself is already excluded from  active)."""
    if df.empty:
        return {}
    daily = df.assign(day=df["t"].dt.date).groupby("day")["active"].sum() / 60
    return daily.to_dict()


def streaks(df, today=None) -> dict:
    """
    current: days in a row ending today (or yesterday, so an unfinished today doesn't reset it)
    best:    the longest run ever
    A day counts when you were active at least STREAK_MIN_MINUTES.
    """
    today = today or datetime.now().date()
    days = sorted(d for d, m in minutes_by_day(df).items() if m >= STREAK_MIN_MINUTES)
    if not days:
        return {"current": 0, "best": 0}
    best = run = 1
    for prev, nxt in zip(days, days[1:]):
        run = run + 1 if (nxt - prev).days == 1 else 1
        best = max(best, run)
    day_set, current = set(days), 0
    cursor = today if today in day_set else today - timedelta(days=1)
    while cursor in day_set:
        current += 1
        cursor -= timedelta(days=1)
    return {"current": current, "best": best}


def focus_seconds(df) -> float:
    """Total time recorded with the focus timer."""
    if df.empty:
        return 0.0
    return float(df.loc[df["kind"] == "focus", "seconds"].fillna(0).sum())
