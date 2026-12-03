"""Build the Word (.docx) internship report for every intern.

Report content lives in _sources/<Folder Name>.tex (simple LaTeX-style markup).
For each source this script writes  <Folder Name>/Internship_Report_<Name>.docx
using the University of Kotli report layout: Times New Roman 12 pt, 1.5 line
spacing, cover page with logo, roman page numbers for the front matter,
arabic page numbers from Chapter 1, automatic Table of Contents and List of
Tables, and the intern's certificate (first PDF in the folder) as Appendix A.

Usage:  python build_reports.py                 # all interns
        python build_reports.py "Ali Matloob"   # one intern
Needs:  pip install python-docx pymupdf pillow
"""
import glob
import io
import os
import re
import sys

import pymupdf
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "_sources")
LOGO = os.path.join(SRC, "uok-logo.png")
FONT = "Times New Roman"
TEXT_WIDTH_CM = 21 - 3.8 - 3.0

# ----------------------------------------------------------------- parsing


def match_brace(s, i):
    """s[i] == '{'; return index of the matching '}'."""
    depth = 0
    for j in range(i, len(s)):
        c = s[j]
        if c == "\\":
            continue
        if c == "{" and (j == 0 or s[j - 1] != "\\"):
            depth += 1
        elif c == "}" and (j == 0 or s[j - 1] != "\\"):
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("unbalanced braces near: " + s[i:i + 60])


def read_macros(tex):
    macros = {}
    for m in re.finditer(r"\\newcommand\{\\(\w+)\}\{", tex):
        start = m.end() - 1
        end = match_brace(tex, start)
        macros[m.group(1)] = tex[start + 1:end]
    return macros


def strip_comments(tex):
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in tex.splitlines())


def expand(s, macros):
    names = sorted(macros, key=len, reverse=True)
    for _ in range(5):
        new = s
        for n in names:
            new = re.sub(r"\\" + n + r"(?![A-Za-z])(\{\})?", lambda _m, v=macros[n]: v, new)
        if new == s:
            break
        s = new
    return s


def split_top(s, sep):
    """Split on sep at brace depth 0 and outside environments."""
    parts, depth, env, cur, i = [], 0, 0, "", 0
    while i < len(s):
        if s.startswith("\\begin{", i):
            env += 1
        elif s.startswith("\\end{", i):
            env -= 1
        c = s[i]
        if c == "\\" and s.startswith(sep, i) and sep == "\\\\" and depth == 0 and env == 0:
            parts.append(cur)
            cur = ""
            i += 2
            continue
        if c == "\\" and i + 1 < len(s):
            cur += s[i:i + 2]
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        if c == sep and depth == 0 and env == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    parts.append(cur)
    return parts


SIMPLE = [("---", "\u2014"), ("--", "\u2013"), ("``", "\u201c"), ("''", "\u201d"),
          ("~", "\u00a0"), ("\\&", "&"), ("\\%", "%"), ("\\_", "_"), ("\\#", "#"),
          ("\\ ", " "), ("\\,", " "), ("\\ldots", "\u2026"), ("\\noindent", ""),
          ("\\centering", ""), ("\\par", " ")]


def inline(s, refs, bold=False, italic=False, mono=False):
    """Turn LaTeX inline markup into a list of (text, bold, italic, mono) runs.
    A run whose text is '\n' is a line break."""
    runs, buf, i = [], "", 0

    def flush():
        nonlocal buf
        if buf:
            t = buf
            for a, b in SIMPLE:
                t = t.replace(a, b)
            t = re.sub(r"\s+", " ", t)
            runs.append((t, bold, italic, mono))
            buf = ""

    while i < len(s):
        if s.startswith("\\\\", i):
            flush()
            runs.append(("\n", bold, italic, mono))
            i += 2
            if i < len(s) and s[i] == "[":
                i = s.index("]", i) + 1
            continue
        m = re.match(r"\\(textbf|textit|emph|texttt|url|ref|underline|hspace|vspace|rule)\*?", s[i:])
        if m:
            cmd = m.group(1)
            j = i + m.end()
            if cmd == "rule":
                a = match_brace(s, j)
                b = match_brace(s, a + 1)
                i = b + 1
                continue
            end = match_brace(s, j)
            arg = s[j + 1:end]
            flush()
            if cmd == "textbf":
                runs += inline(arg, refs, True, italic, mono)
            elif cmd in ("textit", "emph"):
                runs += inline(arg, refs, bold, True, mono)
            elif cmd == "texttt":
                runs += inline(arg, refs, bold, italic, True)
            elif cmd == "url":
                runs.append((arg, bold, italic, mono))
            elif cmd == "ref":
                runs.append((refs.get(arg, "?"), bold, italic, mono))
            elif cmd == "underline":
                runs.append(("_" * 14 if "hspace" in arg else arg, bold, italic, mono))
            i = end + 1
            continue
        if s[i] in "{}":
            i += 1
            continue
        buf += s[i]
        i += 1
    flush()
    # tidy spaces at the edges
    if runs and runs[0][0] != "\n":
        runs[0] = (runs[0][0].lstrip(),) + runs[0][1:]
    if runs and runs[-1][0] != "\n":
        runs[-1] = (runs[-1][0].rstrip(),) + runs[-1][1:]
    return [r for r in runs if r[0]]


def parse_body(body):
    """Return a list of blocks: (kind, data)."""
    lines = body.splitlines()
    blocks, para, i = [], [], 0

    def end_para():
        if para:
            text = " ".join(para).strip()
            if text:
                blocks.append(("para", text))
            para.clear()

    def take_env(name):
        nonlocal i
        depth, out = 0, []
        while i < len(lines):
            l = lines[i]
            depth += l.count("\\begin{" + name + "}") - l.count("\\end{" + name + "}")
            out.append(l)
            i += 1
            if depth == 0:
                break
        return "\n".join(out)

    while i < len(lines):
        l = lines[i].strip()
        if not l:
            end_para()
            i += 1
            continue
        m = re.match(r"\\(chapter|section|subsection)(\*?)\{(.*)\}\s*$", l)
        if m:
            end_para()
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            blocks.append((m.group(1), {"star": bool(m.group(2)), "title": m.group(3),
                                        "toc": not m.group(2) or nxt.startswith("\\addcontentsline")}))
            i += 1
            continue
        for env in ("itemize", "enumerate", "table", "flushright"):
            if l.startswith("\\begin{" + env + "}"):
                end_para()
                blocks.append((env, take_env(env)))
                break
        else:
            m = re.match(r"\\CertificateAppendix\{.*\}", l)
            dm = re.match(r"\\diagram\{([^}]*)\}\{(.*)\}\s*$", l)
            if m:
                end_para()
                blocks.append(("certificate", None))
            elif dm:
                end_para()
                blocks.append(("diagram", (dm.group(1), dm.group(2))))
            elif l in ("\\MakeTitlePage", "\\MakeInternshipDetails", "\\MakePlagiarismCertificate",
                       "\\tableofcontents", "\\listoftables", "\\listoffigures"):
                end_para()
                blocks.append((l[1:], None))
            elif l.startswith("\\pagenumbering"):
                end_para()
                blocks.append(("pagenumbering", re.search(r"\{(\w+)\}", l).group(1)))
            elif re.match(r"\\(clearpage|addcontentsline|vspace|newpage)", l):
                end_para()
            else:
                para.append(l)
            i += 1
            continue
        continue
    end_para()
    return blocks


# ----------------------------------------------------------------- docx helpers


def set_run_font(rpr_owner, size=None, bold=None, italic=None, color=True):
    """Force Times New Roman (all scripts) on a style or run font."""
    f = rpr_owner.font
    f.name = FONT
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color:
        f.color.rgb = RGBColor(0, 0, 0)
    rpr = rpr_owner.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(a), FONT)


def add_runs(p, runs, size=None):
    after_break = False
    for text, b, it, mono in runs:
        if text == "\n":
            p.add_run().add_break()
            after_break = True
            continue
        if after_break:
            text = text.lstrip()
            after_break = False
        r = p.add_run(text)
        r.bold = b or None
        r.italic = it or None
        if mono:
            r.font.name = "Courier New"
        if size:
            r.font.size = Pt(size)
    return p


def add_field(p, instr, placeholder=""):
    def fld(t):
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), t)
        if t == "begin":
            e.set(qn("w:dirty"), "true")
        r = OxmlElement("w:r")
        r.append(e)
        p._p.append(r)
    fld("begin")
    r = OxmlElement("w:r")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " " + instr + " "
    r.append(it)
    p._p.append(r)
    fld("separate")
    if placeholder:
        p.add_run(placeholder)
    fld("end")


def set_cell_width(cell, cm):
    cell.width = Cm(cm)
    tcpr = cell._tc.get_or_add_tcPr()
    w = tcpr.find(qn("w:tcW"))
    if w is None:
        w = OxmlElement("w:tcW")
        tcpr.append(w)
    w.set(qn("w:w"), str(int(cm * 567)))
    w.set(qn("w:type"), "dxa")


def keep_row_together(row):
    trpr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit")
    trpr.append(e)


def page_number_format(section, fmt):
    sectpr = section._sectPr
    pg = sectpr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectpr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), "1")


def set_margins(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.right_margin = Cm(3.8), Cm(3.0)
    section.top_margin, section.bottom_margin = Cm(2.5), Cm(2.5)
    section.footer_distance = Cm(1.25)


# ----------------------------------------------------------------- builder


class Report:
    def __init__(self, folder, tex):
        self.folder = folder
        tex = strip_comments(tex)
        self.m = read_macros(tex)
        body = tex[tex.index("\\begin{document}") + 16:tex.index("\\end{document}")]
        self.blocks = parse_body(expand(body, self.m))
        self.refs, self.toc = self.number()
        self.doc = Document()
        self.styles()
        self.chap = self.sec = self.sub = self.tab = self.fig = 0

    def v(self, name):
        return expand(self.m[name], self.m)

    def r(self, s, **kw):
        return inline(expand(s, self.m), self.refs, **kw)

    # numbering of chapters / sections / tables, and the static TOC
    def number(self):
        refs, toc = {}, []
        ch = sec = sub = tab = 0
        for kind, d in self.blocks:
            if kind == "chapter":
                if d["star"]:
                    if d["toc"]:
                        toc.append((1, inline(d["title"], {})[0][0] if d["title"] else ""))
                    continue
                ch += 1
                sec = tab = 0
                toc.append((1, f"Chapter {ch}  {d['title']}"))
            elif kind == "section" and not d["star"]:
                sec += 1
                sub = 0
                toc.append((2, f"{ch}.{sec}  {d['title']}"))
            elif kind == "subsection":
                sub += 1
                toc.append((3, f"{ch}.{sec}.{sub}  {d['title']}"))
            elif kind == "table":
                tab += 1
                lab = re.search(r"\\label\{([^}]*)\}", d)
                if lab:
                    refs[lab.group(1)] = f"{ch}.{tab}"
            elif kind == "certificate":
                toc.append((1, "Appendix A: Internship Certificate"))
        return refs, toc

    def styles(self):
        st = self.doc.styles
        n = st["Normal"]
        set_run_font(n, 12)
        pf = n.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)
        pf.space_before = Pt(0)
        for name, size, before, after in (("Heading 1", 20, 0, 18), ("Heading 2", 14, 18, 8),
                                          ("Heading 3", 12, 12, 6)):
            h = st[name]
            set_run_font(h, size, bold=True, italic=False)
            h.paragraph_format.space_before = Pt(before)
            h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.line_spacing = 1.15
            h.paragraph_format.keep_with_next = True
        for name in ("Title", "Caption", "List Bullet", "TOC Heading"):
            if name in [s.name for s in st]:
                set_run_font(st[name])
        cap = st["Caption"]
        set_run_font(cap, 11, bold=False, italic=False)
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(8)
        cap.paragraph_format.space_after = Pt(4)
        cap.paragraph_format.keep_with_next = True
        fc = st.add_style("Figure Caption", WD_STYLE_TYPE.PARAGRAPH)
        fc.base_style = n
        set_run_font(fc, 11)
        fc.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fc.paragraph_format.space_before = Pt(4)
        fc.paragraph_format.space_after = Pt(12)
        lb = st["List Bullet"]
        lb.paragraph_format.space_after = Pt(4)
        ft = st.add_style("Front Title", WD_STYLE_TYPE.PARAGRAPH)
        ft.base_style = n
        set_run_font(ft, 20, bold=True)
        ft.paragraph_format.space_after = Pt(18)
        ft.paragraph_format.keep_with_next = True
        cl = st.add_style("Chapter Label", WD_STYLE_TYPE.PARAGRAPH)
        cl.base_style = n
        set_run_font(cl, 20, bold=True)
        cl.paragraph_format.space_before = Pt(60)
        cl.paragraph_format.space_after = Pt(6)
        cl.paragraph_format.keep_with_next = True
        for lvl in (1, 2, 3):
            nm = f"TOC {lvl}"
            if nm not in [s.name for s in st]:
                s = st.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
                s.base_style = n
            s = st[nm]
            set_run_font(s, 12, bold=(lvl == 1), italic=(lvl == 2))
            s.paragraph_format.left_indent = Cm(0.6 * (lvl - 1))
            s.paragraph_format.space_after = Pt(2)
            s.paragraph_format.space_before = Pt(8 if lvl == 1 else 0)
        sec = self.doc.sections[0]
        set_margins(sec)

    # ---- generic writers
    def para(self, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, **kw):
        p = self.doc.add_paragraph()
        p.alignment = align
        add_runs(p, self.r(text, **kw), size)
        return p

    def heading(self, text, level, page_break=False):
        p = self.doc.add_paragraph(style=f"Heading {level}")
        add_runs(p, inline(text, self.refs))
        if page_break:
            p.paragraph_format.page_break_before = True
        return p

    def front_title(self, text, page_break=True, size=None):
        p = self.doc.add_paragraph(style="Front Title")
        p.add_run(text)
        if size:
            p.runs[0].font.size = Pt(size)
        p.paragraph_format.page_break_before = page_break
        return p

    def bullets(self, items, numbered=False):
        for k, it in enumerate(items, 1):
            if numbered:
                p = self.doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(1.0)
                p.paragraph_format.first_line_indent = Cm(-1.0)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.add_run(f"[{k}]\t")
                p.paragraph_format.tab_stops.add_tab_stop(Cm(1.0))
            else:
                p = self.doc.add_paragraph(style="List Bullet")
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(p, inline(it, self.refs))

    @staticmethod
    def items_of(env_text):
        inner = re.sub(r"^\\begin\{\w+\}(\[[^\]]*\])?", "", env_text.strip())
        inner = re.sub(r"\\end\{\w+\}$", "", inner.strip())
        return [x.strip() for x in inner.split("\\item")[1:]]

    def grid(self, rows, widths, header=True, size=10.5):
        t = self.doc.add_table(rows=0, cols=len(widths))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            keep_row_together(t.rows[-1])
            for ci, w in enumerate(widths):
                set_cell_width(cells[ci], w)
            for ci, content in enumerate(row):
                if content is None:
                    continue
                cell = cells[ci]
                cell.paragraphs[0].text = ""
                self.fill_cell(cell, content, size, bold=header and ri == 0)
        # keep the whole table on one page (as in the university template)
        for row in t.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
        return t

    def fill_cell(self, cell, content, size, bold=False):
        if isinstance(content, list):  # list of runs
            paras = [content]
        elif "\\begin{itemize}" in content:
            paras = [[("\u2022  ", False, False, False)] + inline(x, self.refs)
                     for x in self.items_of(content.strip())]
        else:
            paras = [inline(content, self.refs, bold=bold)]
        for k, runs in enumerate(paras):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            add_runs(p, runs, size)

    def caption(self, text):
        self.tab += 1
        p = self.doc.add_paragraph(style="Caption")
        r = p.add_run(f"Table {self.chap}.{self.tab}: ")
        r.bold = True
        add_runs(p, inline(text, self.refs))

    # ---- LaTeX table -> Word table
    def table(self, env):
        cap = re.search(r"\\caption\{", env)
        if cap:
            self.caption(env[cap.end():match_brace(env, cap.end() - 1)])
        m = re.search(r"\\begin\{tabularx\}\{[^}]*\}\{", env)
        spec_end = match_brace(env, m.end() - 1)
        spec = env[m.end():spec_end]
        body = env[spec_end + 1:env.rindex("\\end{tabularx}")]
        cols = re.findall(r"p\{([\d.]+)cm\}|(X)|(c)", spec)
        fixed = sum(float(p) + 0.25 for p, x, c in cols if p) + sum(1.3 for p, x, c in cols if c)
        nx = sum(1 for p, x, c in cols if x)
        xw = (TEXT_WIDTH_CM - fixed) / max(nx, 1)
        widths = [float(p) + 0.25 if p else (1.3 if c else xw) for p, x, c in cols]
        body = body.replace("\\hline", "")
        rows = []
        for row in split_top(body, "\\\\"):
            if not row.strip():
                continue
            cells = [c.strip() for c in split_top(row, "&")]
            rows.append(cells)
        self.grid(rows, widths)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---- front matter
    def title_page(self):
        def line(text, size, bold=False, after=6):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(after)
            add_runs(p, self.r(text, bold=bold), size)
            return p
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(LOGO, width=Cm(3.2))
        p.paragraph_format.space_after = Pt(14)
        line("\\ReportTitle", 20, True, 16)
        line("Internship Report", 16, False, 4)
        line("Session \\Session", 13, False, 14)
        line("A report submitted in partial fulfilment of the\\\\requirements for the degree of", 13, True, 4)
        line("\\Degree", 13, False, 14)
        for head, val in (("Submitted By", "\\StudentName{} \\RegNo"),
                          ("Internship Organization", "\\Organization"),
                          ("Supervised By", "\\Supervisor")):
            line(head, 13, True, 2)
            line(val, 13, False, 14)
        line("", 12, False, 20)
        line("\\Department", 13, True, 0)
        line("\\Faculty", 13, True, 0)
        line("University of Kotli, Azad Jammu and Kashmir", 13, True, 12)
        line("\\SubmissionDate", 13)

    def details(self):
        self.front_title("Internship Details", page_break=False)
        rows = [["Organization", "\\Organization"], ["Branch / Location", "\\OrgLocation"],
                ["Department", "\\OrgDepartment"], ["Position Held", "\\Position"],
                ["Internship Period", "\\StartDate{} to \\EndDate{} (\\Duration)"],
                ["Organizational Supervisor", "\\OrgSupervisor, \\OrgSupervisorDesig"],
                ["Area of Specialization", self.m.get("Specialization", "Human Resource Management")]]
        rows = [[self.r(a, bold=True), self.r(b)] for a, b in rows]
        self.grid(rows, [4.6, TEXT_WIDTH_CM - 4.6], header=False)
        self.doc.add_paragraph()
        hdr = [self.r(x, bold=True) for x in ("Sr.#", "Reg.#", "Student Name", "Email ID", "Signature")]
        val = [self.r(x) for x in ("(i)", "\\RegNo", "\\StudentName", "\\StudentEmail", "")]
        t = self.grid([[self.r("Student Details", bold=True), None, None, None, None], hdr, val],
                      [1.3, 3.3, 3.2, 4.0, 2.4], header=False)
        merged = t.cell(0, 0).merge(t.cell(0, 4))
        merged.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for p in merged.paragraphs[1:]:
            p._p.getparent().remove(p._p)
        self.doc.add_paragraph()
        self.para("I hereby confirm that the work submitted in this report is my own, that it "
                  "truthfully describes the internship I completed, and that appropriate credit "
                  "has been given where reference has been made to the work of others.", italic=True)

    def plagiarism(self):
        self.front_title("Plagiarism Free Certificate")
        self.para("This is to certify that the undersigned student, \\textbf{\\StudentName{} "
                  "(Reg. No. \\RegNo)}, has submitted this Internship Report to the "
                  "\\textbf{\\Department}, \\textbf{University of Kotli, Azad Jammu and Kashmir}.")
        self.para("I declare that this internship report is my original work, prepared on the basis "
                  "of the internship completed at \\textbf{\\Organization} and under the supervision "
                  "of \\textbf{\\Supervisor}. I further declare that the similarity index of this "
                  "report is \\underline{\\hspace{1cm}}\\%, which is within the acceptable limit "
                  "(less than 20\\%) as prescribed by HEC.")
        t = self.grid([[self.r("Student", bold=True), self.r("\\StudentName"),
                        self.r("Signature", bold=True), []]], [3.0, 5.2, 2.6, 3.4], header=False)
        t.rows[0].height = Cm(1.3)
        p = self.front_title("Supervisor Details", page_break=False, size=16)
        p.paragraph_format.space_before = Pt(18)
        t = self.grid([[self.r("Name of Supervisor:", bold=True), self.r("\\Supervisor")],
                       [self.r("Designation:", bold=True), self.r("\\SupervisorDesig")],
                       [self.r("Signature:", bold=True), []]], [4.6, TEXT_WIDTH_CM - 4.6], header=False)
        t.rows[2].height = Cm(1.3)
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        add_runs(p, [("Date: ", True, False, False), ("_" * 22, False, False, False)])

    def toc_page(self):
        self.front_title("Table of Contents")
        p = self.doc.add_paragraph()
        add_field(p, 'TOC \\o "1-3" \\h \\z \\u')
        # Static copy shown until Word refreshes the field (Word asks on opening).
        fld_end = p._p[-1]
        p._p.remove(fld_end)
        for lvl, text in self.toc:
            q = self.doc.add_paragraph(style=f"TOC {lvl}")
            q.add_run(text)
        q = self.doc.add_paragraph()
        r = OxmlElement("w:r")
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), "end")
        r.append(e)
        q._p.append(r)

    def lot_page(self):
        self.front_title("List of Tables")
        p = self.doc.add_paragraph()
        add_field(p, 'TOC \\h \\z \\t "Caption,1"',
                  "Right-click here and choose \u201cUpdate Field\u201d to list the tables.")

    def lof_page(self):
        self.front_title("List of Figures")
        p = self.doc.add_paragraph()
        add_field(p, 'TOC \\h \\z \\t "Figure Caption,1"',
                  "Right-click here and choose \u201cUpdate Field\u201d to list the figures.")

    def diagram(self, key, caption):
        import diagrams
        sys.path.insert(0, SRC)
        from diagram_specs import SPECS
        im = diagrams.render(SPECS[key])
        buf = io.BytesIO()
        im.save(buf, "PNG", dpi=(430, 430))
        buf.seek(0)
        w, h = im.size
        width = min(14.0, 11.5 * w / h)          # tall diagrams are capped at 11.5 cm high
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(buf, width=Cm(width))
        self.fig += 1
        c = self.doc.add_paragraph(style="Figure Caption")
        r = c.add_run(f"Figure {self.chap}.{self.fig}: ")
        r.bold = True
        add_runs(c, inline(caption, self.refs))

    def certificate(self):
        self.heading("Appendix A: Internship Certificate", 1, page_break=True)
        self.para("The internship completion certificate issued by \\Organization{} is reproduced below.")
        files = [f for f in glob.glob(os.path.join(self.folder, "*"))
                 if f.lower().endswith((".pdf", ".jpg", ".jpeg", ".png"))
                 and not os.path.basename(f).startswith("Internship_Report_")]
        if not files:
            self.para("[Certificate to be attached]", align=WD_ALIGN_PARAGRAPH.CENTER)
            return
        if files[0].lower().endswith(".pdf"):
            page = pymupdf.open(files[0])[0]
            png = page.get_pixmap(dpi=150).tobytes("png")
            w, h = page.rect.width, page.rect.height
        else:
            from PIL import Image
            with open(files[0], "rb") as f:
                png = f.read()
            w, h = Image.open(io.BytesIO(png)).size
        width = min(TEXT_WIDTH_CM, 17.5 * w / h)
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(io.BytesIO(png), width=Cm(width))
        p = self.doc.add_paragraph()  # not "Caption": keeps it out of the List of Tables
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(p, self.r("Internship certificate issued by \\OrgShort"), 11)

    def new_section(self, fmt):
        s = self.doc.add_section(WD_SECTION.NEW_PAGE)
        set_margins(s)
        page_number_format(s, fmt)
        if fmt == "lowerRoman":
            s.footer.is_linked_to_previous = False
            p = s.footer.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_field(p, "PAGE", "i")

    # ---- main loop
    def build(self):
        first_front = True
        for kind, d in self.blocks:
            if kind == "MakeTitlePage":
                self.title_page()
            elif kind == "pagenumbering":
                self.new_section("lowerRoman" if d == "roman" else "decimal")
                first_front = True
            elif kind == "MakeInternshipDetails":
                self.details()
            elif kind == "MakePlagiarismCertificate":
                self.plagiarism()
            elif kind == "tableofcontents":
                self.toc_page()
            elif kind == "listoftables":
                self.lot_page()
            elif kind == "listoffigures":
                self.lof_page()
            elif kind == "diagram":
                self.diagram(*d)
            elif kind == "chapter":
                if d["star"]:
                    if d["toc"]:
                        self.heading(d["title"], 1, page_break=True)
                    else:
                        self.front_title(d["title"])
                    continue
                self.chap += 1
                self.sec = self.tab = self.fig = 0
                # "Chapter N" and the title form one Heading 1, so the TOC reads
                # "Chapter N  Title ..... page"
                p = self.doc.add_paragraph(style="Heading 1")
                p.add_run(f"Chapter {self.chap}")
                p.add_run().add_break()
                p.add_run().add_break()
                add_runs(p, inline(d["title"], self.refs))
                p.paragraph_format.space_before = Pt(60)
                p.paragraph_format.space_after = Pt(24)
                if not first_front:
                    p.paragraph_format.page_break_before = True
                first_front = False
            elif kind == "section":
                if d["star"]:
                    p = self.front_title(d["title"], page_break=False, size=16)
                    continue
                self.sec += 1
                self.sub = 0
                self.heading(f"{self.chap}.{self.sec}\u2003{d['title']}", 2)
            elif kind == "subsection":
                self.sub += 1
                self.heading(f"{self.chap}.{self.sec}.{self.sub}\u2003{d['title']}", 3)
            elif kind == "para":
                self.para(d)
            elif kind in ("itemize", "enumerate"):
                self.bullets(self.items_of(d), numbered=(kind == "enumerate"))
            elif kind == "flushright":
                inner = re.sub(r"\\(begin|end)\{flushright\}", "", d)
                self.doc.add_paragraph()
                self.para(inner.strip(), align=WD_ALIGN_PARAGRAPH.RIGHT)
            elif kind == "table":
                self.table(d)
            elif kind == "certificate":
                self.certificate()
        # ask Word to refresh TOC / page fields when the file is opened
        settings = self.doc.settings.element
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)
        core = self.doc.core_properties
        core.author = expand(self.m["StudentName"], self.m)
        core.title = re.sub(r"\\\\", " ", expand(self.m["ReportTitle"], self.m))
        return self.doc


def build(folder_name):
    src = os.path.join(SRC, folder_name + ".tex")
    folder = os.path.join(ROOT, folder_name)
    with open(src, encoding="utf-8") as f:
        rep = Report(folder, f.read())
    name = re.sub(r"\s+", "_", rep.v("StudentName").strip())
    out = os.path.join(folder, f"Internship_Report_{name}.docx")
    rep.build().save(out)
    print("  ->", os.path.relpath(out, ROOT))
    return out


PS_FINALIZE = r"""
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
foreach ($f in $args) {
  $d = $w.Documents.Open($f, $false, $false)
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  $d.Fields.Update() | Out-Null
  $d.Save(); $d.Close()
}
$w.Quit()
"""


def finalize_with_word(paths):
    """If Microsoft Word is installed, let it fill in the TOC page numbers so the
    file opens finished. Otherwise Word will offer to update fields on opening."""
    import subprocess
    import tempfile
    ps = os.path.join(tempfile.gettempdir(), "uok_finalize.ps1")
    with open(ps, "w", encoding="utf-8") as f:
        f.write(PS_FINALIZE)
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps] + paths,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("  (Word not available: tables of contents will update when opened)")
        return
    for p in paths:  # page numbers are now filled in; no need to prompt on open
        d = Document(p)
        for e in d.settings.element.findall(qn("w:updateFields")):
            d.settings.element.remove(e)
        d.save(p)
    print("  tables of contents filled in by Word")


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(os.path.splitext(os.path.basename(p))[0]
                                   for p in glob.glob(os.path.join(SRC, "*.tex")))
    outs = []
    for n in names:
        print("Building", n)
        outs.append(build(n))
    if os.name == "nt":
        finalize_with_word(outs)
