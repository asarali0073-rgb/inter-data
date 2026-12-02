# Intern Data – Internship Reports

Each folder belongs to one intern and contains:

| File | What it is |
|---|---|
| `*.pdf` (original) | The internship certificate issued by the organization |
| `Internship_Report_<Name>.pdf` | The finished internship report (ready to print) |
| `Internship_Report_<Name>.tex` | The editable source of the report |
| `certificate.png` | The certificate rendered as an image for Appendix A |

All reports use the same University of Kotli AJK report layout (based on the
department's FYP thesis format): cover page with university logo, Internship
Details, Plagiarism Free Certificate, Abstract, Acknowledgment, Table of
Contents, List of Tables, eight chapters, References and the certificate as
Appendix A. Font: Times New Roman, 12 pt, 1.5 line spacing, A4.

The shared layout lives in `_template/` (`uok-internship.sty` and the logo).

## Before submitting

Open the student's `.tex` file and fill in the lines at the top:

- `\RegNo` – registration number (currently `2022-UOK-XXXXX`)
- `\StudentEmail` – student email
- `\Supervisor` / `\SupervisorDesig` – university supervisor and designation

Then rebuild the PDF (below). The similarity % on the Plagiarism page and the
signatures are left blank to be filled by hand.

## Adding a new intern

1. Create a folder with the intern's name and put the certificate PDF in it.
2. Copy an existing `Internship_Report_*.tex` into the folder, rename it
   `Internship_Report_<Name>.tex`, and update the details block at the top
   and the chapter content to match the new internship.
3. Run `python build.py "<Folder Name>"` (or `python build.py` for all).

`build.py` needs a LaTeX installation (MiKTeX or TeX Live) and
`pip install pymupdf`. The `.tex` files can also be compiled on Overleaf
(upload the student folder together with `_template/`).
