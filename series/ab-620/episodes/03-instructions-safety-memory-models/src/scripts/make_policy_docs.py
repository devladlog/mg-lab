#!/usr/bin/env python3
"""Turn the fictional Contoso policies in src/knowledge/*.md into Word files for the SharePoint folder
"AB620 Procurement Policies" (AB-620 Exam Prep, episode 3). Run it before you upload the policies.

  python make_policy_docs.py <knowledge folder> <output folder>

Each file gets a descriptive name and Title property (Learn: the document title is one of the signals the agent
uses to pick SharePoint content), for example "CFG-PRC-02 Three Quotes Rule.docx". Supports the Markdown the
policies use: #, ## headings, paragraphs, "- " bullets, "1. " steps and pipe tables.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

AUTHOR = "Contoso Facilities Group (fictional)"


def parse_title(first_line: str) -> tuple[str, str]:
    """'# Purchasing Policy (CFG-PRC-01)' -> ('CFG-PRC-01', 'Purchasing Policy')."""
    m = re.fullmatch(r"#\s+(.+?)\s+\((CFG-PRC-\d{2})\)\s*", first_line)
    if not m:
        raise ValueError(f"first line must be '# <Title> (CFG-PRC-nn)': {first_line!r}")
    return m.group(2), m.group(1)


def add_table(doc, rows: list[str]) -> None:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows
             if not re.fullmatch(r"\|?\s*-{3,}.*", r.strip())]
    table = doc.add_table(rows=len(cells), cols=len(cells[0]))
    table.style = "Table Grid"
    for i, row in enumerate(cells):
        for j, text in enumerate(row):
            table.cell(i, j).text = text


def convert(md_path: Path, out_dir: Path) -> Path:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    code, title = parse_title(lines[0])
    doc = Document()
    doc.core_properties.title = f"{code} {title}"
    doc.core_properties.author = AUTHOR
    doc.core_properties.subject = "Contoso procurement policy (fictional training document)"
    doc.add_heading(f"{title} ({code})", level=0)
    table: list[str] = []
    for line in lines[1:] + [""]:
        if line.startswith("|"):
            table.append(line)
            continue
        if table:
            add_table(doc, table)
            table = []
        if not line.strip():
            continue
        if line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=1)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:].strip(), style="List Bullet")
        elif re.match(r"\d+\. ", line):
            doc.add_paragraph(line.split(". ", 1)[1].strip(), style="List Number")
        elif line.startswith("  ") and doc.paragraphs:
            doc.paragraphs[-1].add_run(" " + line.strip())          # wrapped continuation of a bullet
        else:
            doc.add_paragraph(line.strip())
    out = out_dir / f"{code} {title}.docx"
    doc.save(out)
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[3].strip())
        return 2
    src, out_dir = Path(argv[0]), Path(argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(src.glob("*.md"))
    for md in files:
        print(f"WROTE   {convert(md, out_dir).name}")
    print(f"DONE    {len(files)} policy documents in {out_dir.name}")
    return 0 if files else 1


if __name__ == "__main__":
    sys.exit(main())
