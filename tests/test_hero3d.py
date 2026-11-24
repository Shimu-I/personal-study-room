"""Tests for the 3D Home picture (three.js): the files exist and the page is built correctly."""

from app.ui import hero3d


def test_vendored_files_exist_and_licence_is_kept():
    for name in ("three.min.js", "hero3d.html", "three.LICENSE.txt"):
        assert (hero3d.STATIC / name).is_file(), name
    assert "MIT" in (hero3d.STATIC / "three.LICENSE.txt").read_text()


def test_page_html_has_library_inlined_and_no_placeholder_left():
    hero3d._page_html.clear()
    html = hero3d._page_html()
    assert hero3d.PLACEHOLDER not in html
    assert "WebGLRenderer" in html and "prefers-reduced-motion" in html
    assert "http://" not in html.split("<script>")[2][:2000]  # scene code does not load anything from the web
