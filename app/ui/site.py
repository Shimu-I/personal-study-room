"""
site.py
-------
The "website" part of the app: Home (one scrolling page), User guide and About.
These pages have NO sidebar. A horizontal top bar moves between them and into the app.

How navigation works (simple on purpose)
    st.session_state["page"] is one of:
        "home"    the landing page: hero, about, features, how it works
        "guide"   the user guide (app/ui/guide.py)
        "about"   technical information (app/ui/about.py)
        "app"     the workspace (top bar + chat; see app/ui/nav.py)
    go("guide") changes the page and reruns.
    go_to_section("features") shows Home and scrolls to that part of it.
    open_section("converter") jumps straight into one tool of the workspace.
"""

import streamlit as st

from app import activity
from app.chat_history import create_new_chat_id
from app.config import APP_VERSION, AUTHOR_NAME, GITHUB_URL
from app.ui.components import BRAND_SVG, esc
from app.ui.hero3d import render_hero3d
from app.ui.nav import run_script

SITE_PAGES = ("home", "guide", "docs", "about")

# key, title, description, colour class
SECTIONS = [
    ("study_library", "Study Library", "Ask questions about your own PDFs. Every answer lists the pages it used, and one click opens the page.", "lav"),
    ("research_studio", "Research Studio", "Read several papers at once, compare them, and build a literature-review table you can export.", "blush"),
    ("dataset_lab", "Dataset Lab", "Open a CSV or Excel file, check its quality, draw charts and try a first model in under a minute.", "sage"),
    ("converter", "Converter", "Turn PDF and Word files into clean Markdown. Tables keep their layout, and scanned pages are read with OCR.", "navy"),
    ("practice", "Practice", "Make flashcards from your books and review them on a schedule. Export them to Anki.", "lav"),
    ("activity", "Activity", "See what you studied and for how long. Set a daily goal, use the focus timer and make a backup.", "blush"),
]


# ------------------------------------------------------------- navigation
def go(page: str):
    st.session_state["page"] = page
    st.session_state["_to_top"] = True
    st.rerun()


def go_to_section(anchor: str):
    """Show the Home page and scroll to one of its sections ('top', 'about', 'features', 'how', 'start')."""
    st.session_state["page"] = "home"
    st.session_state["scroll_to"] = anchor
    st.rerun()


def open_section(key: str):
    """Jump into the workspace on one tool, with a clean chat (same as clicking it in the top bar)."""
    if st.session_state.get("active_module") != key:
        st.session_state["active_module"] = key
        st.session_state["current_chat_id"] = create_new_chat_id()
        st.session_state["messages"] = []
    st.session_state["page"] = "app"
    st.session_state["_to_top"] = True
    st.rerun()


def is_site_page() -> bool:
    return st.session_state.get("page", "home") in SITE_PAGES


def _scroll_if_asked():
    """After the page is drawn, smoothly scroll to the part the visitor asked for."""
    target = st.session_state.pop("scroll_to", None)
    if not target:
        return
    run_script(f"""
    var tries = 0;
    (function go() {{
      var d = window.parent.document, el = d.getElementById('psr-{target}');
      if (el) {{ el.scrollIntoView({{behavior: 'smooth', block: 'start'}}); }}
      else if (tries++ < 20) {{ setTimeout(go, 100); }}
    }})();
    """)


# ------------------------------------------------------------- top bar + footer
def render_topbar():
    """Brand on the left, links on the right. Also tells the stylesheet to hide the sidebar."""
    st.markdown('<span class="psr-site-flag"></span>', unsafe_allow_html=True)
    page = st.session_state.get("page", "home")
    brand, c_home, c_feat, c_how, c_guide, c_docs, c_about, c_app = st.columns(
        [2.4, 0.9, 1.1, 1.5, 1.4, 1.35, 1.0, 1.5], vertical_alignment="center")
    brand.markdown(
        f'<span class="psr-sitenav"></span><div class="psr-topbar-brand"><div class="psr-brand-mark">{BRAND_SVG}</div>'
        f'<div class="psr-topbar-name">Personal Study Room</div></div>', unsafe_allow_html=True)
    if c_home.button("Home", key="top_home", use_container_width=True, type="primary" if page == "home" else "secondary"):
        go_to_section("top")
    if c_feat.button("Features", key="top_features", use_container_width=True):
        go_to_section("features")
    if c_how.button("How it works", key="top_how", use_container_width=True):
        go_to_section("how")
    if c_guide.button("User guide", key="top_guide", use_container_width=True, type="primary" if page == "guide" else "secondary"):
        go("guide")
    if c_docs.button("Docs", key="top_docs", use_container_width=True, type="primary" if page == "docs" else "secondary",
                     help="Technical documentation"):
        go("docs")
    if c_about.button("About", key="top_about", use_container_width=True, type="primary" if page == "about" else "secondary"):
        go("about")
    if c_app.button("Open app", key="top_app", use_container_width=True, type="primary"):
        open_section(st.session_state.get("active_module", "study_library"))
    st.markdown('<div id="psr-top"></div>', unsafe_allow_html=True)


def render_footer():
    st.divider()
    links = []
    if GITHUB_URL:
        links.append(f'<a href="{esc(GITHUB_URL)}" target="_blank" rel="noopener">GitHub</a>')
    author = f" · Built by {esc(AUTHOR_NAME)}" if AUTHOR_NAME else ""
    st.markdown(
        f'<div class="psr-foot"><b>Personal Study Room</b> · {esc(APP_VERSION)}{author}<br>'
        f'Runs on your computer. Your files are never uploaded anywhere.'
        f'{"<br>" + " · ".join(links) if links else ""}</div>', unsafe_allow_html=True)
    a, b, e, c, d = st.columns(5)
    if a.button("Home", key="foot_home", use_container_width=True):
        go_to_section("top")
    if b.button("User guide", key="foot_guide", use_container_width=True):
        go("guide")
    if e.button("Documentation", key="foot_docs", use_container_width=True):
        go("docs")
    if c.button("About", key="foot_about", use_container_width=True):
        go("about")
    if d.button("Open app", key="foot_app", use_container_width=True):
        open_section(st.session_state.get("active_module", "study_library"))


# ------------------------------------------------------------- home
def _today_line():
    """A small 'your day' line, shown only when there is something to show."""
    try:
        df = activity.load_events()
        if df.empty:
            return
        minutes = int(round(float(activity.filter_range(df, 1)["active"].sum()) / 60))
        streak = activity.streaks(df)["current"]
        goal = int(activity.get_settings().get("goal_minutes", 30))
    except Exception:
        return
    st.markdown(
        f'<div class="psr-today">Today: <b>{minutes} of {goal} min</b> · Streak: <b>{streak} day{"" if streak == 1 else "s"}</b></div>',
        unsafe_allow_html=True)


_MOCK = """
<div class="psr-mock" aria-label="Example of an answer with page citations">
  <div class="psr-mock-bar"><i></i><i></i><i></i><span>Study Library · example</span></div>
  <div class="psr-mock-q">What loss function does the paper use?</div>
  <div class="psr-mock-a">The model is trained with cross-entropy loss and label smoothing of 0.1, as described in the training section.
    <div class="psr-mock-chips"><span>📄 Transformers.pdf · p. 7</span><span>📄 Transformers.pdf · p. 8</span></div>
  </div>
  <div class="psr-mock-input">Ask a question about your documents…</div>
</div>
"""


def render_home():
    render_topbar()

    # ---- Hero
    left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            '<div class="psr-hero"><span class="psr-eyebrow">Private · Free · Runs on your computer</span>'
            '<h1>Study from your own books, quietly and privately.</h1>'
            '<p>Add a PDF, ask a question and get an answer with the page it came from. '
            'No account, no cloud, no cost.</p></div>', unsafe_allow_html=True)
        b1, b2 = st.columns([1.2, 1])
        if b1.button(":material/arrow_forward: Get started", type="primary", key="hero_open", use_container_width=True):
            open_section("study_library")
        if b2.button("Read the guide", key="hero_guide", use_container_width=True):
            go("guide")
        _today_line()
    with right:
        render_hero3d()

    # ---- About
    st.markdown('<div id="psr-about"></div><div class="psr-h2">Why this exists</div>', unsafe_allow_html=True)
    a, b = st.columns(2, gap="large")
    a.markdown("**The problem.** Most AI study tools need the internet, ask you to upload your private books and notes "
               "to a website, and charge a monthly fee. When the Wi-Fi or the power is out, studying with them stops.")
    b.markdown("**What this does.** Personal Study Room reads your files once, on your computer. "
               "When you ask something, it finds the few relevant passages and a small local AI model answers from them, "
               "citing the pages so you can check. Once set up it needs no internet, so a laptop on battery can keep "
               "you studying through a power cut or a Wi-Fi outage.")

    # ---- Features (a plain list, not a wall of cards)
    st.markdown('<div id="psr-features"></div><div class="psr-h2">What you can do</div>'
                '<div class="psr-lead">Six tools that share one workspace.</div>', unsafe_allow_html=True)
    for key, title, text, color in SECTIONS:
        c1, c2, c3 = st.columns([1.3, 3.2, 1], vertical_alignment="center")
        c1.markdown(f'<div class="psr-feat"><span class="psr-dot {color}"></span><span class="psr-feat-name">{esc(title)}</span></div>',
                    unsafe_allow_html=True)
        c2.markdown(f'<div class="psr-feat-text">{esc(text)}</div>', unsafe_allow_html=True)
        if c3.button("Open", key=f"feat_open_{key}", use_container_width=True, help=f"Open {title}"):
            open_section(key)
        st.markdown('<hr class="psr-hair">', unsafe_allow_html=True)

    # ---- How it works
    st.markdown('<div id="psr-how"></div><div class="psr-h2">How it works</div>', unsafe_allow_html=True)
    steps = [
        ("Add a file", "Press Library, then drop in a PDF. It is read and indexed on your computer. Scanned pages are read with OCR."),
        ("Ask a question", "Type it in plain words. The app finds the best passages and the model answers using only those."),
        ("Check the page", "Every answer lists the pages it used. Click one to see the original page and confirm."),
    ]
    cols = st.columns(3, gap="large")
    for n, (col, (title, text)) in enumerate(zip(cols, steps), 1):
        col.markdown(f'<div class="psr-step"><div class="psr-step-n">{n}</div><h3>{esc(title)}</h3><p>{esc(text)}</p></div>',
                     unsafe_allow_html=True)

    # ---- Start
    st.markdown('<div id="psr-start"></div>', unsafe_allow_html=True)
    st.markdown('<div class="psr-cta"><h2>Ready when you are</h2>'
                '<p>Open the workspace and add your first PDF. The user guide covers the first five minutes step by step.</p></div>',
                unsafe_allow_html=True)
    s1, s2, _ = st.columns([1.2, 1.2, 2.6])
    if s1.button(":material/arrow_forward: Open the app", type="primary", key="cta_open", use_container_width=True):
        open_section("study_library")
    if s2.button("First time? Start here", key="cta_guide", use_container_width=True):
        go("guide")
    st.markdown('<div class="psr-note ok" style="margin-top:20px"><p><b>✓ Works offline.</b> After the one-time setup nothing leaves your computer. '
                'A small model on a normal laptop is slower and less sharp than the big online ones, so always check the cited page.</p></div>',
                unsafe_allow_html=True)
    render_footer()
    _scroll_if_asked()


# ------------------------------------------------------------- guide + about pages
def render_guide():
    from app.ui.guide import render_guide_body
    render_topbar()
    st.markdown('<div class="psr-pagehead"><h1>User guide</h1>'
                '<p>Short, step-by-step help for every part of the app.</p></div>', unsafe_allow_html=True)
    render_guide_body()
    st.markdown("&nbsp;")
    if st.button(":material/arrow_forward: Open the app", type="primary", key="guide_open"):
        open_section(st.session_state.get("active_module", "study_library"))
    render_footer()


def render_about():
    from app.ui.about import render_about_body
    render_topbar()
    st.markdown('<div class="psr-pagehead"><h1>About</h1>'
                '<p>What the project is, how it answers, and what it cannot do.</p></div>', unsafe_allow_html=True)
    render_about_body()
    render_footer()


def render_docs():
    from app.ui.docs import render_docs_body
    render_topbar()
    st.markdown('<div class="psr-pagehead"><h1>Documentation</h1>'
                '<p>How the project is built, how to run and reproduce it, and what has and has not been tested.</p></div>',
                unsafe_allow_html=True)
    render_docs_body()
    render_footer()
