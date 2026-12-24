#!/usr/bin/env python3
"""Validate a merged table file before you commit the merge (MB-500 Exam Prep, episode 4).

No conflict markers isn't the same as a correct merge. This check reads the simplified table XML and lists its
fields. It fails when the file still has conflict markers, when it isn't well-formed XML, when a field doesn't have
exactly one name and at most one extended data type, or when two fields share a name.

Usage:
  python3 check_table_fields.py <path to CprFacilitySite.xml>

Exit code 0 when the table is valid, 1 when it isn't.
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MARKERS = ("<<<<<<<", "=======", ">>>>>>>", "|||||||")


def check(path: Path, out=print) -> int:
    text = path.read_text(encoding="utf-8")
    marked = [n for n, line in enumerate(text.splitlines(), 1) if line.startswith(MARKERS)]
    if marked:
        out(f"FAIL conflict markers on line(s) {', '.join(map(str, marked))}: resolve them first")
        return 1
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        out(f"FAIL not well-formed XML: {e}")
        return 1
    fields = root.findall("./Fields/AxTableField")
    problems, seen = [], set()
    for i, f in enumerate(fields, 1):
        names = [n.text or "" for n in f.findall("Name")]
        edts = [e.text or "" for e in f.findall("ExtendedDataType")]
        out(f"{i}. {' + '.join(names) or '(no name)'} ({' + '.join(edts) or 'no extended data type'})")
        if len(names) != 1:
            problems.append(f"field {i} has {len(names)} names")
        if len(edts) > 1:
            problems.append(f"field {i} has {len(edts)} extended data types")
        for n in names:
            if n in seen:
                problems.append(f"field name {n} appears twice")
            seen.add(n)
    if problems:
        out(f"FAIL {len(fields)} field element(s): " + "; ".join(problems))
        return 1
    out(f"OK {len(fields)} field(s), each with one name")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    return check(Path(argv[0]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
