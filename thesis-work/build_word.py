from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr
from zipfile import ZipFile, ZIP_DEFLATED
import re

folder = Path(__file__).resolve().parent
lines = folder.joinpath("thesis.md").read_text(encoding="utf-8").splitlines()
output = folder / "TeaLeafDisease_Thesis_Revised.docx"
w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
pr = "http://schemas.openxmlformats.org/package/2006/relationships"
header = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
width = 8880


def run(s, props=""):
    return f'<w:r>{props}<w:t xml:space="preserve">{escape(s)}</w:t></w:r>'


def para(s="", style="Normal", content=None, props=""):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{props}</w:pPr>{run(s) if content is None else content}</w:p>'


def style(name, label, pprops="", rprops="", based="Normal"):
    inheritance = f'<w:basedOn w:val="{based}"/>' if based else ""
    return (f'<w:style w:type="paragraph" w:styleId="{name}"><w:name w:val="{label}"/>'
            f'{inheritance}<w:pPr>{pprops}</w:pPr><w:rPr>{rprops}</w:rPr></w:style>')


def size(n):
    return f'<w:sz w:val="{n * 2}"/><w:szCs w:val="{n * 2}"/>'


heading = '<w:keepNext/><w:keepLines/>'
center = '<w:jc w:val="center"/>'
bold = '<w:b/>'
fonts = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
sty = [
    style("Normal", "Normal", '<w:widowControl/><w:spacing w:after="115" w:line="276" w:lineRule="auto"/>', fonts + size(12), based=""),
    style("Heading1", "heading 1", heading + '<w:spacing w:after="190"/><w:outlineLvl w:val="0"/>', size(17) + bold),
    style("Heading2", "heading 2", heading + '<w:spacing w:before="155" w:after="85"/><w:outlineLvl w:val="1"/>', size(13) + bold),
    style("Heading3", "heading 3", heading + '<w:spacing w:before="125" w:after="65"/><w:outlineLvl w:val="2"/>', size(12) + bold),
    style("CoverTitle", "Cover title", heading + '<w:spacing w:before="850" w:after="550"/>' + center, size(22) + bold),
    style("CoverUni", "Cover institution", heading + '<w:spacing w:before="1740" w:after="180"/>' + center, size(15) + bold),
    style("CoverText", "Cover text", '<w:spacing w:after="190"/>' + center, size(12)),
    style("CoverNote", "Cover submission", '<w:spacing w:before="650" w:after="0"/>' + center, size(12)),
    style("ContentsTitle", "Contents title", heading + '<w:spacing w:after="260"/>', size(17) + bold),
    style("TOC1", "toc 1", '<w:spacing w:before="90" w:after="45"/>', size(12) + bold),
    style("TOC2", "toc 2", '<w:ind w:left="300"/><w:spacing w:after="38"/>', size(11)),
    style("Caption", "Caption", heading + '<w:spacing w:before="125" w:after="65"/>', size(11) + bold),
    style("TableText", "Table text", '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>', size(11)),
    style("TableHead", "Table header", '<w:keepNext/><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>', size(11) + bold),
    style("Equation", "Equation", '<w:keepLines/><w:spacing w:before="150" w:after="180"/>' + center, size(12)),
    style("Item", "List paragraph", '<w:ind w:left="330" w:hanging="220"/><w:spacing w:after="75"/>'),
    style("Reference", "Reference entry", '<w:keepLines/><w:ind w:left="360" w:hanging="360"/><w:spacing w:after="110"/>', size(11)),
    style("Footer", "Footer", '<w:spacing w:after="0"/>' + center, size(10)),
]

headings = {}
for index, line in enumerate(lines):
    match = re.match(r"^(#{1,3}) (.+)$", line)
    if match:
        headings[index] = (len(match[1]), match[2], f"section_{index}")

body = [
    para("UNIVERSITY OF RUHUNA", "CoverUni"),
    para("Integrating Ontology with Deep Learning for Knowledge-Based Tea Leaf Disease Prediction", "CoverTitle"),
    para("CSC4046 Research Project", "CoverText"),
    para("P.H.D Madushika (SC/2021/12397)", "CoverText"),
    para("Supervisor  Prof. (Mrs) W.A. Indika", "CoverText"),
    para("November 2026", "CoverText"),
    para("Submitted to the Department of Computer Science, University of Ruhuna, in partial fulfillment of the requirements for the Bachelor of Computer Science Special Degree Programme.", "CoverNote"),
    para("Table of Contents", "ContentsTitle", props="<w:pageBreakBefore/>"),
]
for level, title, anchor in headings.values():
    if level == 1:
        body.append(para(style="TOC1", content=f'<w:hyperlink w:anchor="{anchor}" w:history="1">{run(title)}</w:hyperlink>'))

links = []
numeric = re.compile(r"^(?:[0-9][0-9,. /%]*|[<>≥≤] ?[0-9.]+)$")
table_widths = {
    "3.1": [0.25, 0.31, 0.44], "3.2": [0.37, 0.17, 0.27, 0.19],
    "3.3": [0.22, 0.26, 0.13, 0.39], "3.4": [0.34, 0.66],
    "3.5": [0.18, 0.24, 0.58], "4.1": [0.32, 0.17, 0.16, 0.16, 0.19],
    "4.2": [0.27, 0.20, 0.15, 0.22, 0.16], "4.3": [0.29, 0.53, 0.18],
    "4.4": [0.27, 0.18, 0.25, 0.30], "A.1": [0.27, 0.73],
    "B.1": [0.22, 0.35, 0.22, 0.12, 0.09], "C.1": [0.42, 0.58],
}


def table(rows, key):
    widths = [round(x * width) for x in table_widths[key]]
    widths[-1] += width - sum(widths)
    borders = "".join(f'<w:{side} w:val="single" w:sz="5" w:color="D6D9D6"/>'
                      for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
    parts = [f'<w:tbl><w:tblPr><w:tblW w:w="{width}" w:type="dxa"/><w:tblBorders>{borders}</w:tblBorders>'
             '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="80" w:type="dxa"/>'
             '<w:left w:w="105" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/>'
             '<w:right w:w="105" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>']
    parts.extend(f'<w:gridCol w:w="{n}"/>' for n in widths)
    parts.append("</w:tblGrid>")
    for idx, values in enumerate(rows):
        assert len(values) == len(widths), (key, values)
        parts.append('<w:tr><w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if idx == 0 else '') + '</w:trPr>')
        for value, n in zip(values, widths):
            fill = 'E7EDE8' if idx == 0 else 'F6F8F6' if idx % 2 == 0 else 'FFFFFF'
            parts.append(f'<w:tc><w:tcPr><w:tcW w:w="{n}" w:type="dxa"/>'
                         f'<w:shd w:fill="{fill}" w:val="clear"/><w:vAlign w:val="top"/></w:tcPr>')
            align = '<w:jc w:val="right"/>' if idx and numeric.fullmatch(value) else ""
            parts.append(para(value, "TableHead" if idx == 0 else "TableText", props=align))
            parts.append('</w:tc>')
        parts.append('</w:tr>')
    return "".join(parts) + "</w:tbl>"


idx = 0
while idx < len(lines):
    line = lines[idx]
    if idx in headings:
        level, title, anchor = headings[idx]
        text = f'<w:bookmarkStart w:id="{idx}" w:name="{anchor}"/>{run(title)}<w:bookmarkEnd w:id="{idx}"/>'
        body.append(para(style=f"Heading{level}", content=text, props="<w:pageBreakBefore/>" if level == 1 else ""))
    elif line.startswith("@ "):
        body.append(para(line[2:], "Caption"))
        key = line.split(" ")[2].rstrip(".")
        rows = []
        while idx + 1 < len(lines) and lines[idx+1].startswith("|"):
            idx += 1
            rows.append([x.strip() for x in lines[idx].strip("|").split("|")])
        body.append(table(rows, key))
    elif line.startswith("= "):
        body.append(para(line[2:], "Equation"))
    elif line.startswith("- "):
        body.append(para("•  " + line[2:], "Item"))
    elif line.startswith("% "):
        head, sep, url = line[2:].partition(" https://")
        content = run(head)
        if sep:
            rid = f"link{len(links)+1}"
            links.append((rid, "https://" + url))
            content += f'<w:hyperlink r:id="{rid}" w:history="1">' + run(
                " https://" + url, '<w:rPr><w:color w:val="244A6D"/><w:u w:val="single"/></w:rPr>') + "</w:hyperlink>"
        body.append(para(style="Reference", content=content))
    elif line:
        body.append(para(line))
    idx += 1

section = ('<w:sectPr><w:footerReference w:type="default" r:id="rFooter"/>'
           '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1360"'
           ' w:bottom="1360" w:left="1666" w:header="720" w:footer="640" w:gutter="0"/>'
           '<w:titlePg/></w:sectPr>')
document = f'{header}<w:document xmlns:w="{w}" xmlns:r="{r}"><w:body>{"".join(body)}{section}</w:body></w:document>'
style_doc = f'{header}<w:styles xmlns:w="{w}">{"".join(sty)}</w:styles>'
page = '<w:fldSimple w:instr=" PAGE "><w:r><w:t>1</w:t></w:r></w:fldSimple>'
footer = f'{header}<w:ftr xmlns:w="{w}">{para(style="Footer", content=page)}</w:ftr>'
base_rel = f'<Relationship Id="rDoc" Type="{r}/officeDocument" Target="word/document.xml"/>'
rels = [f'<Relationship Id="rStyles" Type="{r}/styles" Target="styles.xml"/>',
        f'<Relationship Id="rFooter" Type="{r}/footer" Target="footer1.xml"/>']
rels.extend(f'<Relationship Id="{rid}" Type="{r}/hyperlink" Target={quoteattr(url)} TargetMode="External"/>'
            for rid, url in links)
content_types = f'{header}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
content_types += '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
content_types += '<Default Extension="xml" ContentType="application/xml"/>'
for name, mime in [('document', 'document.main'), ('styles', 'styles'), ('footer1', 'footer')]:
    content_types += f'<Override PartName="/word/{name}.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.{mime}+xml"/>'
content_types += "</Types>"

with ZipFile(output, "w", ZIP_DEFLATED) as archive:
    archive.writestr("[Content_Types].xml", content_types)
    archive.writestr("_rels/.rels", f'{header}<Relationships xmlns="{pr}">{base_rel}</Relationships>')
    archive.writestr("word/document.xml", document)
    archive.writestr("word/styles.xml", style_doc)
    archive.writestr("word/footer1.xml", footer)
    archive.writestr("word/_rels/document.xml.rels", f'{header}<Relationships xmlns="{pr}">{"".join(rels)}</Relationships>')

with ZipFile(output) as archive:
    assert archive.testzip() is None
    for name in archive.namelist():
        ET.fromstring(archive.read(name))
    root = ET.fromstring(archive.read("word/document.xml"))
    ns = {"w": w}
    assert len(root.findall(".//w:tbl", ns)) == 12
    bookmarks = {x.get(f"{{{w}}}name") for x in root.findall(".//w:bookmarkStart", ns)}
    assert all(x.get(f"{{{w}}}anchor") in bookmarks for x in root.findall(".//w:hyperlink[@w:anchor]", ns))
    assert len(bookmarks) == len(headings)
print(output, output.stat().st_size)
