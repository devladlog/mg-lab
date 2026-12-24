"""Create (or remove) Alex Demo's own purchase requests before the part 3A demo.

  python demo_requests.py plan   --env-url https://contoso-dev.crm4.dynamics.com --user alex.demo@contoso.com
  python demo_requests.py apply  --env-url https://contoso-dev.crm4.dynamics.com --user alex.demo@contoso.com
  python demo_requests.py remove --env-url https://contoso-dev.crm4.dynamics.com --user alex.demo@contoso.com

The home screen lists the requests whose Created By is the signed-in user. Rows created by the lab owner's token would show the lab
owner, so every create is sent with the CallerObjectId header (Learn: impersonate another user with the Web API): Created By
and the owner become Alex, Created By (Delegate) records the lab owner. The caller needs the Act on Behalf of Another User privilege
(System Administrator in the lab) and Alex needs create rights on the two tables (see the episode article, prerequisites).

Part 1B's import already creates Alex's 38 historical requests the same way; these ten are the recent ones, one in every open
status, on Alex's cost centre OPS-LIS-01. The token comes from DATAVERSE_ACCESS_TOKEN. plan prints every request and writes nothing. apply is idempotent: a request with
the same title created by Alex is left alone. Each request gets one line, then CalculateRollupField refreshes its Total.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "alex-demo-requests.json"
SCHEMA = Path(__file__).resolve().parents[1] / "schema" / "contosoprocure.schema.json"
API = "/api/data/v9.2/"


class DataverseError(Exception):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status = status


def urllib_transport(method, url, headers, body):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers or {}), err.read()


def status_values(schema):
    """Label -> value for the request status, read from the shared schema (never typed here)."""
    pr = next(t for t in schema["tables"] if t["logicalName"] == "cpr_purchaserequest")
    status = next(c for c in pr["columns"] if c["logicalName"] == "cpr_status")
    return dict(map(tuple, status["options"]))


def quote(value):
    return "'" + value.replace("'", "''") + "'"


class Client:
    def __init__(self, env_url, token, transport=urllib_transport, caller=None):
        self.base = env_url.rstrip("/") + API
        self.token = token
        self.transport = transport
        self.caller = caller

    def call(self, method, path, body=None, impersonate=False):
        headers = {"Accept": "application/json", "OData-MaxVersion": "4.0", "OData-Version": "4.0",
                   "Content-Type": "application/json; charset=utf-8", "Prefer": "return=representation"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        if impersonate:
            headers["CallerObjectId"] = self.caller
        data = None if body is None else json.dumps(body).encode("utf-8")
        status, _, raw = self.transport(method, self.base + path, headers, data)
        if status >= 400:
            raise DataverseError(status, raw.decode("utf-8", "replace"))
        text = raw.decode("utf-8") if raw else ""
        return json.loads(text) if text.strip().startswith("{") else {}


def find_user(client, upn):
    rows = client.call("GET", "systemusers?$select=systemuserid,azureactivedirectoryobjectid,fullname"
                              f"&$filter=internalemailaddress eq {quote(upn)}")["value"]
    if not rows:
        raise SystemExit(f"no Dataverse user with that e-mail in this environment (add the user to the environment first)")
    return rows[0]


def find_cost_centre(client, code):
    rows = client.call("GET", "cpr_costcentres?$select=cpr_costcentreid,cpr_code,_cpr_departmentid_value"
                              f"&$filter=cpr_code eq {quote(code)}")["value"]
    if not rows:
        raise SystemExit("cost centre not found: load the part 1B seed data first")
    return rows[0]


def existing_titles(client, user_id):
    rows = client.call("GET", "cpr_purchaserequests?$select=cpr_title,cpr_purchaserequestid"
                              f"&$filter=_createdby_value eq {user_id}")["value"]
    return {r["cpr_title"]: r["cpr_purchaserequestid"] for r in rows}


def request_body(r, status, centre):
    body = {
        "cpr_title": r["title"],
        "cpr_status": status[r["status"]],
        "cpr_neededby": r["neededBy"],
        "cpr_revision": 1,
        "cpr_requestedby": "Alex Demo",
        "cpr_CostCentreId@odata.bind": f"/cpr_costcentres({centre['cpr_costcentreid']})",
    }
    if centre.get("_cpr_departmentid_value"):
        body["cpr_DepartmentId@odata.bind"] = f"/cpr_departments({centre['_cpr_departmentid_value']})"
    return body


def line_body(r, request_id):
    return {"cpr_name": r["item"], "cpr_quantity": r["quantity"], "cpr_unitprice": r["unitPrice"], "cpr_lineno": 1,
            "cpr_PurchaseRequestId@odata.bind": f"/cpr_purchaserequests({request_id})"}


def rollup_path(request_id):
    target = urllib.parse.quote(json.dumps({"@odata.id": f"cpr_purchaserequests({request_id})"}))
    return f"CalculateRollupField(Target=@t,FieldName=@f)?@t={target}&@f='cpr_total'"


def run(command, client, upn, out=print):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    status = status_values(json.loads(SCHEMA.read_text(encoding="utf-8")))
    if command == "plan":
        for r in data["requests"]:
            out(f"PLAN    {r['status']:<18} {r['quantity'] * r['unitPrice']:>8} EUR  {r['title']}")
        out(f"{len(data['requests'])} requests, created as the user given with --user; nothing is sent")
        return 0
    user = find_user(client, upn)
    client.caller = user["azureactivedirectoryobjectid"]
    have = existing_titles(client, user["systemuserid"])
    if command == "remove":
        for r in data["requests"]:
            if r["title"] in have:
                client.call("DELETE", f"cpr_purchaserequests({have[r['title']]})")
                out(f"DELETED {r['title']}")
        return 0
    centre = find_cost_centre(client, data["costCentreCode"])
    for r in data["requests"]:
        if r["title"] in have:
            out(f"KEPT    {r['title']}")
            continue
        created = client.call("POST", "cpr_purchaserequests", request_body(r, status, centre), impersonate=True)
        rid = created["cpr_purchaserequestid"]
        client.call("POST", "cpr_purchaserequestlines", line_body(r, rid), impersonate=True)
        client.call("GET", rollup_path(rid))
        out(f"CREATED {created.get('cpr_requestnumber', '?'):<9} {r['status']:<18} {r['title']}")
    out(f"cost centre {centre['cpr_code']}: {len(data['requests'])} requests for {user['fullname']}")
    return 0


def main(argv=None, transport=urllib_transport, out=print):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["plan", "apply", "remove"])
    ap.add_argument("--env-url", required=True)
    ap.add_argument("--user", required=True, help="Alex's sign-in e-mail (from a user variable, never typed during the demo)")
    a = ap.parse_args(argv)
    client = Client(a.env_url, os.environ.get("DATAVERSE_ACCESS_TOKEN", ""), transport)
    return run(a.command, client, a.user, out)


if __name__ == "__main__":
    sys.exit(main())
