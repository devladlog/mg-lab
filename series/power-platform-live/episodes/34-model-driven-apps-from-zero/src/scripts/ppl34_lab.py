#!/usr/bin/env python3
"""PPL-34 lab helper for your development environment. Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (az account
get-access-token --resource <environment URL>), and LAB_SOLUTION, the unique name of your lab solution (default
ContosoLab); the URL and the token are never printed. Standard library only (Python 3.10).

  python ppl34_lab.py check                      # read only: solution, the two tables, their choice options, row counts
  python ppl34_lab.py seed [--dry-run]           # 5 facilities and 30 maintenance jobs from src/model/seed.json
  python ppl34_lab.py probe-rule                 # an urgent job without a due date, sent through the Web API
  python ppl34_lab.py access [--role NAME]       # what the security role grants on the two tables, and the app's roles
  python ppl34_lab.py teardown [--dry-run]       # deletes only the seeded rows (tables, app, role: maker portal / admin)

Choice option values, the entity set name and the lookup's navigation property are read from the table definitions,
never hard-coded: the designer generates them when you create the tables.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

JOB, FAC = "cpr_maintenancejob", "cpr_facility"
APP, ROLE = "Contoso Facilities Desk", "Facilities Technician"
SEED = Path(__file__).resolve().parents[1] / "model" / "seed.json"
PRIVS = ("Create", "Read", "Write", "Delete", "Append", "AppendTo", "Assign", "Share")
RULE_MESSAGE = "An urgent job needs a due date."
SOLUTION = os.environ.get("LAB_SOLUTION", "ContosoLab")


def load_seed(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def entity_set(dv: Dataverse, table: str) -> str:
    return dv.get(f"EntityDefinitions(LogicalName='{table}')?$select=EntitySetName")["EntitySetName"]


def options(dv: Dataverse, table: str, column: str) -> dict[str, int]:
    body = dv.get(f"EntityDefinitions(LogicalName='{table}')/Attributes(LogicalName='{column}')"
                  "/Microsoft.Dynamics.CRM.PicklistAttributeMetadata?$select=LogicalName&$expand=OptionSet($select=Options)")
    return {o["Label"]["UserLocalizedLabel"]["Label"]: o["Value"] for o in body["OptionSet"]["Options"]}


def lookup_nav(dv: Dataverse) -> str:
    rows = dv.get(f"EntityDefinitions(LogicalName='{JOB}')/ManyToOneRelationships"
                  "?$select=ReferencingAttribute,ReferencingEntityNavigationPropertyName"
                  f"&$filter=ReferencingAttribute%20eq%20'{FAC}'")["value"]
    if len(rows) != 1:
        raise SystemExit(f"expected one lookup {FAC} on {JOB}, found {len(rows)}")
    return rows[0]["ReferencingEntityNavigationPropertyName"]


def job_body(job: dict, today: dt.date, prio: dict[str, int], status: dict[str, int], nav: str, fac_set: str,
             fac_id: str) -> dict:
    body = {
        "cpr_name": job["title"],
        "cpr_priority": prio[job["priority"]],
        "cpr_jobstatus": status[job["status"]],
        "cpr_duedate": (today + dt.timedelta(days=job["due_in_days"])).isoformat(),
        "cpr_estimatedhours": job["hours"],
        "cpr_contractorneeded": "contractor" in job,
        f"{nav}@odata.bind": f"/{fac_set}({fac_id})",
    }
    if "contractor" in job:
        body["cpr_contractor"] = job["contractor"]
    return body


def check(dv: Dataverse) -> int:
    ok = True
    sol = dv.first("solutions", f"uniquename eq '{SOLUTION}'", "solutionid")
    print(f"{'OK     ' if sol else 'MISSING'} solution {SOLUTION}")
    ok &= bool(sol)
    for table in (FAC, JOB):
        try:
            es = entity_set(dv, table)
            n = len(dv.get(f"{es}?$select={table}id").get("value", []))
            print(f"OK      table {table} ({es}): {n} rows")
        except RuntimeError:
            print(f"INFO    table {table}: not created yet")
            ok = False
    if ok:
        for col in ("cpr_priority", "cpr_jobstatus"):
            print(f"OK      {col}: {', '.join(options(dv, JOB, col))}")
        print(f"OK      lookup {FAC}: navigation property read from the definition")
    app = dv.first("appmodules", f"name eq '{quote_odata(APP)}'", "appmoduleid,name")
    role = dv.first("roles", f"name eq '{quote_odata(ROLE)}'", "roleid,name")
    print(f"INFO    app {APP}: {'present' if app else 'not created yet'}")
    print(f"INFO    role {ROLE}: {'present' if role else 'not created yet'}")
    return 0 if sol else 1


def seed(dv: Dataverse, data: dict, today: dt.date) -> int:
    fac_set, job_set = entity_set(dv, FAC), entity_set(dv, JOB)
    prio, status, nav = options(dv, JOB, "cpr_priority"), options(dv, JOB, "cpr_jobstatus"), lookup_nav(dv)
    missing = {j["priority"] for j in data["jobs"]} - set(prio) | {j["status"] for j in data["jobs"]} - set(status)
    if missing:
        raise SystemExit(f"choice labels missing in the tenant: {sorted(missing)}")
    ids: dict[str, str] = {}
    for f in data["facilities"]:
        found = dv.first(fac_set, f"cpr_name eq '{quote_odata(f['name'])}'", "cpr_facilityid")
        if found:
            ids[f["name"]] = found["cpr_facilityid"]
            continue
        resp = dv.write("POST", fac_set, {"cpr_name": f["name"], "cpr_city": f["city"], "cpr_floors": f["floors"]},
                        f"facility {f['name']}")
        ids[f["name"]] = resp.get("cpr_facilityid", "00000000-0000-0000-0000-000000000000")
    created = 0
    for j in data["jobs"]:
        if dv.first(job_set, f"cpr_name eq '{quote_odata(j['title'])}'", "cpr_maintenancejobid"):
            continue
        dv.write("POST", job_set, job_body(j, today, prio, status, nav, fac_set, ids[j["facility"]]), f"job {j['title']}")
        created += 1
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(data['facilities'])} facilities, {created} new jobs{' planned (dry run)' if dv.dry_run else ''}")
    return 0


def probe_rule(dv: Dataverse, today: dt.date) -> int:
    """Create an urgent job with no due date through the Web API. A table-scope rule answers with its error message."""
    job_set, prio = entity_set(dv, JOB), options(dv, JOB, "cpr_priority")
    body = {"cpr_name": "Probe: urgent without a due date", "cpr_priority": prio["Urgent"]}
    print(f"POST {job_set}  priority Urgent, no due date")
    code, resp = dv.send("POST", job_set, body)
    if code >= 400:
        msg = (resp or {}).get("error", {}).get("message", "")
        print(f"HTTP {code}: {msg}")
        print("OK      the server refused the row" if RULE_MESSAGE in msg else "CHECK   refused, but not by the rule")
        return 0 if RULE_MESSAGE in msg else 1
    rid = (resp or {}).get("cpr_maintenancejobid")
    print(f"HTTP {code}: created. The rule did not run on the server (scope not Entity, or not activated)")
    if rid:
        dv.send("DELETE", f"{job_set}({rid})", None)
        print("CLEANED the probe row")
    return 1


def privilege_names(dv: Dataverse, role_id: str) -> set[str]:
    rows = dv.get(f"roles({role_id})/roleprivileges_association?$select=name").get("value", [])
    return {r["name"] for r in rows}


def access_report(names: set[str], tables=(JOB, FAC)) -> list[str]:
    low = {n.lower() for n in names}   # Dataverse returns e.g. prvReadcpr_Maintenancejob: compare without case
    out = []
    for t in tables:
        held = [p for p in PRIVS if f"prv{p}{t}".lower() in low]
        out.append(f"{'OK     ' if 'Read' in held else 'NO READ'} {t}: {', '.join(held) if held else 'no privileges'}")
    return out


def access(dv: Dataverse, role_name: str) -> int:
    role = dv.first("roles", f"name eq '{quote_odata(role_name)}'", "roleid,name")
    if not role:
        print(f"MISSING role {role_name}")
        return 1
    names = privilege_names(dv, role["roleid"])
    print(f"role {role_name}: {len(names)} privileges")
    print(f"{'OK     ' if 'prvreadappmodule' in {n.lower() for n in names} else 'MISSING'} App Opener basics (read model-driven app)")
    lines = access_report(names)
    print("\n".join(lines))
    app = dv.first("appmodules", f"name eq '{quote_odata(APP)}'", "appmoduleid,name")
    if app:
        roles = dv.get(f"appmodules({app['appmoduleid']})/appmoduleroles_association?$select=name").get("value", [])
        shared = role_name in {r["name"] for r in roles}
        print(f"{'OK     ' if shared else 'MISSING'} app {APP} shared with {role_name}")
    return 0 if all(not ln.startswith("NO READ") for ln in lines) else 1


def teardown(dv: Dataverse, data: dict) -> int:
    fac_set, job_set = entity_set(dv, FAC), entity_set(dv, JOB)
    for j in data["jobs"]:
        row = dv.first(job_set, f"cpr_name eq '{quote_odata(j['title'])}'", "cpr_maintenancejobid")
        if row:
            dv.write("DELETE", f"{job_set}({row['cpr_maintenancejobid']})", None, f"job {j['title']}")
    for f in data["facilities"]:
        row = dv.first(fac_set, f"cpr_name eq '{quote_odata(f['name'])}'", "cpr_facilityid")
        if row:
            dv.write("DELETE", f"{fac_set}({row['cpr_facilityid']})", None, f"facility {f['name']}")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}; the tables, the app and the role are "
          "removed in the maker portal and the admin center (demo steps)")
    return 0


def main(argv=None, transport=None, today: dt.date | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "seed", "probe-rule", "access", "teardown"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--role", default=ROLE)
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    today = today or dt.date.today()
    if a.command == "check":
        return check(dv)
    if a.command == "seed":
        return seed(dv, load_seed(), today)
    if a.command == "probe-rule":
        return probe_rule(dv, today)
    if a.command == "access":
        return access(dv, a.role)
    return teardown(dv, load_seed())


if __name__ == "__main__":
    sys.exit(main())
