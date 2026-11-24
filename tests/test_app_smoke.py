"""
Smoke test: every screen of the real app opens without an error.
Uses Streamlit's own test runner (no browser). Your data folders are not touched:
the activity log and settings are redirected to a temporary folder.
"""
import os
import tempfile

import pytest

pytest.importorskip("streamlit.testing.v1")
from streamlit.testing.v1 import AppTest

from app import activity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ["study_library", "research_studio", "dataset_lab", "converter", "practice", "activity"]


@pytest.fixture(autouse=True)
def private_activity_folder(monkeypatch):
    folder = tempfile.mkdtemp()
    monkeypatch.setattr(activity, "ACTIVITY_DIR", folder)
    monkeypatch.setattr(activity, "EVENTS_FILE", os.path.join(folder, "events.jsonl"))
    monkeypatch.setattr(activity, "SETTINGS_FILE", os.path.join(folder, "settings.json"))


@pytest.mark.parametrize("module", MODULES)
def test_screen_opens_without_error(module):
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.session_state["active_module"] = module
    at.session_state["page"] = "app"
    at.run()
    assert not at.exception, [e.value for e in at.exception]


def test_app_starts_on_home_without_sidebar():
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["page"] == "home"
    assert len(at.sidebar.button) == 0          # no sidebar controls on Home


@pytest.mark.parametrize("page", ["guide", "about"])
def test_site_pages_open(page):
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.session_state["page"] = page
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.sidebar.button) == 0


def test_home_buttons_navigate():
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    next(b for b in at.button if b.key == "feat_open_converter").click().run()
    assert at.session_state["page"] == "app" and at.session_state["active_module"] == "converter"
    assert not at.exception, [e.value for e in at.exception]
    next(b for b in at.button if b.key == "nav_practice").click().run()          # top bar switches tool
    assert at.session_state["active_module"] == "practice" and not at.exception
    next(b for b in at.button if b.key == "nav_guide").click().run()
    assert at.session_state["page"] == "guide" and not at.exception
    next(b for b in at.button if b.key == "top_about").click().run()
    assert at.session_state["page"] == "about" and not at.exception
    next(b for b in at.button if b.key == "top_features").click().run()
    assert at.session_state["page"] == "home" and "scroll_to" not in at.session_state  # consumed after drawing
    next(b for b in at.button if b.key == "top_app").click().run()
    next(b for b in at.button if b.key == "nav_brand").click().run()
    assert at.session_state["page"] == "home"


def test_password_screen_blocks_until_correct(monkeypatch):
    monkeypatch.setenv("PSR_PASSWORD", "open-sesame")
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    assert not at.exception
    assert len(at.text_input) == 1 and not at.sidebar.button          # only the login form is shown

    at.text_input[0].set_value("wrong")
    at.button[0].click().run()                                         # the form's "Open" button
    assert any("Wrong password" in e.value for e in at.error)
    assert not at.session_state["psr_authed"] if "psr_authed" in at.session_state else True

    at.text_input[0].set_value("open-sesame")
    at.button[0].click().run()
    assert at.session_state["psr_authed"] is True
    assert at.session_state["page"] == "home" and not at.exception    # unlocked: the Home page (no sidebar) is shown


def test_activity_screen_with_data_and_converter_compare_free_paths():
    """The Activity page with a real log (cards, charts, sessions) must also open without an error."""
    from datetime import datetime, timedelta
    now = datetime.now().replace(microsecond=0)
    events = []
    for d in range(3):
        for m, (kind, section) in enumerate([("app_open", "study_library"), ("question", "study_library"),
                                             ("convert", "converter"), ("review", "practice"), ("focus", "practice")]):
            events.append((now - timedelta(days=d, minutes=30 - m * 3), kind, section))
    with open(activity.EVENTS_FILE, "w") as f:
        import json
        for t, kind, section in events:
            f.write(json.dumps({"t": t.isoformat(timespec="seconds"), "kind": kind, "section": section,
                                "detail": "x", "seconds": 5.0}) + "\n")
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.session_state["active_module"] = "activity"
    at.session_state["page"] = "app"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.metric) >= 7                      # streaks + the five summary cards


def test_docs_page_opens_and_every_section_renders():
    from app.ui.docs_content import SECTIONS
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.session_state["page"] = "docs"
    for sec in SECTIONS:
        at.session_state["doc_section"] = sec["id"]
        at.run()
        assert not at.exception, (sec["id"], [e.value for e in at.exception])


def test_docs_search_finds_sections_and_ignores_nonsense():
    from app.ui.docs import search
    ids = [s["id"] for s, _snip, _n in search("tesseract")]
    assert "install" in ids and "troubleshooting" in ids
    assert search("zzzqqqxxx") == [] and search("   ") == []


def test_docs_have_no_placeholder_text_and_known_counts():
    from app.ui.docs import section_text
    from app.ui.docs_content import SECTIONS, TESTS
    assert len(SECTIONS) == 15 and sum(n for _f, n, _c in TESTS) == 52
    for sec in SECTIONS:
        assert len(section_text(sec)) > 150, sec["id"]
        assert "TODO" not in section_text(sec)
