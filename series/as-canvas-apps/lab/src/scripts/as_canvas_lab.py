#!/usr/bin/env python3
"""DEVLADLOG Applied Skills Prep, canvas apps (PL-7001): lab state, practice data and tear-down in your environment.

  python as_canvas_lab.py check                          # read only: catalog, solution, apps, ASC- rows, SKU key
  python as_canvas_lab.py teardown [--dry-run]           # deletes the catalog items whose SKU starts with ASC- only
  python as_canvas_lab.py practice-setup                 # AS-5: creates the table Site visit in your solution, seeds 12 rows
  python as_canvas_lab.py practice-check                 # read only: Site visits rows, ASP Visitor Desk, Morgan Lee
  python as_canvas_lab.py practice-teardown [--dry-run]  # deletes the table Site visit (cpr_sitevisit) only

Never touches the seeded catalog items (their SKUs don't start with ASC-) or any other table. Reads DATAVERSE_URL and
DATAVERSE_ACCESS_TOKEN (az account get-access-token --resource <environment URL>); neither is printed. LAB_SOLUTION is
the unique name of your lab solution (default ContosoLab). Output holds counts, names, SKUs and fictional values only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse  # noqa: E402

SOLUTION = os.environ.get("LAB_SOLUTION", "ContosoLab")
APP, DRILL_APP, PRACTICE_APP = "ASC Catalog Manager", "ASC Drill Phone", "ASP Visitor Desk"
PREFIX = "ASC-"
KEY = "cpr_catalogitem_sku"
TABLE, ENTITY_SET = "cpr_sitevisit", "cpr_sitevisits"
PURPOSES = {726060000: "Meeting", 726060001: "Delivery", 726060002: "Maintenance", 726060003: "Interview"}


# ---------------------------------------------------------------------------------------------- transport
def header_transport(base_url: str, token: str, solution: str):
    """Like dvlite.http_transport, plus MSCRM.SolutionUniqueName on metadata writes (the new table and its columns
    become components of the lab solution) and Consistency: Strong on metadata reads (fresh after a change)."""
    def send(method, path, body):
        url = base_url.rstrip("/") + "/api/data/v9.2/" + path.lstrip("/")
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json",
                   "Content-Type": "application/json", "OData-Version": "4.0", "OData-MaxVersion": "4.0"}
        if path.startswith("EntityDefinitions"):
            headers["Consistency"] = "Strong"
            if method in ("POST", "PUT"):
                headers["MSCRM.SolutionUniqueName"] = solution
        else:
            headers["Prefer"] = "return=representation"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req) as r:
                raw = r.read()
                return r.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read()
            return e.code, json.loads(raw) if raw else None
    return send


def from_environment():
    base, token = os.environ.get("DATAVERSE_URL"), os.environ.get("DATAVERSE_ACCESS_TOKEN")
    if not base or not token:
        raise SystemExit("set DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN first (see the README)")
    return header_transport(base, token, SOLUTION)


# ---------------------------------------------------------------------------------------------- catalog (AS-2..4)
def app_present(dv: Dataverse, name: str) -> bool:
    return dv.first("canvasapps", f"displayname eq '{name}'", "canvasappid") is not None


def key_status(dv: Dataverse) -> str:
    try:
        keys = dv.get(f"EntityDefinitions(LogicalName='cpr_catalogitem')/Keys?$select=LogicalName,EntityKeyIndexStatus")
    except RuntimeError:
        return "unknown"
    for k in (keys or {}).get("value", []):
        if k.get("LogicalName") == KEY:
            return str(k.get("EntityKeyIndexStatus"))
    return "missing"


def check(dv: Dataverse) -> int:
    active = len(dv.all("cpr_catalogitems", "cpr_active eq true", "cpr_catalogitemid"))
    solution = dv.first("solutions", f"uniquename eq '{SOLUTION}'", "solutionid")
    ours = dv.all("cpr_catalogitems", f"startswith(cpr_sku,'{PREFIX}')", "cpr_catalogitemid,cpr_sku,cpr_name,cpr_active,cpr_unitprice")
    print(f"{'OK     ' if active else 'MISSING'} active catalog items: {active}")
    print(f"{'OK     ' if solution else 'MISSING'} solution {SOLUTION}")
    for name in (APP, DRILL_APP):
        print(f"INFO    canvas app {name}: {'present' if app_present(dv, name) else 'not created yet'}")
    print(f"INFO    {PREFIX} catalog items: {len(ours)}")
    for r in sorted(ours, key=lambda r: r["cpr_sku"]):
        price = r.get("cpr_unitprice")
        print(f"        {r['cpr_sku']:<10} {'active  ' if r.get('cpr_active') else 'inactive'} "
              f"{'' if price is None else f'{float(price):.2f}':>8}  {r['cpr_name']}")
    status = key_status(dv)
    print(f"{'OK     ' if status == 'Active' else 'WARN   '} alternate key Catalog item SKU: {status}")
    return 0 if active and solution else 1


def teardown(dv: Dataverse) -> int:
    for r in dv.all("cpr_catalogitems", f"startswith(cpr_sku,'{PREFIX}')", "cpr_catalogitemid,cpr_sku"):
        if not r["cpr_sku"].startswith(PREFIX):          # belt and braces: the filter already guarantees it
            continue
        dv.write("DELETE", f"cpr_catalogitems({r['cpr_catalogitemid']})", None, f"catalog item {r['cpr_sku']}")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}; apps are deleted in the maker portal")
    return 0


# ---------------------------------------------------------------------------------------------- practice (AS-5)
def label(text: str) -> dict:
    return {"@odata.type": "Microsoft.Dynamics.CRM.Label",
            "LocalizedLabels": [{"@odata.type": "Microsoft.Dynamics.CRM.LocalizedLabel", "Label": text, "LanguageCode": 1033}]}


def required(flag: bool) -> dict:
    return {"Value": "ApplicationRequired" if flag else "None", "CanBeChanged": True,
            "ManagedPropertyLogicalName": "canmodifyrequirementlevelsettings"}


def text_column(schema: str, display: str, length: int, req: bool = False, primary: bool = False) -> dict:
    col = {"@odata.type": "Microsoft.Dynamics.CRM.StringAttributeMetadata", "SchemaName": schema,
           "DisplayName": label(display), "Description": label(display), "RequiredLevel": required(req),
           "MaxLength": length, "FormatName": {"Value": "Text"}}
    if primary:
        col["IsPrimaryName"] = True
    return col


def yes_no(schema: str, display: str) -> dict:
    return {"@odata.type": "Microsoft.Dynamics.CRM.BooleanAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(display), "Description": label(display), "RequiredLevel": required(False),
            "DefaultValue": False,
            "OptionSet": {"@odata.type": "Microsoft.Dynamics.CRM.BooleanOptionSetMetadata",
                          "TrueOption": {"Value": 1, "Label": label("Yes")},
                          "FalseOption": {"Value": 0, "Label": label("No")}}}


def columns() -> list[dict]:
    return [
        text_column("cpr_Company", "Company", 100),
        text_column("cpr_Host", "Host", 100),
        {"@odata.type": "Microsoft.Dynamics.CRM.DateTimeAttributeMetadata", "SchemaName": "cpr_VisitDate",
         "DisplayName": label("Visit date"), "Description": label("Visit date"), "RequiredLevel": required(True),
         "Format": "DateOnly", "DateTimeBehavior": {"Value": "DateOnly"}},
        {"@odata.type": "Microsoft.Dynamics.CRM.PicklistAttributeMetadata", "SchemaName": "cpr_Purpose",
         "DisplayName": label("Purpose"), "Description": label("Purpose"), "RequiredLevel": required(False),
         "OptionSet": {"@odata.type": "Microsoft.Dynamics.CRM.OptionSetMetadata", "IsGlobal": False,
                       "OptionSetType": "Picklist",
                       "Options": [{"Value": v, "Label": label(n)} for v, n in PURPOSES.items()]}},
        text_column("cpr_BadgeNumber", "Badge number", 10),
        yes_no("cpr_EscortRequired", "Escort required"),
        yes_no("cpr_ParkingNeeded", "Parking needed"),
        {"@odata.type": "Microsoft.Dynamics.CRM.MemoAttributeMetadata", "SchemaName": "cpr_Notes",
         "DisplayName": label("Notes"), "Description": label("Notes"), "RequiredLevel": required(False),
         "MaxLength": 2000, "Format": "TextArea"},
    ]


def table() -> dict:
    return {"@odata.type": "Microsoft.Dynamics.CRM.EntityMetadata", "SchemaName": "cpr_SiteVisit",
            "DisplayName": label("Site visit"), "DisplayCollectionName": label("Site visits"),
            "Description": label("Practice table for DEVLADLOG Applied Skills Prep episode 5 (fictional visits)."),
            "OwnershipType": "OrganizationOwned", "IsActivity": False, "HasActivities": False, "HasNotes": False,
            "PrimaryNameAttribute": "cpr_name",
            "Attributes": [text_column("cpr_Name", "Visitor name", 100, req=True, primary=True)]}


VISITORS = ["Ari Novak", "Dana Brooks", "Kim Laurent", "Noor Haddad", "Elena Petrova", "Tomás Ribeiro", "Mei Lin",
            "Owen Carter", "Priya Nair", "Lucas Martin", "Hana Sato", "Jonas Berg"]
COMPANIES = ["Fabrikam", "Northwind Traders", "Adventure Works", "Tailspin Toys", "Wide World Importers", "Litware",
             "Proseware", "Woodgrove Bank", "Fourth Coffee"]
HOSTS = ["Facilities desk", "Procurement team", "IT service desk", "People team", "Finance office", "Building services"]
OFFSETS = [-12, -6, -2, 1, 2, 3, 5, 7, 9, 12, 15, 19]   # 3 past visits, 9 upcoming (days from the setup day)


def seed_rows(today: dt.date) -> list[dict]:
    rows = []
    for i, (name, off) in enumerate(zip(VISITORS, OFFSETS)):
        purpose = list(PURPOSES)[i % 4]
        rows.append({"cpr_name": name, "cpr_company": COMPANIES[i % len(COMPANIES)], "cpr_host": HOSTS[i % len(HOSTS)],
                     "cpr_visitdate": (today + dt.timedelta(days=off)).isoformat(), "cpr_purpose": purpose,
                     "cpr_badgenumber": f"V-{1001 + i}", "cpr_escortrequired": i % 3 == 0,
                     "cpr_parkingneeded": i % 2 == 1,
                     "cpr_notes": f"Fictional practice visit {i + 1}: {PURPOSES[purpose].lower()} at reception, Building 2."})
    return rows


def table_exists(dv: Dataverse) -> bool:
    found = dv.get("EntityDefinitions?$select=LogicalName&$filter=" + quote(f"LogicalName eq '{TABLE}'", safe="='(),"))
    return bool((found or {}).get("value"))


def practice_setup(dv: Dataverse, today: dt.date, wait=time.sleep) -> int:
    if table_exists(dv):
        print(f"OK      table Site visit ({TABLE}) exists")
    else:
        dv.write("POST", "EntityDefinitions", table(), f"table {TABLE} in solution {SOLUTION}")
        for col in columns():
            dv.write("POST", f"EntityDefinitions(LogicalName='{TABLE}')/Attributes", col, f"column {col['SchemaName'].lower()}")
        print(f"DONE    table Site visit ({TABLE}) with {len(columns()) + 1} columns, in solution {SOLUTION}")
    if dv.dry_run:
        print("WOULD   seed 12 rows")
        return 0
    for attempt in range(12):                       # a new table can take a moment before its rows are writable
        try:
            existing = dv.all(ENTITY_SET, "cpr_name ne null", "cpr_sitevisitid")
            break
        except RuntimeError:
            wait(10)
    else:
        raise SystemExit("the new table is not readable yet: run practice-setup again in a minute")
    if existing:
        print(f"OK      {len(existing)} rows already present: nothing seeded")
        return 0
    for row in seed_rows(today):
        dv.write("POST", ENTITY_SET, row, f"visit {row['cpr_badgenumber']}")
    print("DONE    12 fictional visits seeded (3 past, 9 upcoming)")
    return 0


def practice_check(dv: Dataverse, today: dt.date) -> int:
    if not table_exists(dv):
        print(f"MISSING table Site visit ({TABLE}): run practice-setup")
        return 1
    rows = dv.all(ENTITY_SET, "cpr_name ne null",
                  "cpr_name,cpr_company,cpr_host,cpr_visitdate,cpr_purpose,cpr_badgenumber,cpr_escortrequired,cpr_parkingneeded")
    past = sum(1 for r in rows if str(r.get("cpr_visitdate", ""))[:10] < today.isoformat())
    print(f"OK      table Site visit: {len(rows)} rows ({past} past, {len(rows) - past} upcoming)")
    print(f"INFO    canvas app {PRACTICE_APP}: {'present' if app_present(dv, PRACTICE_APP) else 'not created yet'}")
    morgan = [r for r in rows if r.get("cpr_name") == "Morgan Lee"]
    if not morgan:
        print("INFO    Morgan Lee visit: none")
        return 0
    m = morgan[0]
    day = dt.date.fromisoformat(str(m.get("cpr_visitdate"))[:10])
    yn = lambda v: "Yes" if v else "No"
    print(f"OK      Morgan Lee visit: {m.get('cpr_company')} / {m.get('cpr_host')} / {day.isoformat()} ({day:%A}) / "
          f"{PURPOSES.get(m.get('cpr_purpose'), '?')} / {m.get('cpr_badgenumber')} / escort {yn(m.get('cpr_escortrequired'))} "
          f"/ parking {yn(m.get('cpr_parkingneeded'))}")
    return 0


def practice_teardown(dv: Dataverse) -> int:
    if table_exists(dv):
        dv.write("DELETE", f"EntityDefinitions(LogicalName='{TABLE}')", None, f"table {TABLE} and its rows")
    for line in dv.log:
        print(("WOULD   " if dv.dry_run else "DONE    ") + line)
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}; delete {PRACTICE_APP} in the maker portal")
    return 0


def main(argv=None, transport=None, today: dt.date | None = None, wait=time.sleep) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "teardown", "practice-setup", "practice-check", "practice-teardown"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment(), dry_run=a.dry_run)
    today = today or dt.date.today()
    return {"check": lambda: check(dv), "teardown": lambda: teardown(dv),
            "practice-setup": lambda: practice_setup(dv, today, wait),
            "practice-check": lambda: practice_check(dv, today),
            "practice-teardown": lambda: practice_teardown(dv)}[a.command]()


if __name__ == "__main__":
    sys.exit(main())
