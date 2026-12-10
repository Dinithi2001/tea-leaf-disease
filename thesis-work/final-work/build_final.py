import json
import re
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageOps

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.shared import Inches, Mm, Pt, RGBColor

work = Path(__file__).resolve().parent
project = work.parent.parent
final = project / "thesis-work" / "TeaLeafDisease_Thesis_Final.docx"
lines = (work / "final-thesis.md").read_text(encoding="utf-8").splitlines()
doc = Document()
doc.core_properties.title = "Integrating Ontology with Deep Learning for Knowledge-Based Tea Leaf Disease Prediction"
doc.core_properties.author = "P.H.D Madushika"
doc.core_properties.subject = "CSC4046 Research Project, University of Ruhuna"
sec = doc.sections[0]
sec.page_width, sec.page_height = Mm(210), Mm(297)
sec.left_margin, sec.right_margin = Mm(29.4), Mm(24.0)
sec.top_margin, sec.bottom_margin = Mm(25.4), Mm(24.0)
sec.footer_distance = Mm(12)
sec.different_first_page_header_footer = True
content_width = sec.page_width - sec.left_margin - sec.right_margin


def element(tag, **attrs):
    node = OxmlElement(f"w:{tag}")
    for name, value in attrs.items():
        node.set(qn(f"w:{name}"), str(value))
    return node


def style(name, size, after, before=0, bold=False, keep=False, line=1.15):
    s = doc.styles[name] if name in doc.styles else doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    s.font.name = "Times New Roman"
    s.font.size = Pt(size)
    s.font.bold = bold
    s.font.color.rgb = RGBColor.from_string("000000")
    s.font.italic = False
    f = s.paragraph_format
    f.space_before, f.space_after = Pt(before), Pt(after)
    f.line_spacing = line
    f.keep_with_next, f.widow_control = keep, True
    return s


style("Normal", 12, 6, line=1.10)
for level, size, pad in [(1, 17, 0), (2, 13, 10), (3, 12, 7)]:
    h = style(f"Heading {level}", size, 5 if level > 1 else 12, pad, True, True)
    h.paragraph_format.keep_together = True
style("Cover University", 16, 42, 70, True, True)
style("Cover Title", 22, 36, 0, True, True)
style("Cover Details", 12, 11, 0, False, True)
style("Cover Note", 12, 0, 26)
style("Contents Title", 17, 12, 0, True, True)
style("Contents Main", 11, 4, 4, True, False, 1.04)
toc_sub = style("Contents Sub", 10.5, 2, 0, False, False, 1.02)
toc_sub.paragraph_format.left_indent = Mm(5)
style("Thesis Caption", 11, 6, 7, True, True)
style("Thesis Figure Caption", 11, 9, 2, True, False)
style("Thesis Exhibit", 11, 3, 3, False, True)
style("Thesis Table Body", 10.5, 0, 0, False, False, 1.08)
style("Thesis Table Header", 10.5, 0, 0, True, True, 1.08)
style("Thesis Equation", 12, 10, 5)
style("Thesis Question", 12, 5).paragraph_format.left_indent = Mm(5)
style("List Bullet", 12, 5)
sref = style("Thesis Reference", 11, 7)
sref.paragraph_format.left_indent = Mm(6)
sref.paragraph_format.first_line_indent = Mm(-6)
sref.paragraph_format.keep_together = True
style("Footer", 10.5, 0)


def add_link(p, label, target, internal=False):
    link = element("hyperlink", **({"anchor": target, "history": 1} if internal else {}))
    if not internal:
        rid = p.part.relate_to(target, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        link.set(qn("r:id"), rid)
    run = element("r")
    if not internal:
        props = element("rPr")
        props.append(element("color", val="294D60"))
        props.append(element("u", val="single"))
        run.append(props)
    t = element("t")
    if label[:1] == " ":
        t.set(qn("xml:space"), "preserve")
    t.text = label
    run.append(t)
    link.append(run)
    p._p.append(link)


def field(p, command, value=""):
    item = element("fldSimple", instr=command)
    r = element("r")
    t = element("t")
    t.text = str(value)
    r.append(t)
    item.append(r)
    p._p.append(item)


p = sec.footer.paragraphs[0]
p.style = doc.styles["Footer"]
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
field(p, " PAGE ", "1")

for label, name in [
    ("UNIVERSITY OF RUHUNA", "Cover University"),
    (doc.core_properties.title, "Cover Title"),
    ("CSC4046 Research Project", "Cover Details"),
    ("P.H.D Madushika (SC/2021/12397)", "Cover Details"),
    ("Supervisor  Prof. (Mrs) W.A. Indika", "Cover Details"),
    ("November 2026", "Cover Details"),
    ("Submitted to the Department of Computer Science, University of Ruhuna, in partial fulfilment of the requirements for the Bachelor of Computer Science Special Degree Programme.", "Cover Note"),
]:
    p = doc.add_paragraph(label, name)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

heads = {n: (len(m[1]), m[2]) for n, line in enumerate(lines) if (m := re.match(r"^(#{1,3}) (.+)$", line))}
pages = json.loads((work / "toc-pages.json").read_text(encoding="utf-8-sig"))
p = doc.add_paragraph("Table of Contents", "Contents Title")
p.paragraph_format.page_break_before = True
for n, (level, title) in heads.items():
    if level <= 2:
        p = doc.add_paragraph(style="Contents Main" if level == 1 else "Contents Sub")
        p.paragraph_format.tab_stops.add_tab_stop(content_width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        add_link(p, title, f"Section_{n}", internal=True)
        p.add_run().add_tab()
        field(p, f" PAGEREF Section_{n} ", pages[title])

widths = {
    "3.1": [0.23, 0.31, 0.46], "3.2": [0.38, 0.16, 0.27, 0.19],
    "3.3": [0.20, 0.26, 0.13, 0.41], "3.4": [0.36, 0.64],
    "3.5": [0.18, 0.24, 0.58], "4.1": [0.31, 0.17, 0.15, 0.17, 0.20],
    "4.2": [0.26, 0.15, 0.18, 0.14, 0.13, 0.14],
    "4.3": [0.26, 0.19, 0.16, 0.23, 0.16], "4.4": [0.25, 0.56, 0.19],
    "4.5": [0.24, 0.18, 0.24, 0.34], "A.1": [0.27, 0.73],
    "B.1": [0.09, 0.20, 0.47, 0.24], "C.1": [0.42, 0.58],
}


def add_table(rows, key):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.autofit = False
    pr = table._tbl.tblPr
    cols = [int(frac * content_width) for frac in widths[key]]
    for col, size in zip(table.columns, cols):
        col.width = size
    borders = element("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(element(side, val="single", sz=5, color="BDC8C0"))
    pr.append(borders)
    margins = element("tblCellMar")
    for side, size in (("top", 63), ("bottom", 63), ("left", 93), ("right", 93)):
        margins.append(element(side, w=size, type="dxa"))
    pr.append(margins)
    for i, (row, values) in enumerate(zip(table.rows, rows)):
        assert len(values) == len(cols), (key, values)
        row_pr = row._tr.get_or_add_trPr()
        row_pr.append(element("cantSplit"))
        if i == 0:
            row_pr.append(element("tblHeader"))
        for j, (cell, value, width) in enumerate(zip(row.cells, values, cols)):
            cell.width = width
            fill = "E4ECE6" if not i else ("E0EAE3" if key == "4.2" and i == j else ("F5F8F5" if i % 2 == 0 else "FFFFFF"))
            cell._tc.get_or_add_tcPr().append(element("shd", val="clear", fill=fill))
            p = cell.paragraphs[0]
            p.style = doc.styles["Thesis Table Header" if i == 0 else "Thesis Table Body"]
            r = p.add_run(value)
            if key == "4.2" and i == j and i:
                r.bold = True
            if i and re.fullmatch(r"[0-9][0-9,. /%]*", value):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def figure(path, caption, width):
    if path.suffix.lower() == ".jpg":
        preview = work / "sample-leaf-print.jpg"
        with Image.open(path) as original:
            image = ImageOps.exif_transpose(original).convert("RGB")
            image.thumbnail((1100, 1100), Image.Resampling.LANCZOS)
            image.save(preview, optimize=True, quality=88)
        path = preview
    p = doc.add_paragraph(style="Thesis Exhibit")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    shape = p.add_run().add_picture(str(path), width=Inches(1.65 if path.suffix == ".jpg" else float(width)))
    shape._inline.docPr.set("descr", caption)
    p = doc.add_paragraph(caption, "Thesis Figure Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


idx = 0
while idx < len(lines):
    line = lines[idx]
    if idx in heads:
        level, title = heads[idx]
        p = doc.add_paragraph(style=f"Heading {level}")
        p.paragraph_format.page_break_before = level == 1
        if title == "4.4 Status of the paired accuracy comparison":
            p.paragraph_format.keep_with_next = True
    
        p._p.append(element("bookmarkStart", id=idx + 1, name=f"Section_{idx}"))
        p.add_run(title)
        p._p.append(element("bookmarkEnd", id=idx + 1))
    elif line.startswith("@ "):
        caption = line[2:]
        doc.add_paragraph(caption, "Thesis Caption")
        key = caption.split()[1].rstrip(".")
        rows = []
        while idx + 1 < len(lines) and lines[idx + 1].startswith("|"):
            idx += 1
            rows.append([x.strip() for x in lines[idx].strip("|").split("|")])
        add_table(rows, key)
    elif line.startswith("! "):
        file, caption, width = line[2:].split("|")
        figure(work / file if file.endswith(".png") else project / file, caption, width)
    elif line.startswith("= "):
        p = doc.add_paragraph(line[2:], "Thesis Equation")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif line.startswith("- "):
        label = line[2:]
        doc.add_paragraph(label, "Thesis Question" if label.startswith("Q1.") else "List Bullet")
    elif line.startswith("% "):
        head, sep, url = line[2:].partition(" https://")
        p = doc.add_paragraph(head, "Thesis Reference")
        if sep:
            add_link(p, " https://" + url, "https://" + url)
    elif line:
        doc.add_paragraph(line)
    idx += 1

doc.save(final)
check = Document(final)
assert len(check.tables) == 13
assert len(check.inline_shapes) == 2
matrix = [[int(c.text) for c in row.cells[1:]] for row in check.tables[6].rows[1:]]
assert sum(map(sum, matrix)) == 516 and sum(matrix[i][i] for i in range(5)) == 469
metrics = [[c.text for c in row.cells] for row in check.tables[5].rows[1:6]]
for i, values in enumerate(metrics):
    tp = matrix[i][i]
    n = sum(matrix[i])
    predicted = sum(row[i] for row in matrix)
    assert values[1:] == [f"{tp/predicted:.3f}", f"{tp/n:.3f}", f"{2*tp/(n+predicted):.3f}", str(n)]
with ZipFile(final) as z:
    assert z.testzip() is None
assert not any("\ufffd" in p.text for p in check.paragraphs)
print(final)
print(f"{len(check.paragraphs)} paragraphs, {len(check.tables)} tables, {len(check.inline_shapes)} figures, {final.stat().st_size} bytes")
