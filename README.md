# Intern Data – Internship Reports

Each intern's folder contains:

| File | What it is |
|---|---|
| certificate (`.pdf`) | The internship certificate issued by the organization |
| `Internship_Report_<Name>.docx` | The internship report in Microsoft Word, ready to edit and print |

All reports use the same University of Kotli AJK report layout (based on the
department's FYP thesis format): cover page with university logo, Internship
Details, Plagiarism Free Certificate, Abstract, Acknowledgment, Table of
Contents, List of Tables, List of Figures, eight chapters and References. The
certificate is kept as a separate file and is not added to the report. Font: Times New Roman 12 pt, 1.5 line spacing, A4.

Each report has diagrams drawn for that intern's own work (organization chart,
workflows of the tasks they did, process cycles and an internship timeline).
They are defined in `_sources/diagram_specs.py` and placed in a report with
`\diagram{key}{Caption}`.

## Before submitting

Open the Word file and fill in:

- registration number (currently `2022-UOK-XXXXX`)
- student email (currently `email@example.com`)
- university supervisor name and designation (currently `Supervisor Name`)
- the similarity % on the Plagiarism page, and signatures

If page numbers change after editing, right-click the Table of Contents and
choose **Update Field → Update entire table**.

## Adding a new intern

1. Create a folder with the intern's name and put the certificate PDF in it.
2. Copy one of the files in `_sources/` to `_sources/<Folder Name>.tex` and
   rewrite the details block at the top and the chapter text for the new
   internship.
3. Run `python build_reports.py "<Folder Name>"` (or `python build_reports.py`
   for everyone). The Word report is written into the intern's folder.

Requires `pip install python-docx pillow`. If Microsoft Word is
installed, the script also lets Word fill in the Table of Contents page
numbers.

Nazmora Management they must be belong to our this company will be provided the letters till december 2026
