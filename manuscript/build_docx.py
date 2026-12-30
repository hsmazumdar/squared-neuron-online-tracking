#!/usr/bin/env python3
r"""Build main.docx from the SAME main.tex as main.pdf.
Uses main.aux (from the final pdflatex run) for every label number, so figure, table, equation,
section and appendix numbers in Word match the PDF. Pandoc-only adjustments (no content change):
resizebox wrappers dropped, numbers written into captions/headings/equations, \ref/\eqref resolved."""
import re, subprocess, sys, os
D = "/workspace/snn_manuscript"
src = open(f"{D}/main.tex").read()
aux = open(f"{D}/main.aux").read()
lab = {}
for m in re.finditer(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}", aux):
    lab[m.group(1)] = m.group(2)
s = src
# pandoc-only cleanups
s = s.replace("\\date{\\today}", "\\date{30 December 2026}")
s = re.sub(r"\\resizebox\{\\linewidth\}\{!\}\{%\n", "", s)
s = s.replace("\\end{tabular}%\n}", "\\end{tabular}")
s = re.sub(r"\\FloatBarrier\n", "", s)
s = re.sub(r"\\renewcommand\{\\the(section|figure|table)\}\{S\\arabic\{\1\}\}\n", "", s)
s = re.sub(r"\\setcounter\{(figure|table)\}\{0\}\n", "", s)
s = re.sub(r"\\texorpdfstring\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}\{[^{}]*\}", r"\1", s)
s = s.replace("\\par\\smallskip\n", "\n")
s = s.replace("$^\\dagger$", "\\textsuperscript{†}")
# Exp08 table: paired difference + CI as plain text (one OMML object per cell is clipped in narrow Word columns)
def _num(x): return x.replace("-", "\u2212")
s = re.sub(r"\$([+-]?\d+\.\d+)\\;\[([+-]?\d+\.\d+), ([+-]?\d+\.\d+)\]\$", lambda m: f"{_num(m.group(1))} [{_num(m.group(2))}, {_num(m.group(3))}]", s)
# Cost table (docx only): Word does not keep \multicolumn spans in a header row, so fold the
# group labels (board / ISE / XPower) into each column header and drop the group row. No content change.
_grp = re.search(r"^ & Analytic & Simulation & \\multicolumn.*\n", s, re.M)
_h_old = "Core & ops & cycles & cycles & time (µs) & bit-exact & LUT / FF / slices & DSP / RAMB16 & f\\textsubscript{max} (MHz) [slack (ns)] & power (mW) & energy (µJ)"
_h_new = "Core & Analytic ops & Sim. cycles & Board cycles & Board time (µs) & Board bit-exact & ISE LUT / FF / slices & ISE DSP / RAMB16 & ISE f\\textsubscript{max} (MHz) [slack (ns)] & XPower power (mW) & XPower energy (µJ)"
if not _grp or _h_old not in s: sys.exit("cost-table header not found")
s = s.replace(_grp.group(0), "").replace(_h_old, _h_new)
# align (docx only): drop alignment ampersands, which LibreOffice shows as stray glyphs in OMML;
# "&=" becomes "=", a column-separating "&" becomes a wide space. No content change.
s = re.sub(r"\\begin\{align\}.*?\\end\{align\}", lambda m: m.group(0).replace("&=", "=").replace("&", "\\qquad "), s, flags=re.S)
# v4 (docx only): an inline formula that starts with a bare relation ($>0.30$, $< -0.01$, $= 17k+17$) has no left operand,
# which LibreOffice's OMML import shows as an inverted question mark; move the relation sign out of the formula.
s = re.sub(r"(?<![\\$])\$([<>=])\s*([^$\n]+?)\$", lambda m: m.group(1) + "~$" + m.group(2) + "$", s)
# captions: insert "Table N." / "Figure N." from the float's own label
def fl(m):
    body = m.group(0); kind = m.group(1)
    lm = re.search(r"\\label\{([^}]*)\}", body); assert lm, body[:80]
    n = lab[lm.group(1)]
    name = "Table" if kind == "table" else "Figure"
    return body.replace("\\caption{", "\\caption{\\textbf{%s %s.} " % (name, n), 1)
s = re.sub(r"\\begin\{(table|figure)\}.*?\\end\{\1\}", fl, s, flags=re.S)
# equations: number every labelled display (all numbered displays in this paper carry labels)
def eqn(m):
    body = m.group(0)
    def tagline(mm):
        return "\\qquad \\text{(%s)}" % lab[mm.group(1)]
    return re.sub(r"\s*\\label\{([^}]*)\}", lambda mm: " " + tagline(mm), body)
s = re.sub(r"\\begin\{(equation|align)\}.*?\\end\{\1\}", eqn, s, flags=re.S)
# sanity: count numbered display environments without labels
for m in re.finditer(r"\\begin\{(equation|align)\}(.*?)\\end\{\1\}", src, re.S):
    rows = m.group(2).split("\\\\") if m.group(1) == "align" else [m.group(2)]
    for r_ in rows:
        if "\\label" not in r_ and "\\notag" not in r_ and "\\nonumber" not in r_:
            sys.exit("unlabelled numbered equation row: " + r_[:80])
# references
def ref(m):
    k = m.group(2)
    if k not in lab: sys.exit("missing label " + k)
    return "(%s)" % lab[k] if m.group(1) == "eqref" else lab[k]
s = re.sub(r"\\(eqref|ref)\{([^}]*)\}", ref, s)
# headings: write numbers into the text (appendix uses letters)
sec = 0; sub = 0; app = False; out = []
for ln in s.split("\n"):
    if ln.strip() == "\\appendix":
        app = True; sec = 0; continue
    m = re.match(r"\\section\{(.*)\}\s*$", ln)
    if m:
        sec += 1; sub = 0
        num = ("S%d" % sec) if app else str(sec)
        ln = "\\section*{%s.\\ \\ %s}" % (num, m.group(1))
    m = re.match(r"\\subsection\{(.*)\}\s*$", ln)
    if m:
        sub += 1
        num = (("S%d" % sec) if app else str(sec)) + "." + str(sub)
        ln = "\\subsection*{%s\\ \\ %s}" % (num, m.group(1))
    out.append(ln)
s = "\n".join(out)
open(f"{D}/main_pandoc.tex", "w").write(s)
cmd = ["pandoc", "main_pandoc.tex", "-o", "main.docx", "--citeproc", "--bibliography=refs.bib",
       "--csl=ieee.csl", "--resource-path=.", "-M", "link-citations=true",
       "-M", "reference-section-title=References"]
r = subprocess.run(cmd, cwd=D, capture_output=True, text=True)
print("pandoc rc", r.returncode, r.stderr[-3000:])
