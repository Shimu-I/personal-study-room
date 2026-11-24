"""Converter: tables keep their layout (merged cells, no-line tables, tables over a page break)."""

import pytest

from app.converter import tables as T
from app.converter.docx_to_md import convert_docx
from app.converter.pdf_to_md import convert_pdf


def test_grid_to_markdown_keeps_columns_for_merged_cells():
    grid = [[T.cell("Group", colspan=2), T.cell("C")], [T.cell("a"), T.cell("b"), T.cell("c")]]
    md = T.render(grid, "markdown")
    assert md.splitlines()[0] == "| Group |  | C |"
    assert md.splitlines()[2] == "| a | b | c |"


def test_auto_style_uses_html_only_for_merges():
    plain = T.from_rows([["x", "y"], ["1", "2"]])
    merged = [[T.cell("wide", colspan=2)], [T.cell("1"), T.cell("2")]]
    assert T.render(plain, "auto").startswith("| x | y |")
    html = T.render(merged, "auto")
    assert html.startswith("<table>") and 'colspan="2"' in html


def test_html_escapes_text_and_keeps_bold_and_links():
    grid = [[T.cell("**bold** <script>x</script> [site](http://a.b)")], [T.cell("ok")]]
    html = T.render(grid, "html")
    assert "<b>bold</b>" in html and "&lt;script&gt;" in html and '<a href="http://a.b">site</a>' in html


def test_vertical_merge_in_matrix():
    grid = [[T.cell("A", rowspan=2), T.cell("B")], [T.cell("C")]]
    assert T.to_matrix(grid) == [["A", "B"], ["", "C"]]


def test_same_header_for_joined_tables():
    assert T.same_header(T.from_rows([["ID", "Item"], ["1", "a"]]), T.from_rows([["id", "item"], ["2", "b"]]))
    assert not T.same_header(T.from_rows([["ID"], ["1"]]), T.from_rows([["Other"], ["2"]]))


def test_docx_merged_cells(tmp_path):
    docx = pytest.importorskip("docx")
    d = docx.Document()
    t = d.add_table(rows=3, cols=3)
    t.cell(0, 0).merge(t.cell(0, 1)).text = "Group A"
    t.cell(0, 2).text = "C"
    for r in (1, 2):
        for c in range(3):
            t.cell(r, c).text = f"r{r}c{c}"
    t.cell(1, 0).merge(t.cell(2, 0))
    path = tmp_path / "t.docx"
    d.save(path)
    out = convert_docx(str(path))["markdown"]
    assert 'colspan="2"' in out and 'rowspan="2"' in out
    assert out.index("Group A") < out.index(">C<")            # C stays right of the merged cell
    md_only = convert_docx(str(path), table_style="markdown")["markdown"]
    assert md_only.splitlines()[0].startswith("| Group A |  | C |")


@pytest.fixture()
def table_pdf(tmp_path):
    pytest.importorskip("reportlab")
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table, TableStyle
    ss = getSampleStyleSheet()
    grid = TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)])
    merged = Table([["Results", "", ""], ["Method", "Score", "Time"], ["A", "1.0", "2s"]])
    merged.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("SPAN", (0, 0), (2, 0))]))
    bare = Table([["Name", "Year", "Venue"], ["BERT", "2018", "NAACL"], ["GPT-2", "2019", "OpenAI"], ["T5", "2020", "JMLR"]])
    bare.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1, colors.black), ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black)]))
    long = Table([["ID", "Item"]] + [[str(i), f"Item {i}"] for i in range(1, 70)], repeatRows=1)
    long.setStyle(grid)
    path = tmp_path / "t.pdf"
    SimpleDocTemplate(str(path), pagesize=A4).build([
        Paragraph("Report", ss["Title"]), merged, Paragraph("Borderless", ss["Heading2"]), bare,
        PageBreak(), Paragraph("Long", ss["Heading2"]), long])
    return str(path)


def test_pdf_merged_borderless_and_joined_tables(table_pdf):
    result = convert_pdf(table_pdf)
    md = result["markdown"]
    assert 'colspan="3"' in md                                   # merged header
    assert "| Name | Year | Venue |" in md                       # table without lines
    assert md.count("| Item ") == 70 or md.count("Item 69") == 1   # continued table written once
    assert md.count("| ID | Item |") == 1                         # header not repeated after the page break
    assert len(result["pages"]) == 3


def test_pdf_pages_sidecar_and_marker_option(table_pdf):
    without = convert_pdf(table_pdf, page_markers=False)
    assert "<!-- page" not in without["markdown"]
    assert any(p for p in without["pages"])
