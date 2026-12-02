"""Build every intern's report.

For each person folder (any folder that contains an Internship_Report_*.tex):
  1. render page 1 of the certificate PDF in that folder to certificate.png
  2. compile the report with pdflatex (twice, for the table of contents)
  3. delete LaTeX auxiliary files

Usage:  python build.py            # build all folders
        python build.py "Ali Matloob"   # build one folder
Needs:  pdflatex (MiKTeX / TeX Live) and PyMuPDF (pip install pymupdf)
"""
import glob
import os
import subprocess
import sys

import pymupdf

ROOT = os.path.dirname(os.path.abspath(__file__))
AUX = (".aux", ".log", ".toc", ".lot", ".lof", ".out")


def render_certificate(folder):
    pdfs = [p for p in glob.glob(os.path.join(folder, "*.pdf"))
            if not os.path.basename(p).startswith("Internship_Report_")]
    if not pdfs:
        print(f"  ! no certificate PDF found in {folder}")
        return
    doc = pymupdf.open(pdfs[0])
    pix = doc[0].get_pixmap(dpi=150)
    pix.save(os.path.join(folder, "certificate.png"))


def build(folder):
    texs = glob.glob(os.path.join(folder, "Internship_Report_*.tex"))
    if not texs:
        return
    print(f"Building {os.path.basename(folder)}")
    render_certificate(folder)
    tex = os.path.basename(texs[0])
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex],
                           cwd=folder, capture_output=True, text=True, errors="replace")
        if r.returncode != 0:
            print(r.stdout[-3000:])
            sys.exit(f"pdflatex failed for {tex}")
    stem = os.path.splitext(tex)[0]
    with open(os.path.join(folder, stem + ".log"), encoding="latin-1") as f:
        over = [l.strip() for l in f if l.startswith(("Overfull", "LaTeX Warning: Float too large"))]
    for l in over:
        print("  ! layout:", l)
    for ext in AUX:
        p = os.path.join(folder, stem + ext)
        if os.path.exists(p):
            os.remove(p)
    print(f"  -> {stem}.pdf")


if __name__ == "__main__":
    targets = sys.argv[1:] or sorted(
        d for d in os.listdir(ROOT)
        if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith((".", "_")))
    for d in targets:
        build(os.path.join(ROOT, d))
