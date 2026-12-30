import docx, sys
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
p = sys.argv[1]
d = docx.Document(p)
for t in d.tables:
    tbl = t._tbl; pr = tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        for e in pr.findall(qn(tag)): pr.remove(e)
    w = OxmlElement("w:tblW"); w.set(qn("w:w"), "5000"); w.set(qn("w:type"), "pct"); pr.append(w)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "autofit"); pr.append(lay)
    # borders: top/bottom of table and below header (booktabs-like)
    for e in pr.findall(qn("w:tblBorders")): pr.remove(e)
    b = OxmlElement("w:tblBorders")
    for side in ("top", "bottom"):
        x = OxmlElement("w:" + side); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), "8"); x.set(qn("w:color"), "000000"); b.append(x)
    pr.append(b)
    for gc in tbl.tblGrid.findall(qn("w:gridCol")): gc.attrib.pop(qn("w:w"), None)
    ncol = len(t.columns)
    size = Pt(7.5) if ncol >= 8 else Pt(8.5)
    for ri, row in enumerate(t.rows):
        for c in row.cells:
            tcPr = c._tc.get_or_add_tcPr()
            for e in tcPr.findall(qn("w:tcW")): tcPr.remove(e)
            if ri == 0:
                bd = OxmlElement("w:tcBorders"); x = OxmlElement("w:bottom"); x.set(qn("w:val"), "single"); x.set(qn("w:sz"), "6"); x.set(qn("w:color"), "000000"); bd.append(x); tcPr.append(bd)
            for para in c.paragraphs:
                para.paragraph_format.space_after = Pt(0); para.paragraph_format.space_before = Pt(0)
                for r in para.runs: r.font.size = size
d.save(p)
print("tables fixed", len(d.tables))
