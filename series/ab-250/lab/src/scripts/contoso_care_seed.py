#!/usr/bin/env python3
"""Seed the fictional Contoso Care data into your Contact Center trial environment (AB-250 Exam Prep, episode 2).

Prerequisites (environment variables):
  * DATAVERSE_URL           your trial environment's URL; never printed
  * DATAVERSE_ACCESS_TOKEN  az account get-access-token --resource <that URL> --query accessToken -o tsv; never printed

Usage:
  python contoso_care_seed.py --dry-run        # lists what would be written, touches nothing
  python contoso_care_seed.py                  # writes 12 accounts, 40 contacts and, if the Case table exists, 60 cases
  python contoso_care_seed.py --csv out\\       # no tenant at all: writes accounts.csv / contacts.csv / cases.csv for a
                                               # Power Apps import (if you can't use the Azure CLI)

The script is idempotent: an account is matched by name, a contact by e-mail, a case by title, and existing rows are
left as they are. Output is counts and table names only: no URL, id, token, e-mail or phone number is printed.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contoso_care_data as data  # noqa: E402
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402


def table_exists(dv: Dataverse, logical_name: str) -> bool:
    status, _ = dv.send("GET", f"EntityDefinitions(LogicalName='{logical_name}')?$select=LogicalName", None)
    return status < 400


def seed(dv: Dataverse) -> dict[str, int]:
    made = {"accounts": 0, "contacts": 0, "cases": 0, "skipped": 0}
    account_ids: list[str | None] = []
    for name, city, category in data.ACCOUNTS:
        row = dv.first("accounts", f"name eq '{quote_odata(name)}'", "accountid")
        if row:
            made["skipped"] += 1
            account_ids.append(row["accountid"])
            continue
        res = dv.write("POST", "accounts", {"name": name, "address1_city": city, "accountcategorycode": category,
                                            "description": data.MARKER}, f"account {name}")
        made["accounts"] += 1
        account_ids.append((res or {}).get("accountid"))
    contact_ids: dict[str, str | None] = {}
    for i, (first, last, acc, lang) in enumerate(data.CONTACTS):
        mail = data.email(first, last)
        row = dv.first("contacts", f"emailaddress1 eq '{quote_odata(mail)}'", "contactid")
        if row:
            made["skipped"] += 1
            contact_ids[mail] = row["contactid"]
            continue
        body = {"firstname": first, "lastname": last, "emailaddress1": mail, "mobilephone": data.phone(i),
                "description": f"{data.MARKER}; preferred language {lang}"}
        if acc is not None and account_ids[acc]:
            body["parentcustomerid_account@odata.bind"] = f"/accounts({account_ids[acc]})"
        res = dv.write("POST", "contacts", body, f"contact {first} {last}")
        made["contacts"] += 1
        contact_ids[mail] = (res or {}).get("contactid")
    if dv.dry_run or table_exists(dv, "incident"):
        for c in data.cases():
            if dv.first("incidents", f"title eq '{quote_odata(c['title'])}'", "incidentid"):
                made["skipped"] += 1
                continue
            body = {"title": c["title"], "casetypecode": c["casetypecode"], "prioritycode": c["prioritycode"],
                    "caseorigincode": c["caseorigincode"], "description": f"{data.MARKER}; topic {c['topic']}"}
            cid = contact_ids.get(c["contact_email"])
            if cid:
                body["customerid_contact@odata.bind"] = f"/contacts({cid})"
            dv.write("POST", "incidents", body, f"case {c['title']}")
            made["cases"] += 1
    else:
        made["cases"] = -1   # no Case table in this environment: cases are skipped
    return made


def write_csv(folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    rows = [{"Account Name": n, "City": c, "Category": "Preferred Customer" if k == 1 else "Standard",
             "Description": data.MARKER} for n, c, k in data.ACCOUNTS]
    paths.append(_csv(folder / "accounts.csv", rows))
    rows = [{"First Name": f, "Last Name": l, "Email": data.email(f, l), "Mobile Phone": data.phone(i),
             "Company Name": data.ACCOUNTS[a][0] if a is not None else "", "Description": data.MARKER}
            for i, (f, l, a, _lang) in enumerate(data.CONTACTS)]
    paths.append(_csv(folder / "contacts.csv", rows))
    rows = [{"Case Title": c["title"], "Customer Email": c["contact_email"], "Topic": c["topic"],
             "Origin": {1: "Phone", 2: "Email", 3: "Web"}[c["caseorigincode"]],
             "Priority": {1: "High", 2: "Normal", 3: "Low"}[c["prioritycode"]]} for c in data.cases()]
    paths.append(_csv(folder / "cases.csv", rows))
    return paths


def _csv(path: Path, rows: list[dict]) -> Path:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="list the writes, touch nothing")
    ap.add_argument("--csv", type=Path, help="write CSV files for a Power Apps import instead (no tenant)")
    a = ap.parse_args(argv)
    if a.csv:
        for p in write_csv(a.csv):
            print(f"wrote {p.name}")
        return 0
    send = (lambda m, p, b: (200, {"value": []})) if a.dry_run else from_environment("DATAVERSE_URL")
    dv = Dataverse(send, dry_run=a.dry_run)
    made = seed(dv)
    mode = "dry run" if a.dry_run else "seeded"
    cases = "skipped (no Case table in this environment)" if made["cases"] < 0 else str(made["cases"])
    print(f"{mode}: accounts {made['accounts']}, contacts {made['contacts']}, cases {cases}, "
          f"already present {made['skipped']}")
    if a.dry_run:
        print(f"{len(dv.log)} writes planned; first: {dv.log[0].split('#')[0].strip() if dv.log else '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
