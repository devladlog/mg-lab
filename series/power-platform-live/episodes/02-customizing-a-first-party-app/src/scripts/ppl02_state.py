#!/usr/bin/env python3
"""PPL-02 state check, run before the demo, in the Sales Trial environment, as the lab owner (read only: it never writes).

  python ppl02_state.py show [--part <chapter>]

Compares the environment with src/customization/contososaleslab.yaml, chapter by chapter, and prints OK / MISSING per
component, so a new run can start from a known state. Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (never printed).
Parts, in demo order: publisher, columns, sitevisit, view, chart. (The form tab, the site map page and the BPF step
are checked in the app during the demo: their XML isn't worth parsing for a yes/no.)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

SPEC = yaml.safe_load((Path(__file__).resolve().parents[1] / "customization" / "contososaleslab.yaml").read_text(encoding="utf-8"))
PARTS = ["publisher", "columns", "sitevisit", "view", "chart"]


def exists(dv: Dataverse, path: str) -> bool:
    status, _ = dv.send("GET", path, None)
    return status < 400


def checks(dv: Dataverse) -> list[tuple[str, str, bool]]:
    out = []
    pub = dv.first("publishers", f"uniquename eq '{SPEC['publisher']['uniqueName']}'", "customizationprefix,customizationoptionvalueprefix")
    out.append(("publisher", f"publisher {SPEC['publisher']['uniqueName']} with prefix {SPEC['publisher']['prefix']}",
                bool(pub) and pub.get("customizationprefix") == SPEC["publisher"]["prefix"]))
    sol = dv.first("solutions", f"uniquename eq '{SPEC['solution']['uniqueName']}'", "uniquename,version")
    out.append(("publisher", f"solution {SPEC['solution']['uniqueName']}", bool(sol)))
    for table, cols in SPEC["newColumns"].items():
        for c in cols:
            out.append(("columns", f"{table}.{c['logicalName']}",
                        exists(dv, f"EntityDefinitions(LogicalName='{table}')/Attributes(LogicalName='{c['logicalName']}')?$select=LogicalName")))
    for t in SPEC["newTables"]:
        out.append(("sitevisit", f"table {t['logicalName']}", exists(dv, f"EntityDefinitions(LogicalName='{t['logicalName']}')?$select=LogicalName")))
        for c in t["columns"]:
            out.append(("sitevisit", f"{t['logicalName']}.{c['logicalName']}",
                        exists(dv, f"EntityDefinitions(LogicalName='{t['logicalName']}')/Attributes(LogicalName='{c['logicalName']}')?$select=LogicalName")))
    v = SPEC["view"]
    out.append(("view", f"view {v['name']}", bool(dv.first("savedqueries", f"name eq '{quote_odata(v['name'])}' and returnedtypecode eq '{v['table']}'", "savedqueryid"))))
    ch = SPEC["chart"]
    out.append(("chart", f"chart {ch['name']}", bool(dv.first("savedqueryvisualizations", f"name eq '{quote_odata(ch['name'])}'", "savedqueryvisualizationid"))))
    return out


def show(dv: Dataverse, part: str | None) -> int:
    upto = PARTS[: PARTS.index(part) + 1] if part else PARTS
    missing = 0
    for p, what, ok in checks(dv):
        if p in upto:
            print(f"{'OK     ' if ok else 'MISSING'} {p:10} {what}")
            missing += not ok
    print(f"{missing} missing up to part {upto[-1]}")
    return 1 if missing else 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["show"])
    ap.add_argument("--part", choices=PARTS)
    a = ap.parse_args(argv)
    return show(Dataverse(transport or from_environment("DATAVERSE_URL")), a.part)


if __name__ == "__main__":
    sys.exit(main())
