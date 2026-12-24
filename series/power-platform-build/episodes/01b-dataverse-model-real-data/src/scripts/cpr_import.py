"""Load the seed CSV files into Dataverse with upserts by alternate key, in $batch requests of up to 500 changes.

  python cpr_import.py --env-url https://contoso-dev.crm4.dynamics.com                      (plan: counts and one sample)
  python cpr_import.py --env-url ... --apply --owner alex=$env:ALEX_UPN --owner lab-owner=$env:LAB_OWNER_UPN
  python cpr_import.py --env-url ... --apply --tables departments,cost_centres,vendors,contacts

Every row is a PATCH to /<entity set>(<key column>='<value>'), so running the import twice updates instead of
duplicating, and a row typed by hand with the same code is updated, not copied. Lookups are written in the CSV header as
<navigation property>@<table>.<key column> and become @odata.bind references by alternate key. The owner of a request
is a lab user given with --owner alias=UPN (resolved to a systemuserid at run time); without it, the caller owns the row.
With --impersonate alex, Alex's requests and their lines are sent one by one with the CallerObjectId header (Learn:
impersonate another user with the Web API; the value is the user's Microsoft Entra object ID), so Created By is Alex and "my requests" lists in the apps find them. The
caller (the lab owner, System Administrator) needs the Act on Behalf of Another User privilege; the persona needs a role
that may create requests (Contoso Procure Requester (lab), cpr_lab_roles.py).
"""
import argparse
import csv
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dv import DataverseClient, DataverseError, quote_key  # noqa: E402

HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parent / "schema" / "contosoprocure.schema.json"
DATA = HERE.parent / "seed" / "data"
BATCH_SIZE = 500                     # Learn: a batch can hold up to 1,000 requests
FILES = [  # (name, file, table, alternate key column)
    ("departments", "01_departments.csv", "cpr_department", "cpr_code"),
    ("cost_centres", "02_cost_centres.csv", "cpr_costcentre", "cpr_code"),
    ("vendors", "03_vendors.csv", "account", "cpr_taxid"),
    ("contacts", "04_contacts.csv", "contact", "cpr_legacyref"),
    ("catalog_items", "05_catalog_items.csv", "cpr_catalogitem", "cpr_sku"),
    ("requests", "06_requests.csv", "cpr_purchaserequest", "cpr_legacyref"),
    ("request_lines", "07_request_lines.csv", "cpr_purchaserequestline", "cpr_legacyref"),
    ("approval_logs", "08_approval_logs.csv", "cpr_approvallog", "cpr_legacyref"),
    ("rfqs", "09_rfqs.csv", "cpr_rfq", "cpr_legacyref"),
    ("quotes", "10_quotes.csv", "cpr_quote", "cpr_legacyref"),
    ("purchase_orders", "11_purchase_orders.csv", "cpr_purchaseorder", "cpr_legacyref"),
    ("invoices", "12_invoices.csv", "cpr_supplierinvoice", "cpr_legacyref"),
]
STANDARD_TYPES = {"customertypecode": "choice"}   # standard columns used by the seed; the rest are text


def column_types(schema):
    types = {}
    for t in schema["tables"]:
        for c in t["columns"]:
            types[(t["logicalName"], c["logicalName"])] = c["type"]
    return types


def convert(kind, value):
    if kind in ("decimal",):
        return float(value)
    if kind in ("whole", "choice"):
        return int(value)
    if kind == "boolean":
        return value == "true"
    return value                     # text, multiline, date, datetime, multichoice ("726060000,726060003")


class Importer:
    def __init__(self, client, schema, owners=None, batch_size=BATCH_SIZE, impersonate=()):
        self.c, self.types, self.batch_size = client, column_types(schema), batch_size
        self.owners_upn = owners or {}
        self.impersonate = set(impersonate)
        self.persona_requests = {}
        self.sets, self.owner_ids, self.object_ids = {}, {}, {}

    def entity_set(self, table):
        if table not in self.sets:
            if self.c.plan:
                self.sets[table] = table + "s"          # display only; a real run asks Dataverse
            else:
                self.sets[table] = self.c.get(f"EntityDefinitions(LogicalName='{table}')?$select=EntitySetName")["EntitySetName"]
        return self.sets[table]

    def owner(self, alias):
        if alias not in self.owner_ids:
            upn = self.owners_upn.get(alias)
            if not upn or self.c.plan:
                self.owner_ids[alias] = None if not upn else "<systemuserid>"
            else:
                rows = self.c.get("systemusers?$select=systemuserid,azureactivedirectoryobjectid"
                                  f"&$filter=domainname eq '{upn.replace(chr(39), chr(39) * 2)}'")["value"]
                if not rows:
                    raise DataverseError(404, f"no user for alias {alias}")
                self.owner_ids[alias] = rows[0]["systemuserid"]
                self.object_ids[alias] = rows[0].get("azureactivedirectoryobjectid")
        return self.owner_ids[alias]

    def body(self, table, key, row):
        out = {}
        for col, value in row.items():
            if value == "" or col == key:
                continue
            if "@" in col:
                nav, target = col.split("@", 1)
                ref_table, ref_key = target.split(".", 1)
                if ref_table == "systemuser":
                    uid = self.owner(value)
                    if uid:
                        out[f"{nav}@odata.bind"] = f"/systemusers({uid})"
                    continue
                out[f"{nav}@odata.bind"] = f"/{self.entity_set(ref_table)}({ref_key}='{value.replace(chr(39), chr(39) * 2)}')"
                continue
            kind = self.types.get((table, col), STANDARD_TYPES.get(col, "text"))
            out[col] = convert(kind, value)
        return out

    def url(self, table, key, value):
        return f"{self.entity_set(table)}({key}='{quote_key(value)}')"

    def batch_body(self, parts, boundary):
        """One multipart/mixed $batch body; every part is an upsert outside a change set (continue on error)."""
        lines = []
        for path, body in parts:
            lines += [f"--{boundary}", "Content-Type: application/http", "Content-Transfer-Encoding: binary", "",
                      f"PATCH {self.c.base}{path} HTTP/1.1", "Content-Type: application/json; charset=utf-8", "",
                      json.dumps(body, ensure_ascii=False)]
        lines += [f"--{boundary}--", ""]
        return "\r\n".join(lines).encode("utf-8")

    def send(self, parts):
        boundary = f"batch_{uuid.uuid4().hex}"
        _, _, text = self.c.request("POST", "$batch", self.batch_body(parts, boundary),
                                    {"Content-Type": f"multipart/mixed; boundary={boundary}", "Prefer": "odata.continue-on-error"})
        text = text if isinstance(text, str) else json.dumps(text)
        ok = text.count("HTTP/1.1 204") + text.count("HTTP/1.1 200") + text.count("HTTP/1.1 201")
        failed = [line for line in text.splitlines() if line.startswith(("HTTP/1.1 4", "HTTP/1.1 5"))]
        return ok, failed

    def keys_ready(self, tables, out=print):
        """Upserts by alternate key need the key's index to be Active; creating a key starts an asynchronous job."""
        ready = True
        for table in tables:
            for k in self.c.get(f"EntityDefinitions(LogicalName='{table}')/Keys?$select=LogicalName,EntityKeyIndexStatus")["value"]:
                if k["LogicalName"].startswith("cpr_") and k["EntityKeyIndexStatus"] != "Active":
                    out(f"key {k['LogicalName']} on {table} is {k['EntityKeyIndexStatus']}: wait for Active, then run again")
                    ready = False
        return ready

    def run(self, only=None, data=DATA, out=print):
        totals = {"rows": 0, "ok": 0, "failed": 0}
        chosen = [f for f in FILES if not only or f[0] in only]
        if not self.c.plan and not self.keys_ready(sorted({f[2] for f in FILES}), out):
            totals["failed"] = 1
            return totals
        for name, file, table, key in chosen:
            with open(data / file, encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh))
            as_persona = {}
            for r in rows:
                alias = r.get("ownerid@systemuser.alias")
                if name == "requests" and alias in self.impersonate:
                    self.persona_requests[r[key]] = alias
                parent = r.get("cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref")
                if name == "request_lines" and parent in self.persona_requests:
                    alias = self.persona_requests[parent]
                if alias in self.impersonate and name in ("requests", "request_lines"):
                    as_persona[r[key]] = alias
            parts = [(self.url(table, key, r[key]), self.body(table, key, r)) for r in rows if r[key] not in as_persona]
            single = [(self.url(table, key, r[key]), self.body(table, key, r), as_persona[r[key]]) for r in rows if r[key] in as_persona]
            batches = [parts[i:i + self.batch_size] for i in range(0, len(parts), self.batch_size)]
            totals["rows"] += len(rows)
            if self.c.plan:
                out(f"{name:<16} {len(rows):>5} rows  {len(batches)} batch(es)  PATCH {(parts or single)[0][0]}"
                    + (f"  ({len(single)} sent one by one as {', '.join(sorted(set(as_persona.values())))})" if single else ""))
                continue
            ok = failed = 0
            for path, body, alias in single:
                try:
                    self.owner(alias)
                    self.c.request("PATCH", path, body, {"CallerObjectId": self.object_ids[alias]})
                    ok += 1
                except DataverseError as err:
                    failed += 1
                    out(f"  {name}: {r_short(path)} as {alias}: HTTP {err.status}")
            for batch in batches:
                good, bad = self.send(batch)
                ok, failed = ok + good, failed + len(bad)
                for line in bad[:3]:
                    out(f"  {name}: {line}")
            totals["ok"] += ok
            totals["failed"] += failed
            out(f"{name:<16} {len(rows):>5} rows  {ok} upserted  {failed} failed")
        out(f"{totals['rows']} rows " + ("planned, nothing sent" if self.c.plan else f"sent: {totals['ok']} upserted, {totals['failed']} failed"))
        return totals


def r_short(path):
    return path.split("(", 1)[1].rstrip(")")


def main(argv=None, transport=None, out=print):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env-url", required=True)
    ap.add_argument("--apply", action="store_true", help="send the batches (default: print the plan)")
    ap.add_argument("--tables", help="comma-separated subset, in file order: " + ",".join(f[0] for f in FILES))
    ap.add_argument("--owner", action="append", default=[], help="alias=UPN for the ownerid column, e.g. alex=alex.demo@contoso.com")
    ap.add_argument("--impersonate", action="append", default=[], help="alias whose requests and lines are created as that user (needs --owner alias=UPN)")
    ap.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    ap.add_argument("--data", default=str(DATA))
    a = ap.parse_args(argv)
    if not 1 <= a.batch_size <= 1000:
        ap.error("--batch-size must be between 1 and 1000")
    only = set(a.tables.split(",")) if a.tables else None
    unknown = (only or set()) - {f[0] for f in FILES}
    if unknown:
        ap.error(f"unknown tables: {', '.join(sorted(unknown))}")
    owners = dict(o.split("=", 1) for o in a.owner)
    missing = [x for x in a.impersonate if x not in owners]
    if missing:
        ap.error(f"--impersonate needs --owner for: {', '.join(missing)}")
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    client = DataverseClient(a.env_url, transport=transport, plan=not a.apply, out=out)
    try:
        totals = Importer(client, schema, owners, a.batch_size, a.impersonate).run(only, Path(a.data), out)
        return 1 if totals["failed"] else 0
    except DataverseError as err:
        out(f"ERROR {err}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
