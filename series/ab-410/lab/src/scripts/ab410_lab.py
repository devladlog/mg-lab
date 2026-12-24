#!/usr/bin/env python3
"""AB-410 Exam Prep lab data for your own environment, run as a user with the System Administrator role.

  python ab410_lab.py check [--episode N]        # read only: solution, tables, row counts
  python ab410_lab.py seed [--dry-run]           # idempotent: fictional Contoso, Fabrikam and Northwind rows
  python ab410_lab.py teardown --confirm AB410 [--dry-run]   # end of the series only: deletes the seeded rows
  python ab410_lab.py touch --name "<application>" [--dry-run]  # AB410-08 fallback: re-send the stage unchanged

The tables are built step by step in episode 3 (solution AB410 Lab; LAB_PREFIX is your publisher's prefix, default
cpr). The script never creates
schema; it discovers entity set names, primary name columns, choice values (by label), lookup navigation properties
and the N:N relationship from the table definitions, so a display name typed slightly differently is reported by
`check` instead of breaking the seed. Standard rows it writes (Account, Contact) carry the description
"AB410 lab seed"; teardown deletes those and every row of the four AB410 tables, nothing else.
Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (neither is printed), and optionally LAB_PREFIX and LAB_SOLUTION.
Prints names and counts only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

TAG = "AB410 lab seed"
PREFIX = os.environ.get("LAB_PREFIX") or "cpr"          # your publisher's prefix
SOLUTION = os.environ.get("LAB_SOLUTION") or "AB410Lab"  # the unique name of your lab solution
APP = f"{PREFIX}_supplierapplication"
DOC = f"{PREFIX}_supplierdocument"
POL = f"{PREFIX}_supplierpolicy"
CAT = f"{PREFIX}_suppliercategory"
TABLES = [APP, DOC, POL, CAT]
# Columns created in episode 3 (logical names follow from the display names typed there).
COL = {
    "contact": f"{PREFIX}_contact", "stage": f"{PREFIX}_stage", "risk": f"{PREFIX}_risklevel", "country": f"{PREFIX}_country",
    "spend": f"{PREFIX}_estimatedannualspend", "description": f"{PREFIX}_description", "registration": f"{PREFIX}_registrationnumber",
    "submitted": f"{PREFIX}_submittedon", "bank": f"{PREFIX}_bankaccountnumber",
    "doctype": f"{PREFIX}_documenttype", "expiry": f"{PREFIX}_expirydate", "received": f"{PREFIX}_received", "application": f"{PREFIX}_application",
    "policytext": f"{PREFIX}_policytext", "policyrisk": f"{PREFIX}_appliestorisklevel",
}
STAGES = ["Submitted", "Document check", "Risk review", "Approved", "Rejected"]
RISKS = ["Low", "Medium", "High"]
DOCTYPES = ["Certificate of insurance", "Tax certificate", "Bank letter", "ISO certificate", "Signed NDA"]
CATEGORIES = ["Cleaning", "Catering", "IT services", "Logistics", "Office supplies", "Security", "Maintenance",
              "Professional services"]
SECTORS = ["Cleaning", "Catering", "IT Services", "Logistics", "Office Supply", "Security", "Maintenance",
           "Consulting", "Print", "Couriers", "Furniture", "Energy", "Translation", "Landscaping", "Waste"]
REGIONS = ["North", "South", "East", "West"]
COUNTRIES = ["Portugal", "Spain", "France", "Germany", "Netherlands", "Ireland", "Italy", "Poland"]
FIRST = ["Ana", "Ben", "Chloe", "Daniel", "Eva", "Filipe", "Grace", "Hugo", "Ines", "Jonas"]
LAST = ["Marsh", "Quill", "Thorne", "Vale", "Rook", "Lark", "Fenn", "Brook", "Hale", "Wren"]
BASE_DAY = dt.date(2026, 11, 2)


def plan() -> dict:
    """The fictional data set: deterministic, the same on every run."""
    accounts = [f"{brand} {sector} Group" for brand in ("Fabrikam", "Northwind")
                for sector in ("Facilities", "Logistics", "Services", "Supplies", "Technology")]
    contacts = [{"firstname": FIRST[i % 10], "lastname": LAST[(i * 3 + i // 10) % 10], "account": accounts[i % 10]}
                for i in range(20)]
    apps = []
    for i in range(60):
        brand = "Fabrikam" if i % 2 == 0 else "Northwind"
        name = f"{brand} {SECTORS[i % 15]} {REGIONS[(i // 15) % 4]}"
        apps.append({
            "name": name, "contact": i % 20, "stage": STAGES[(i * 7) % 5], "risk": RISKS[(i * 5) % 3],
            "country": COUNTRIES[i % 8], "spend": 5000 + (i * 7919) % 245000,
            "description": f"{name} offers {SECTORS[i % 15].lower()} for Contoso Facilities Group sites in "
                           f"{COUNTRIES[i % 8]}. Met at the {['spring', 'autumn'][i % 2]} trade fair.",
            "registration": f"REG-{100000 + i * 37}", "submitted": (BASE_DAY + dt.timedelta(days=i % 45)).isoformat(),
            "bank": f"PT50 0000 0000 {10000000 + i * 4111:08d}", "categories": [CATEGORIES[i % 8], CATEGORIES[(i + 3) % 8]],
        })
    docs = []
    for i, a in enumerate(apps):
        for j in range(2 + (i % 2) + (1 if i % 5 == 0 else 0)):      # 2 to 4 documents, 150 in all
            if len(docs) == 150:
                break
            dtype = DOCTYPES[(i + j) % 5]
            docs.append({"name": f"{a['name']} - {dtype}", "type": dtype, "app": i, "received": (i + j) % 3 != 0,
                         "expiry": (BASE_DAY + dt.timedelta(days=20 + ((i * 11 + j * 29) % 400))).isoformat()})
    policies = [{"name": f"Supplier policy {n:02d}", "risk": RISKS[n % 3],
                 "text": f"Policy {n:02d}: suppliers with {RISKS[n % 3].lower()} risk and spend above "
                         f"{(n + 1) * 10000} EUR need {DOCTYPES[n % 5].lower()} before approval."} for n in range(1, 13)]
    return {"accounts": accounts, "contacts": contacts, "apps": apps, "docs": docs, "policies": policies,
            "categories": CATEGORIES}


class Meta:
    """Table definitions, read once."""

    def __init__(self, dv: Dataverse):
        self.dv, self.cache = dv, {}

    def table(self, logical: str) -> dict | None:
        if logical not in self.cache:
            try:
                self.cache[logical] = self.dv.get(
                    f"EntityDefinitions(LogicalName='{logical}')?$select=EntitySetName,PrimaryNameAttribute,PrimaryIdAttribute")
            except RuntimeError:
                self.cache[logical] = None
        return self.cache[logical]

    def options(self, table: str, column: str) -> dict:
        body = self.dv.get(f"EntityDefinitions(LogicalName='{table}')/Attributes(LogicalName='{column}')/"
                           "Microsoft.Dynamics.CRM.PicklistAttributeMetadata?$select=LogicalName"
                           "&$expand=OptionSet($select=Options),GlobalOptionSet($select=Options)")
        sets = [body.get("OptionSet") or {}, body.get("GlobalOptionSet") or {}]
        return {o["Label"]["UserLocalizedLabel"]["Label"]: o["Value"] for s in sets for o in s.get("Options", [])}

    def lookup(self, table: str, column: str, target: str) -> str:
        """Navigation property of the lookup from table to target: the expected column if it exists, else the only
        lookup to target (the data workspace names a dragged lookup after the target table)."""
        rels = self.dv.get(f"EntityDefinitions(LogicalName='{table}')/ManyToOneRelationships?$select="
                           "ReferencingAttribute,ReferencedEntity,ReferencingEntityNavigationPropertyName").get("value", [])
        hits = [r for r in rels if r.get("ReferencedEntity") == target]
        named = [r for r in hits if r["ReferencingAttribute"] == column]
        if not (named or len(hits) == 1):
            raise SystemExit(f"no single lookup from {table} to {target}: check the relationship built in episode 3")
        return (named or hits)[0]["ReferencingEntityNavigationPropertyName"]

    def many_to_many(self, table: str, other: str) -> str | None:
        rels = self.dv.get(f"EntityDefinitions(LogicalName='{table}')/ManyToManyRelationships"
                           "?$select=SchemaName,Entity1LogicalName,Entity2LogicalName").get("value", [])
        hit = [r for r in rels if {r["Entity1LogicalName"], r["Entity2LogicalName"]} == {table, other}]
        return hit[0]["SchemaName"] if hit else None


def rows(dv: Dataverse, meta: Meta, logical: str) -> list[dict]:
    t = meta.table(logical)
    return dv.get(f"{t['EntitySetName']}?$select={t['PrimaryIdAttribute']},{t['PrimaryNameAttribute']}").get("value", [])


def check(dv: Dataverse, episode: int) -> int:
    meta = Meta(dv)
    sol = dv.first("solutions", f"uniquename eq '{SOLUTION}'", "solutionid")
    print(f"{'OK     ' if sol else 'MISSING'} solution {SOLUTION}")
    ok = bool(sol) or episode < 3
    for logical in TABLES:
        t = meta.table(logical)
        if not t:
            print(f"{'INFO   ' if episode <= 3 else 'MISSING'} table {logical}: not created yet")
            ok = ok and episode <= 3
            continue
        n = len(rows(dv, meta, logical))
        print(f"OK      table {logical}: {n} rows")
        ok = ok and (episode <= 3 or n > 0)
    seeded = dv.all("contacts", f"description eq '{TAG}'", "contactid")
    print(f"INFO    seeded contacts: {len(seeded)}")
    return 0 if ok else 1


def seed(dv: Dataverse) -> int:
    meta = Meta(dv)
    missing = [t for t in TABLES if not meta.table(t)]
    if missing:
        print(f"MISSING tables {missing}: build them first (episode 3)")
        return 1
    p = plan()
    stage = meta.options(APP, COL["stage"])
    risk = meta.options(APP, COL["risk"])
    prisk = meta.options(POL, COL["policyrisk"])
    dtype = meta.options(DOC, COL["doctype"])
    contact_nav = meta.lookup(APP, COL["contact"], "contact")
    app_nav = meta.lookup(DOC, COL["application"], APP)
    nn = meta.many_to_many(APP, CAT)
    t = {k: meta.table(k) for k in TABLES}

    def existing(logical_or_set: str, name_col: str, id_col: str) -> dict:
        got = dv.get(f"{logical_or_set}?$select={id_col},{name_col}").get("value", [])
        return {r[name_col]: r[id_col] for r in got}

    def create(entity_set: str, id_col: str, body: dict, what: str) -> str | None:
        resp = dv.write("POST", entity_set, body, what)
        return None if dv.dry_run else (resp or {}).get(id_col)

    acc = existing("accounts", "name", "accountid")
    for name in p["accounts"]:
        if name not in acc:
            acc[name] = create("accounts", "accountid", {"name": name, "description": TAG}, f"account {name}")
    con = {f"{r['firstname']} {r['lastname']}": r["contactid"]
           for r in dv.all("contacts", f"description eq '{TAG}'", "contactid,firstname,lastname")}
    for c in p["contacts"]:
        key = f"{c['firstname']} {c['lastname']}"
        if key not in con:
            body = {"firstname": c["firstname"], "lastname": c["lastname"], "description": TAG,
                    "emailaddress1": f"{c['firstname']}.{c['lastname']}@fabrikam.example".lower()}
            if acc.get(c["account"]):
                body["parentcustomerid_account@odata.bind"] = f"/accounts({acc[c['account']]})"
            con[key] = create("contacts", "contactid", body, f"contact {key}")
    contact_ids = [con.get(f"{c['firstname']} {c['lastname']}") for c in p["contacts"]]

    cats = existing(t[CAT]["EntitySetName"], t[CAT]["PrimaryNameAttribute"], t[CAT]["PrimaryIdAttribute"])
    for name in p["categories"]:
        if name not in cats:
            cats[name] = create(t[CAT]["EntitySetName"], t[CAT]["PrimaryIdAttribute"], {t[CAT]["PrimaryNameAttribute"]: name}, f"category {name}")
    pols = existing(t[POL]["EntitySetName"], t[POL]["PrimaryNameAttribute"], t[POL]["PrimaryIdAttribute"])
    for pol in p["policies"]:
        if pol["name"] not in pols:
            create(t[POL]["EntitySetName"], t[POL]["PrimaryIdAttribute"], {t[POL]["PrimaryNameAttribute"]: pol["name"], COL["policytext"]: pol["text"],
                                             COL["policyrisk"]: prisk[pol["risk"]]}, f"policy {pol['name']}")
    apps = existing(t[APP]["EntitySetName"], t[APP]["PrimaryNameAttribute"], t[APP]["PrimaryIdAttribute"])
    for a in p["apps"]:
        if a["name"] in apps:
            continue
        body = {t[APP]["PrimaryNameAttribute"]: a["name"], COL["stage"]: stage[a["stage"]], COL["risk"]: risk[a["risk"]],
                COL["country"]: a["country"], COL["spend"]: a["spend"], COL["description"]: a["description"],
                COL["registration"]: a["registration"], COL["submitted"]: a["submitted"], COL["bank"]: a["bank"]}
        cid = contact_ids[a["contact"]]
        if cid:
            body[f"{contact_nav}@odata.bind"] = f"/contacts({cid})"
        new_id = create(t[APP]["EntitySetName"], t[APP]["PrimaryIdAttribute"], body, f"application {a['name']}")
        apps[a["name"]] = new_id
        if nn and new_id:
            for cat in a["categories"]:
                if cats.get(cat):
                    dv.write("POST", f"{t[APP]['EntitySetName']}({new_id})/{nn}/$ref",
                             {"@odata.id": f"{t[CAT]['EntitySetName']}({cats[cat]})"}, f"category {cat} on {a['name']}")
    docs = existing(t[DOC]["EntitySetName"], t[DOC]["PrimaryNameAttribute"], t[DOC]["PrimaryIdAttribute"])
    for d in p["docs"]:
        app_id = apps.get(p["apps"][d["app"]]["name"])
        if d["name"] in docs or (not app_id and not dv.dry_run):
            continue
        body = {t[DOC]["PrimaryNameAttribute"]: d["name"], COL["doctype"]: dtype[d["type"]],
                COL["received"]: d["received"], COL["expiry"]: d["expiry"]}
        if app_id:
            body[f"{app_nav}@odata.bind"] = f"/{t[APP]['EntitySetName']}({app_id})"
        create(t[DOC]["EntitySetName"], t[DOC]["PrimaryIdAttribute"], body, f"document {d['name']}")
    print(f"{'WOULD WRITE' if dv.dry_run else 'WROTE'} {len(dv.log)} rows and links "
          f"(accounts 10, contacts 20, categories 8, policies 12, applications 60, documents 150 when complete)")
    if not nn:
        print("INFO    no N:N between applications and categories yet: category links skipped")
    return 0


def touch(dv: Dataverse, name: str) -> int:
    """Update one application's stage with the value it already has (AB410-08 gotcha fallback). Nothing changes in
    the row; a flow whose Select columns include the stage still runs (Learn)."""
    meta = Meta(dv)
    t = meta.table(APP)
    if not t:
        print(f"MISSING table {APP}")
        return 1
    row = dv.first(t["EntitySetName"], f"{t['PrimaryNameAttribute']} eq '{quote_odata(name)}'",
                   f"{t['PrimaryIdAttribute']},{COL['stage']}")
    if not row:
        print(f"MISSING application {name}")
        return 1
    stage = row.get(COL["stage"])
    dv.write("PATCH", f"{t['EntitySetName']}({row[t['PrimaryIdAttribute']]})", {COL["stage"]: stage},
             f"application {name}: stage re-sent unchanged")
    print(f"{'WOULD TOUCH' if dv.dry_run else 'TOUCHED'} application {name}: stage value {stage}, unchanged")
    return 0


def teardown(dv: Dataverse) -> int:
    meta = Meta(dv)
    for logical in [DOC, APP, POL, CAT]:          # documents first: the application relationship may restrict delete
        t = meta.table(logical)
        if not t:
            continue
        for r in rows(dv, meta, logical):
            dv.write("DELETE", f"{t['EntitySetName']}({r[t['PrimaryIdAttribute']]})", None,
                     f"{logical} {r[t['PrimaryNameAttribute']]}")
    for r in dv.all("contacts", f"description eq '{quote_odata(TAG)}'", "contactid,fullname"):
        dv.write("DELETE", f"contacts({r['contactid']})", None, f"contact {r['fullname']}")
    for r in dv.all("accounts", f"description eq '{quote_odata(TAG)}'", "accountid,name"):
        dv.write("DELETE", f"accounts({r['accountid']})", None, f"account {r['name']}")
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "seed", "teardown", "touch"])
    ap.add_argument("--episode", type=int, default=13)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--confirm")
    ap.add_argument("--name")
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    if a.command == "check":
        return check(dv, a.episode)
    if a.command == "seed":
        return seed(dv)
    if a.command == "touch":
        if not a.name:
            print("touch needs --name with the application's company name")
            return 2
        return touch(dv, a.name)
    if a.confirm != "AB410":
        print("teardown deletes every AB410 lab row: run it with --confirm AB410, when you have finished the series")
        return 2
    return teardown(dv)


if __name__ == "__main__":
    sys.exit(main())
