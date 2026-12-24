#!/usr/bin/env python3
"""AB-620 Exam Prep, episode 2: read-only lab check of your development environment.

  python ab620_lab.py check

Prints what the series needs before the first agent is built, and changes nothing:
  - the publisher Contoso Facilities Group (prefix cpr) that the series' solution uses;
  - the unmanaged solution AB620 Agent Lab (AB620AgentLab): "not created yet" before the solution take, then its
    version, managed flag, publisher prefix and number of components;
  - the agent Contoso Procurement Concierge: "not created yet" until episode 3;
  - the Contoso Procure tables and the Finance threshold environment variable that episodes 3, 6 and 7 use, with row
    counts (Dataverse returns @odata.count up to 5,000).
Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN; neither is printed. Exit code 1 only when the
publisher is missing, because nothing else in the episode can work without it.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment  # noqa: E402

PREFIX = "cpr"
SOLUTION = "AB620AgentLab"
AGENT = "Contoso Procurement Concierge"
TABLES = [  # logical name, used from episode
    ("cpr_purchaserequest", 3),
    ("cpr_approvallog", 7),
    ("cpr_quote", 5),
    ("cpr_costcentre", 6),
    ("cpr_catalogitem", 6),
]
VARIABLES = ["cpr_FinanceThreshold", "cpr_ThreeQuoteThreshold"]


def count_rows(dv: Dataverse, entity_set: str, key: str) -> int:
    body = dv.get(f"{entity_set}?$select={key}&$count=true&$top=1")
    return int(body.get("@odata.count", len(body.get("value", []))))


def state(dv: Dataverse) -> dict:
    publisher = dv.first("publishers", f"customizationprefix eq '{PREFIX}'", "publisherid,uniquename,friendlyname")
    solution = dv.first("solutions", f"uniquename eq '{SOLUTION}'",
                        "solutionid,uniquename,friendlyname,version,ismanaged,_publisherid_value")
    components = None
    if solution:
        components = len(dv.all("solutioncomponents", f"_solutionid_value eq {solution['solutionid']}",
                                "solutioncomponentid"))
    agent = dv.first("bots", f"name eq '{AGENT}'", "botid,name")
    tables = []
    for logical, episode in TABLES:
        meta = dv.first("EntityDefinitions", f"LogicalName eq '{logical}'",
                        "LogicalName,EntitySetName,PrimaryIdAttribute")
        rows = count_rows(dv, meta["EntitySetName"], meta["PrimaryIdAttribute"]) if meta else None
        tables.append((logical, episode, rows))
    variables = []
    for name in VARIABLES:
        row = dv.first("environmentvariabledefinitions", f"schemaname eq '{name}'", "schemaname,defaultvalue")
        variables.append((name, row.get("defaultvalue") if row else None, row is not None))
    return {"publisher": publisher, "solution": solution, "components": components, "agent": agent,
            "tables": tables, "variables": variables}


def check(dv: Dataverse) -> int:
    s = state(dv)
    pub, sol = s["publisher"], s["solution"]
    print(f"{'OK     ' if pub else 'MISSING'} publisher prefix {PREFIX}: "
          f"{pub['friendlyname'] if pub else 'not found (the solution needs it)'}")
    if sol:
        same = pub is not None and sol.get("_publisherid_value") == pub.get("publisherid")
        kind = "managed" if sol.get("ismanaged") else "unmanaged"
        print(f"{'OK     ' if same and not sol.get('ismanaged') else 'CHECK  '} solution {SOLUTION}: {kind}, "
              f"version {sol.get('version')}, publisher {'cpr' if same else 'other'}, {s['components']} components")
    else:
        print(f"INFO    solution {SOLUTION}: not created yet")
    print(f"INFO    agent {AGENT}: {'present' if s['agent'] else 'not created yet (episode 3)'}")
    for logical, episode, rows in s["tables"]:
        if rows is None:
            print(f"MISSING table {logical:<22} (needed from episode {episode})")
        else:
            shown = f"{rows}+" if rows >= 5000 else str(rows)
            print(f"OK      table {logical:<22} {shown:>6} rows (episode {episode})")
    for name, default, found in s["variables"]:
        print(f"{'OK     ' if found else 'MISSING'} variable {name}: {default if found else 'not found'}")
    return 0 if pub else 1


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser(description="Read-only AB-620 lab check")
    ap.add_argument("command", choices=["check"])
    ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"))
    return check(dv)


if __name__ == "__main__":
    sys.exit(main())
