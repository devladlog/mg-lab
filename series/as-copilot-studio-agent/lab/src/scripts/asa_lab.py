#!/usr/bin/env python3
"""Lab state of DEVLADLOG Applied Skills, Build an agent in Microsoft Copilot Studio (episodes 2 to 5).

  python asa_lab.py kb [--out DIR]          local, no sign-in: builds the four Contoso vendor policies (.docx)
  python asa_lab.py setup [--dry-run]       publisher Contoso Lab (prefix contoso, choice values 72700...) and the
                                            solution Contoso Vendor Desk Lab, only if they don't exist
  python asa_lab.py seed [--dry-run]        five fictional Vendor Request rows, VR-0001 to VR-0005, only if missing
  python asa_lab.py check                   read only: publisher, solution, agent, table and its rows
  python asa_lab.py teardown [--dry-run]    the solution and the publisher, only once they hold nothing

The Vendor Request table (contoso_vendorrequest) is used from episode 3 on: seed and check need it. kb builds the
.docx files from the Markdown in ../knowledge with the bundled document builder (../kbpack: python-docx, PyYAML).
Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (setup, seed, check, teardown); neither is ever printed.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

PREFIX = "contoso"   # the publisher prefix; the table and column names below start with "contoso_"
PUBLISHER = {"uniquename": "contosolab", "friendlyname": "Contoso Lab", "customizationprefix": PREFIX,
             "customizationoptionvalueprefix": 72700,
             "description": "Publisher of the DEVLADLOG lab solutions (fictional Contoso data)."}
SOLUTION = {"uniquename": "ContosoVendorDeskLab", "friendlyname": "Contoso Vendor Desk Lab", "version": "1.0.0.0",
            "description": "Contoso Vendor Desk agent, workflow and Vendor Request table (DEVLADLOG Applied Skills)."}
AGENT = "Contoso Vendor Desk"
TABLE = "contoso_vendorrequest"
ENTITY_SET = "contoso_vendorrequests"
COLUMNS = ("contoso_vendorrequestid,contoso_requestnumber,contoso_vendorname,contoso_category,"
           "contoso_estimatedannualcost,contoso_approvaltier,contoso_status")
# Choice values of the Vendor Request table: the publisher's choice value prefix is 72700.
CATEGORIES = {"Hosting": 727000000, "Printing": 727000001, "Travel": 727000002, "Security": 727000003,
              "Other": 727000004}
STATUSES = {"Submitted": 727000000, "Approved": 727000001, "Rejected": 727000002}
TIERS = ((25000, "Finance director, after a security review"), (5000, "Procurement manager"), (0, "Team lead"))

# Five fictional vendors, in the order they get their request numbers. Tiers follow the Contoso Vendor Onboarding
# Policy (below 5,000 team lead; 5,000 to 24,999 procurement manager; 25,000 and above finance director).
SEED = [
    {"vendor": "Fabrikam Cloud", "category": "Hosting", "cost": 48000, "status": "Approved",
     "justification": "Hosting for the contract archive."},
    {"vendor": "Northwind Print", "category": "Printing", "cost": 4200, "status": "Approved",
     "justification": "Contract printing for client mailings."},
    {"vendor": "Adventure Works Travel", "category": "Travel", "cost": 18500, "status": "Submitted",
     "justification": "Travel booking for the sales team."},
    {"vendor": "Contoso Security Labs", "category": "Security", "cost": 26000, "status": "Submitted",
     "justification": "Yearly penetration test of the customer portal."},
    {"vendor": "Litware Facilities", "category": "Other", "cost": 7300, "status": "Rejected",
     "justification": "Plant care and cleaning for the Lisbon office."},
]


def tier(cost: float) -> str:
    return next(name for floor, name in TIERS if cost >= floor)


def label(mapping: dict, value) -> str:
    return next((k for k, v in mapping.items() if v == value), "?")


# ---- kb (local) ------------------------------------------------------------------------------------------------

def kbpack_src() -> Path | None:
    """The folder that holds kbpack/ and knowledge/: KBPACK_SRC if set, else this lab's src folder."""
    env = os.environ.get("KBPACK_SRC")
    if env:
        return Path(env)
    src = HERE.parent
    return src if (src / "kbpack").is_dir() and (src / "knowledge").is_dir() else None


def kb(out: Path) -> int:
    src = kbpack_src()
    if src is None:
        print("MISSING the document builder: keep src/kbpack and src/knowledge next to src/scripts, or set KBPACK_SRC")
        return 2
    sys.path.insert(0, str(src))
    from kbpack import docbuild  # noqa: E402
    sources = [s for s in docbuild.load_sources(src / "knowledge") if s.library == "Policies"]
    target = out / "Policies"
    total = 0
    for s in sources:
        f = docbuild.build_docx(s, target / s.docx_name)
        size = f.stat().st_size
        total += size
        print(f"BUILT   {f.name:<42} {size / 1024:6.1f} KB  {s.title}")
    skipped = [s.path.name for s in docbuild.load_sources(src / "knowledge") if s.library != "Policies"]
    for name in skipped:
        print(f"SKIPPED {name:<42}           restricted, not for this agent")
    print(f"{len(sources)} files for Add knowledge, {total / 1024:.1f} KB in all, in {target}")
    return 0


# ---- Dataverse ---------------------------------------------------------------------------------------------------

def find_publisher(dv: Dataverse):
    return dv.first("publishers", f"uniquename eq '{PUBLISHER['uniquename']}'",
                    "publisherid,uniquename,customizationprefix,customizationoptionvalueprefix")


def find_solution(dv: Dataverse):
    return dv.first("solutions", f"uniquename eq '{SOLUTION['uniquename']}'", "solutionid,uniquename")


def table_exists(dv: Dataverse) -> bool:
    return bool(dv.all("EntityDefinitions", f"LogicalName eq '{TABLE}'", "LogicalName"))


def rows(dv: Dataverse) -> list[dict]:
    return sorted(dv.get(f"{ENTITY_SET}?$select={COLUMNS}").get("value", []),
                  key=lambda r: str(r.get("contoso_requestnumber") or ""))


def setup(dv: Dataverse) -> int:
    pub = find_publisher(dv)
    if pub:
        print(f"OK      publisher {PUBLISHER['friendlyname']} exists")
        pub_id = pub["publisherid"]
    else:
        made = dv.write("POST", "publishers", dict(PUBLISHER), f"publisher {PUBLISHER['friendlyname']}")
        pub_id = made.get("publisherid", "<new>")
    if find_solution(dv):
        print(f"OK      solution {SOLUTION['friendlyname']} exists")
    else:
        body = dict(SOLUTION, **{"publisherid@odata.bind": f"/publishers({pub_id})"})
        dv.write("POST", "solutions", body, f"solution {SOLUTION['friendlyname']}")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    return 0


def seed(dv: Dataverse) -> int:
    if not table_exists(dv):
        print(f"MISSING table {TABLE}: create the Vendor Request table first (episode 3)")
        return 1
    existing = rows(dv)
    if not existing:   # a new table: Dataverse starts autonumbers at 1000 (Learn), so start this one at VR-0001
        dv.write("POST", "SetAutoNumberSeed",
                 {"EntityName": TABLE, "AttributeName": "contoso_requestnumber", "Value": 1}, "request numbers from VR-0001")
    names = {str(r.get("contoso_vendorname", "")).lower() for r in existing}
    present = 0
    for item in SEED:
        if item["vendor"].lower() in names:
            present += 1
            continue
        dv.write("POST", ENTITY_SET, {
            "contoso_vendorname": item["vendor"],
            "contoso_category": CATEGORIES[item["category"]],
            "contoso_estimatedannualcost": item["cost"],
            "contoso_justification": item["justification"],
            "contoso_approvaltier": tier(item["cost"]),
            "contoso_status": STATUSES[item["status"]],
        }, f"vendor request {item['vendor']}")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(dv.log)} writes{' planned (dry run)' if dv.dry_run else ''}; {present} seed rows were already there")
    return 0


def fmt_row(r: dict) -> str:
    cost = r.get("contoso_estimatedannualcost")
    money = f"{float(cost):>9,.0f} EUR" if cost is not None else "        ? EUR"
    return (f"        {str(r.get('contoso_requestnumber') or '-'):<8} {str(r.get('contoso_vendorname') or ''):<24} "
            f"{label(CATEGORIES, r.get('contoso_category')):<9} {money}  {str(r.get('contoso_approvaltier') or ''):<42} "
            f"{label(STATUSES, r.get('contoso_status'))}")


def check(dv: Dataverse) -> int:
    pub, sol = find_publisher(dv), find_solution(dv)
    if pub:
        ok = pub.get("customizationprefix") == PREFIX and int(pub.get("customizationoptionvalueprefix") or 0) == 72700
        print(f"{'OK     ' if ok else 'CHECK  '} publisher {PUBLISHER['friendlyname']}: prefix "
              f"{pub.get('customizationprefix')}, choice value prefix {pub.get('customizationoptionvalueprefix')}")
    else:
        print(f"MISSING publisher {PUBLISHER['friendlyname']}")
    print(f"{'OK     ' if sol else 'MISSING'} solution {SOLUTION['friendlyname']}")
    agent = dv.first("bots", f"name eq '{quote_odata(AGENT)}'", "name")
    print(f"INFO    agent {AGENT}: {'present' if agent else 'not created yet'}")
    if table_exists(dv):
        found = rows(dv)
        print(f"INFO    table Vendor Request: {len(found)} rows")
        for r in found:
            print(fmt_row(r))
    else:
        print("INFO    table Vendor Request: not created yet")
    return 0 if pub and sol else 1


def teardown(dv: Dataverse) -> int:
    if table_exists(dv):
        print(f"KEPT    table {TABLE} still exists: delete the Vendor Request table first")
        return 1
    sol = find_solution(dv)
    if sol:
        parts = dv.all("solutioncomponents", f"_solutionid_value eq {sol['solutionid']}", "solutioncomponentid")
        if parts:
            print(f"KEPT    solution {SOLUTION['friendlyname']}: it still holds {len(parts)} components "
                  "(delete the agent and the workflow first)")
            return 1
        dv.write("DELETE", f"solutions({sol['solutionid']})", None, f"solution {SOLUTION['friendlyname']}")
    pub = find_publisher(dv)
    if pub:
        others = dv.all("solutions", f"_publisherid_value eq {pub['publisherid']}", "solutionid")
        if [s for s in others if not sol or s["solutionid"] != sol["solutionid"]]:
            print(f"KEPT    publisher {PUBLISHER['friendlyname']}: other solutions use it")
        else:
            dv.write("DELETE", f"publishers({pub['publisherid']})", None, f"publisher {PUBLISHER['friendlyname']}")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=["kb", "setup", "seed", "check", "teardown"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", type=Path, default=Path("out") / "kb", help="kb: output folder")
    a = ap.parse_args(argv)
    if a.command == "kb":
        return kb(a.out)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    return {"setup": setup, "seed": seed, "check": check, "teardown": teardown}[a.command](dv)


if __name__ == "__main__":
    sys.exit(main())
