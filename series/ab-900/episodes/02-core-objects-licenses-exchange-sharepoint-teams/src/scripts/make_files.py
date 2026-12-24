#!/usr/bin/env python3
"""Make the three fictional Contoso files that AB-900 Exam Prep #2 uploads to the Contoso HR Policies site.

Usage: python src/scripts/make_files.py [<output folder>]      (default: ./out)
Reads src/files/*.txt and *.csv next to this script and writes:
  Contoso travel policy.docx, Contoso onboarding guide.docx, Contoso salary bands 2027.xlsx
Needs python-docx and openpyxl (pip install python-docx openpyxl). Local only: no sign-in, no network.
"""
import csv
import sys
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "files"


def main(argv):
    out = Path(argv[0] if argv else "out")
    out.mkdir(parents=True, exist_ok=True)
    import docx
    import openpyxl
    for src, name in (("contoso-travel-policy.txt", "Contoso travel policy.docx"),
                      ("contoso-onboarding-guide.txt", "Contoso onboarding guide.docx")):
        lines = [l for l in (FILES / src).read_text(encoding="utf-8").splitlines() if l.strip()]
        d = docx.Document()
        d.add_heading(lines[0], level=1)
        for line in lines[1:]:
            d.add_paragraph(line)
        d.save(out / name)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bands 2027"
    with open(FILES / "contoso-salary-bands-2027.csv", encoding="utf-8") as fh:
        for i, row in enumerate(csv.reader(fh)):
            ws.append([int(c) if i and c.isdigit() else c for c in row])
    wb.save(out / "Contoso salary bands 2027.xlsx")
    for p in sorted(out.glob("Contoso *")):
        print(f"{p.name}  {p.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
