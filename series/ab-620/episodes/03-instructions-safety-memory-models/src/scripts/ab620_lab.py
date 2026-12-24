#!/usr/bin/env python3
"""AB-620 Exam Prep: lab checks of your development environment (episodes 3, 6, 7 and 12 carry the same copy).

  python ab620_lab.py check                 # publisher, solution, agent, Contoso Procure tables, variables
  python ab620_lab.py sample                # one seed request to ask the agent about in Preview
  python ab620_lab.py requests              # the lab's own requests (tag AB620-), lines and approval logs
  python ab620_lab.py cleanup [--yes]       # tear-down: lists, and with --yes deletes, the tagged rows only

Only `cleanup --yes` writes, and only rows whose cpr_legacyref starts with the lab tag AB620- (the rows the
"Submit purchase request" workflow creates in episodes 6, 7 and 12). Seed data is never touched.
Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN; neither is printed.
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
TAG = "AB620-"
TABLES = [  # logical name, used from episode
    ("cpr_purchaserequest", 3),
    ("cpr_purchaserequestline", 6),
    ("cpr_approvallog", 7),
    ("cpr_costcentre", 6),
    ("cpr_catalogitem", 8),
]
VARIABLES = ["cpr_FinanceThreshold", "cpr_ThreeQuoteThreshold", "cpr_FinanceApprover"]
STATUS = {726060000: "Draft", 726060001: "Submitted", 726060002: "Manager approval", 726060003: "Finance approval",
          726060004: "Approved", 726060005: "Rejected", 726060006: "Sourcing", 726060007: "Ordered",
          726060008: "Partially received", 726060009: "Received", 726060010: "Closed", 726060011: "Cancelled"}
STAGE = {726060000: "Manager", 726060001: "Finance", 726060002: "IT review"}
OUTCOME = {726060000: "Approved", 726060001: "Rejected", 726060002: "Escalated"}
REQUESTS, LINES, LOGS = "cpr_purchaserequests", "cpr_purchaserequestlines", "cpr_approvallogs"


def label(table: dict, value) -> str:
    try:
        return table.get(int(value), str(value))
    except (TypeError, ValueError):
        return "-"


def count_rows(dv: Dataverse, entity_set: str, key: str) -> int:
    body = dv.get(f"{entity_set}?$select={key}&$count=true&$top=1")
    return int(body.get("@odata.count", len(body.get("value", []))))


def check(dv: Dataverse) -> int:
    pub = dv.first("publishers", f"customizationprefix eq '{PREFIX}'", "publisherid,uniquename,friendlyname")
    print(f"{'OK     ' if pub else 'MISSING'} publisher prefix {PREFIX}: "
          f"{pub['friendlyname'] if pub else 'not found (the solution needs it)'}")
    sol = dv.first("solutions", f"uniquename eq '{SOLUTION}'",
                   "solutionid,uniquename,version,ismanaged,_publisherid_value")
    if sol:
        n = len(dv.all("solutioncomponents", f"_solutionid_value eq {sol['solutionid']}", "solutioncomponentid"))
        same = pub is not None and sol.get("_publisherid_value") == pub.get("publisherid")
        kind = "managed" if sol.get("ismanaged") else "unmanaged"
        print(f"{'OK     ' if same and not sol.get('ismanaged') else 'CHECK  '} solution {SOLUTION}: {kind}, "
              f"version {sol.get('version')}, publisher {'cpr' if same else 'other'}, {n} components")
    else:
        print(f"MISSING solution {SOLUTION}: not found (episode 2 creates it)")
    agent = dv.first("bots", f"name eq '{AGENT}'", "botid,name")
    print(f"{'OK     ' if agent else 'INFO   '} agent {AGENT}: {'present' if agent else 'not created yet'}")
    for logical, episode in TABLES:
        meta = dv.first("EntityDefinitions", f"LogicalName eq '{logical}'",
                        "LogicalName,EntitySetName,PrimaryIdAttribute")
        if not meta:
            print(f"MISSING table {logical:<24} (needed from episode {episode})")
            continue
        rows = count_rows(dv, meta["EntitySetName"], meta["PrimaryIdAttribute"])
        print(f"OK      table {logical:<24} {f'{rows}+' if rows >= 5000 else rows:>6} rows (episode {episode})")
    for name in VARIABLES:
        row = dv.first("environmentvariabledefinitions", f"schemaname eq '{name}'", "schemaname,defaultvalue")
        shown = (row.get("defaultvalue") or "no default") if row else "not found"
        print(f"{'OK     ' if row else 'MISSING'} variable {name}: {shown}")
    return 0 if pub and sol else 1


def sample(dv: Dataverse) -> int:
    """One seed request (not a lab row) in a status a buyer would ask about, for the Preview prompt."""
    for status in (726060007, 726060004, 726060003):
        rows = dv.all(REQUESTS, f"cpr_status eq {status} and startswith(cpr_legacyref,'XL-')",
                      "cpr_requestnumber,cpr_title,cpr_status")
        if rows:
            r = rows[0]
            print(f"SAMPLE  {r['cpr_requestnumber']}  {label(STATUS, r['cpr_status'])}  {r.get('cpr_title', '')}")
            return 0
    print("MISSING no seed request in Ordered, Approved or Finance approval: load the Contoso Procure seed first")
    return 1


def tagged(dv: Dataverse) -> list[dict]:
    return dv.all(REQUESTS, f"startswith(cpr_legacyref,'{TAG}')",
                  "cpr_purchaserequestid,cpr_requestnumber,cpr_title,cpr_status,cpr_legacyref")


def requests(dv: Dataverse) -> int:
    rows = tagged(dv)
    if not rows:
        print(f"INFO    no lab requests yet (cpr_legacyref starting {TAG})")
        return 0
    for r in rows:
        rid = r["cpr_purchaserequestid"]
        lines = dv.all(LINES, f"_cpr_purchaserequestid_value eq {rid}", "cpr_quantity,cpr_unitprice")
        amount = sum(float(x.get("cpr_quantity") or 0) * float(x.get("cpr_unitprice") or 0) for x in lines)
        print(f"REQUEST {r.get('cpr_requestnumber', '?'):<9} {label(STATUS, r.get('cpr_status')):<17} "
              f"EUR {amount:>10,.2f}  {len(lines)} line(s)  {r.get('cpr_title', '')}")
        for log in dv.all(LOGS, f"_cpr_purchaserequestid_value eq {rid}",
                          "cpr_stage,cpr_outcome,cpr_approvername,cpr_comments"):
            print(f"  LOG   {label(STAGE, log.get('cpr_stage')):<9} {label(OUTCOME, log.get('cpr_outcome')):<9} "
                  f"by {log.get('cpr_approvername') or '-'}: {log.get('cpr_comments') or ''}")
    print(f"TOTAL   {len(rows)} lab request(s)")
    return 0


def cleanup(dv: Dataverse, yes: bool) -> int:
    rows = tagged(dv)
    for r in rows:
        rid = r["cpr_purchaserequestid"]
        logs = dv.all(LOGS, f"_cpr_purchaserequestid_value eq {rid}", "cpr_approvallogid")
        lines = dv.all(LINES, f"_cpr_purchaserequestid_value eq {rid}", "cpr_purchaserequestlineid")
        print(f"{'DELETE ' if yes else 'WOULD  '} {r.get('cpr_requestnumber', '?')} "
              f"({len(lines)} line(s), {len(logs)} log(s))")
        if yes:
            for x in logs:
                dv.write("DELETE", f"{LOGS}({x['cpr_approvallogid']})", None, "lab approval log")
            for x in lines:
                dv.write("DELETE", f"{LINES}({x['cpr_purchaserequestlineid']})", None, "lab request line")
            dv.write("DELETE", f"{REQUESTS}({rid})", None, "lab request")
    print(f"{'DELETED' if yes else 'DRY RUN'} {len(rows)} lab request(s) tagged {TAG}"
          f"{'' if yes else ' (run again with --yes to delete)'}")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser(description="AB-620 lab checks")
    ap.add_argument("command", choices=["check", "sample", "requests", "cleanup"])
    ap.add_argument("--yes", action="store_true", help="cleanup only: delete instead of listing")
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"))
    if a.command == "check":
        return check(dv)
    if a.command == "sample":
        return sample(dv)
    if a.command == "requests":
        return requests(dv)
    return cleanup(dv, a.yes)


if __name__ == "__main__":
    sys.exit(main())
