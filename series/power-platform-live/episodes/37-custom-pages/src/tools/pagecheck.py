#!/usr/bin/env python3
"""PPL-37 pagecheck: do the custom pages the command script opens really ship in the solution?

  python src/tools/pagecheck.py names src/webresources/cpr_ppl37_commands.js
  python src/tools/pagecheck.py check <unpacked solution folder> src/webresources/cpr_ppl37_commands.js

'check' reads CanvasApps/*.meta.xml of a solution unpacked with 'pac solution unpack' and prints each canvas app
with its Canvas App Type (Dataverse canvasapp.canvasapptype: 0 classic canvas app, 1 component library,
2 custom page, 3 unified app, 4 code app, 5 mobile app). It fails when a page name used in the script is missing
from the solution or is not a custom page. Offline, standard library only.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TYPES = {0: "classic canvas app", 1: "component library", 2: "custom page", 3: "unified app", 4: "code app",
         5: "mobile app"}
PAGES_BLOCK = re.compile(r"var\s+PAGES\s*=\s*\{(?P<body>.*?)\};", re.S)
ENTRY = re.compile(r"(?P<key>\w+)\s*:\s*\"(?P<name>[^\"]+)\"")


def page_names(script: str) -> dict[str, str]:
    block = PAGES_BLOCK.search(script)
    if not block:
        raise ValueError("no 'var PAGES = {...};' block in the script")
    return {m["key"]: m["name"] for m in ENTRY.finditer(block["body"])}


def canvas_apps(solution: Path) -> dict[str, dict]:
    apps = {}
    for meta in sorted((solution / "CanvasApps").glob("*.meta.xml")):
        root = ET.parse(meta).getroot()
        name = (root.findtext("Name") or "").strip()
        kind = int((root.findtext("CanvasAppType") or "-1").strip())
        apps[name] = {"display": (root.findtext("DisplayName") or "").strip(), "type": kind,
                      "label": TYPES.get(kind, f"unknown ({kind})")}
    return apps


def check(solution: Path, script: str) -> list[str]:
    apps = canvas_apps(solution)
    problems = []
    for key, name in page_names(script).items():
        if name not in apps:
            problems.append(f"{key}: {name} is not in the solution")
        elif apps[name]["type"] != 2:
            problems.append(f"{key}: {name} is a {apps[name]['label']}, not a custom page")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "names":
        for key, name in page_names(Path(argv[1]).read_text(encoding="utf-8")).items():
            print(f"{key:14} {name}")
        return 0
    if len(argv) == 3 and argv[0] == "check":
        solution, script = Path(argv[1]), Path(argv[2]).read_text(encoding="utf-8")
        for name, app in canvas_apps(solution).items():
            print(f"{app['label']:18} {name:34} {app['display']}")
        problems = check(solution, script)
        for p in problems:
            print("FAIL", p)
        print(f"{len(page_names(script))} page names in the script, {len(problems)} problems")
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
