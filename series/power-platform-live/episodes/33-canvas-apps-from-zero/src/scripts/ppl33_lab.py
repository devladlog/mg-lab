#!/usr/bin/env python3
"""PPL-33 lab state and tear-down in your environment.

  python ppl33_lab.py check                    # read only
  python ppl33_lab.py teardown [--dry-run]     # deletes the catalog items whose SKU starts with PPL33- only

check    the data the app reads (active catalog items), your lab solution, the canvas app "PPL33 Catalog Desk"
         and every catalog item the episode created (SKU PPL33-...).
teardown deletes the PPL33 catalog items, nothing else. It never touches the 160 seeded items (SKU FAC-...).
         The canvas app itself is deleted in the maker portal, or kept for later episodes.
Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (az account get-access-token --resource <environment URL>), and
LAB_SOLUTION, the unique name of your lab solution (default ContosoLab); the URL and the token are never printed.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment  # noqa: E402

APP = "PPL33 Catalog Desk"
SOLUTION = os.environ.get("LAB_SOLUTION", "ContosoLab")
PREFIX = "PPL33-"


def state(dv: Dataverse) -> dict:
    return {
        "active": len(dv.all("cpr_catalogitems", "cpr_active eq true", "cpr_catalogitemid")),
        "solution": dv.first("solutions", f"uniquename eq '{SOLUTION}'", "solutionid"),
        "app": dv.first("canvasapps", f"displayname eq '{APP}'", "canvasappid,displayname"),
        "ours": dv.all("cpr_catalogitems", f"startswith(cpr_sku,'{PREFIX}')",
                       "cpr_catalogitemid,cpr_sku,cpr_name,cpr_active"),
    }


def check(dv: Dataverse) -> int:
    s = state(dv)
    print(f"{'OK     ' if s['active'] > 0 else 'MISSING'} active catalog items: {s['active']}")
    print(f"{'OK     ' if s['solution'] else 'MISSING'} solution {SOLUTION}")
    print(f"INFO    canvas app {APP}: {'present' if s['app'] else 'not created yet'}")
    print(f"INFO    {PREFIX} catalog items: {len(s['ours'])}")
    for row in sorted(s["ours"], key=lambda r: r["cpr_sku"]):
        print(f"        {row['cpr_sku']:<16} {'active  ' if row.get('cpr_active') else 'inactive'} {row['cpr_name']}")
    return 0 if s["active"] > 0 and s["solution"] else 1


def teardown(dv: Dataverse) -> int:
    for row in state(dv)["ours"]:
        if not row["cpr_sku"].startswith(PREFIX):      # belt and braces: the filter already guarantees it
            continue
        dv.write("DELETE", f"cpr_catalogitems({row['cpr_catalogitemid']})", None, f"catalog item {row['cpr_sku']}")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}; delete the canvas app in the maker portal")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "teardown"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    return check(dv) if a.command == "check" else teardown(dv)


if __name__ == "__main__":
    sys.exit(main())
