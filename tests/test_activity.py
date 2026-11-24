"""Activity log: time estimate, streaks, summaries, privacy switch."""
import json
import os
import tempfile
from datetime import date, datetime, timedelta

import pytest

from app import activity
from app.llm import speed


@pytest.fixture()
def log_folder(monkeypatch):
    folder = tempfile.mkdtemp()
    monkeypatch.setattr(activity, "ACTIVITY_DIR", folder)
    monkeypatch.setattr(activity, "EVENTS_FILE", os.path.join(folder, "events.jsonl"))
    monkeypatch.setattr(activity, "SETTINGS_FILE", os.path.join(folder, "settings.json"))
    return folder


def write(events):
    with open(activity.EVENTS_FILE, "w") as f:
        for t, kind, section in events:
            f.write(json.dumps({"t": t.isoformat(timespec="seconds"), "kind": kind, "section": section, "detail": ""}) + "\n")


def test_time_estimate_gaps_and_breaks(log_folder):
    t = datetime(2026, 1, 5, 10, 0, 0)
    write([(t, "app_open", "study_library"),
           (t + timedelta(minutes=2), "question", "study_library"),      # 2 min credited to study
           (t + timedelta(minutes=4), "section", "converter"),           # 2 min to study
           (t + timedelta(minutes=9), "convert", "converter"),           # 5 min to converter
           (t + timedelta(minutes=40), "view", "converter")])            # break: only a 1 min tail after 'convert'
    df = activity.load_events()
    per = df.groupby("section")["active"].sum() / 60
    assert round(per["study_library"], 1) == 4.0
    assert round(per["converter"], 1) == 5 + 1 + 1                        # 5 + tail 1 (convert) + tail 1 (last view)
    assert df["session"].nunique() == 2


def test_activity_page_time_is_not_counted(log_folder):
    t = datetime(2026, 1, 5, 10, 0, 0)
    write([(t, "section", "activity"), (t + timedelta(minutes=3), "view", "study_library")])
    assert activity.load_events()["active"].iloc[0] == 0


def test_streaks(log_folder):
    base = datetime(2026, 3, 10, 9, 0, 0)
    events = []
    for d in (0, 1, 2, 5, 6):                                # run of 3, gap, run of 2 (ending "yesterday")
        day = base + timedelta(days=d)
        events += [(day + timedelta(minutes=m), "view", "study_library") for m in (0, 4, 8)]    # about 9 active minutes
    write(events)
    df = activity.load_events()
    assert activity.streaks(df, today=date(2026, 3, 17)) == {"current": 2, "best": 3}
    assert activity.streaks(df, today=date(2026, 3, 19)) == {"current": 0, "best": 3}


def test_privacy_switches(log_folder):
    activity.set_settings(save_text=False)
    activity.log("question", "secret question", section="study_library")
    assert json.loads(open(activity.EVENTS_FILE).readline())["detail"] == ""
    activity.set_settings(enabled=False)
    activity.log("question", "x", section="study_library")
    assert len(open(activity.EVENTS_FILE).readlines()) == 1
    activity.clear_log()
    assert activity.load_events().empty


def test_summary_counts(log_folder):
    t = datetime(2026, 1, 5, 10, 0, 0)
    write([(t, "question", "study_library"), (t + timedelta(minutes=1), "add_pdf", "study_library"),
           (t + timedelta(minutes=2), "convert", "converter"), (t + timedelta(minutes=3), "focus", "study_library")])
    s = activity.summary(activity.load_events())
    assert (s["questions"], s["files"], s["converted"], s["days"]) == (1, 1, 1, 1)


def test_speed_verdict_thresholds():
    ok = lambda w, f=1.0: {"ok": True, "words_per_s": w, "first_word_s": f}
    assert speed.verdict(ok(8))[0] == "✓ Fast"
    assert speed.verdict(ok(3))[0] == "✓ Usable"
    assert speed.verdict(ok(0.8))[0] == "⚠ Slow"
    assert speed.verdict({"ok": False, "error": "x"})[0] == "✕ Failed"
