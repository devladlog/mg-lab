#!/usr/bin/env python3
"""AB-400 Exam Prep #2 lab helper, for your development environment with the Contoso Procure model.

  python ab400_02_lab.py check                  # read only: what the episode builds, and whether it exists yet
  python ab400_02_lab.py ensure-demo-row        # the purchase request that the row-sharing task opens
  python ab400_02_lab.py probe-rule             # a sole-source request with no justification, straight to the Web API
  python ab400_02_lab.py teardown [--dry-run]   # deletes only the rows this episode wrote (titles starting AB400-02)

Prints names, counts and HTTP status codes only. Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN; neither is printed.
The business rule, the business unit, the team, the role and the elastic table are built and removed in the portals
(see the episode README); this script only reports on them.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

TAG = "AB400-02"
DEMO_TITLE = f"{TAG} Budget check demo"
PROBE_TITLE = f"{TAG} rule probe"
RULE = "AB400 Sole source needs justification"
BU, TEAM, ROLE = "Contoso Finance", "Budget Approvers", "AB400 Budget Analyst"
SOLUTION = "AB400Lab"
ELASTIC = "cpr_budgetevent"


def table_type(dv: Dataverse, logical_name: str) -> str | None:
    status, body = dv.send("GET", f"EntityDefinitions(LogicalName='{logical_name}')?$select=LogicalName,TableType", None)
    return body.get("TableType") if status < 400 and body else None


def team_members(dv: Dataverse, team: dict | None) -> list[str]:
    if not team:
        return []
    rows = dv.get(f"teams({team['teamid']})/teammembership_association?$select=fullname").get("value", [])
    return sorted(r["fullname"] for r in rows)


def state(dv: Dataverse) -> dict:
    team = dv.first("teams", f"name eq '{TEAM}'", "teamid,name,teamtype")
    return {
        "solution": dv.first("solutions", f"uniquename eq '{SOLUTION}'", "solutionid"),
        "rule": dv.first("workflows", f"category eq 2 and name eq '{quote_odata(RULE)}'", "workflowid,statecode"),
        "elastic": table_type(dv, ELASTIC),
        "bu": dv.first("businessunits", f"name eq '{BU}'", "businessunitid"),
        "team": team,
        "members": team_members(dv, team),
        "roles": len(dv.all("roles", f"name eq '{ROLE}'", "roleid")),
        "ours": dv.all("cpr_purchaserequests", f"startswith(cpr_title,'{TAG}')", "cpr_purchaserequestid,cpr_title"),
    }


def check(dv: Dataverse) -> int:
    s = state(dv)
    line = lambda ok, text: print(f"{'OK     ' if ok else 'INFO   '} {text}")
    line(s["solution"], f"solution {SOLUTION}: {'present' if s['solution'] else 'not created yet'}")
    rule = s["rule"]
    line(rule and rule.get("statecode") == 1,
         f"business rule '{RULE}': {'not created yet' if not rule else ('activated' if rule.get('statecode') == 1 else 'draft')}")
    line(s["elastic"] == "Elastic", f"table {ELASTIC}: {s['elastic'] or 'not created yet'}")
    line(s["bu"], f"business unit {BU}: {'present' if s['bu'] else 'not created yet'}")
    line(s["team"], f"team {TEAM}: {'present' if s['team'] else 'not created yet'}"
                    + (f", members: {', '.join(s['members']) or 'none'}" if s["team"] else ""))
    line(s["roles"] > 0, f"security role {ROLE}: {'present' if s['roles'] else 'not created yet'}")
    print(f"INFO    {TAG} purchase requests: {len(s['ours'])}")
    for row in sorted(s["ours"], key=lambda r: r["cpr_title"]):
        print(f"        {row['cpr_title']}")
    return 0


def ensure_demo_row(dv: Dataverse) -> int:
    if dv.first("cpr_purchaserequests", f"cpr_title eq '{DEMO_TITLE}'", "cpr_purchaserequestid"):
        print(f"OK      '{DEMO_TITLE}' already exists")
        return 0
    body = {"cpr_title": DEMO_TITLE, "cpr_justification": "Fictional demo row for the AB-400 security take.",
            "cpr_requestedby": "Contoso Facilities Group (demo)"}
    centre = dv.first("cpr_costcentres", "statecode eq 0", "cpr_costcentreid")
    if centre:
        body["cpr_CostCentreId@odata.bind"] = f"/cpr_costcentres({centre['cpr_costcentreid']})"
    dv.write("POST", "cpr_purchaserequests", body, f"purchase request '{DEMO_TITLE}'")
    print(f"{'WOULD  ' if dv.dry_run else 'DONE   '} created '{DEMO_TITLE}'")
    return 0


def probe_rule(dv: Dataverse) -> int:
    """Post the request the business rule must refuse. Expect a 4xx and the rule's own message; nothing is created."""
    print(f"POST purchase request: title '{PROBE_TITLE}', sole source = yes, justification = (empty)")
    status, body = dv.send("POST", "cpr_purchaserequests", {"cpr_title": PROBE_TITLE, "cpr_solesource": True})
    if status >= 400:
        message = ((body or {}).get("error") or {}).get("message", "(no message)")
        print(f"HTTP {status}: {message}")
        print("nothing was created: the rule ran on the server (scope Entity)")
        return 0
    created = (body or {}).get("cpr_purchaserequestid")
    print(f"HTTP {status}: the row was created, so the rule did not run on the server (check its scope and that it is activated)")
    if created:
        dv.write("DELETE", f"cpr_purchaserequests({created})", None, "the probe row")
        print("the probe row was deleted again")
    return 1


def teardown(dv: Dataverse) -> int:
    for row in state(dv)["ours"]:
        if not row["cpr_title"].startswith(TAG):          # belt and braces: the filter already guarantees it
            continue
        dv.write("DELETE", f"cpr_purchaserequests({row['cpr_purchaserequestid']})", None, f"purchase request '{row['cpr_title']}'")
    for entry in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + entry.split("  # ")[-1])
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}; "
          "the business rule, Alex's team membership and the prompt are removed in the portals (see the README)")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "ensure-demo-row", "probe-rule", "teardown"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    return {"check": check, "ensure-demo-row": ensure_demo_row, "probe-rule": probe_rule, "teardown": teardown}[a.command](dv)


if __name__ == "__main__":
    sys.exit(main())
