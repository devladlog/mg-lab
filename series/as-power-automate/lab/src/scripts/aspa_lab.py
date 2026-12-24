#!/usr/bin/env python3
"""AS-PA lab script (Applied Skills: Power Automate series): prepares, checks and removes the practice lab.

  python aspa_lab.py check                 # read-only: lab site, ASPA lists and files, ASPA flows, test requests
  python aspa_lab.py prepare-quotes        # library 'ASPA quotes' on the lab site (episode 2, Outlook trigger)
  python aspa_lab.py prepare-list          # list 'ASPA Equipment requests' + 10 seed items (fallback when Microsoft
                                           #   Lists offers no 'From CSV', episode 2)
  python aspa_lab.py prepare-practice      # episode 6: list 'ASPA Maintenance tickets' + 8 tickets, library
       [--downloads <folder>]              #   'ASPA reports', and ASPA-Assets.xlsx written to the local Downloads folder
  python aspa_lab.py flows-off             # episode 6 prepare: turns off every flow named 'ASPA...' (nothing deleted)
  python aspa_lab.py teardown              # deletes only what the series created: ASPA lists and libraries, the
                                           #   OneDrive folder /ASPA, flows named 'ASPA...', requests titled 'ASPA ...'
  add --dry-run to print the requests without sending them.

Microsoft Graph for SharePoint and OneDrive (GRAPH_ACCESS_TOKEN + SHAREPOINT_HOST), the Dataverse Web API for flows and
purchase requests (DATAVERSE_ACCESS_TOKEN + DATAVERSE_URL). Get the tokens with your own Azure CLI sign-in:
  az account get-access-token --resource https://graph.microsoft.com
  az account get-access-token --resource <your environment URL>
The SharePoint site is --site (default /sites/FacilitiesLab). Nothing secret is printed: names and counts only, never a
host, an id, an address or a token.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
SEED = HERE.parent / "seed"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SEED))
import dvlite  # noqa: E402

DEFAULT_SITE = "/sites/FacilitiesLab"
FOLDER = "ASPA"
FLOW_PREFIX = "ASPA"
TITLE = "cpr_title"                     # purchase request title column of the build-along schema
REQUEST_PREFIX = "ASPA "
APPROVAL_FLOWS = ("RequestApproval", "Request approval")   # build-along flow that must be off during the practice run

EQUIPMENT = {"name": "ASPA Equipment requests", "csv": "equipment-requests.csv",
             "choices": {"Category": ["Safety and PPE", "Tools", "IT hardware", "Facilities"],
                         "Status": ["New", "In review", "Approved", "Ordered", "Rejected"],
                         "Site": ["Lisbon", "Porto"]},
             "defaults": {"Status": "New"}, "numbers": ["Quantity"]}
TICKETS = {"name": "ASPA Maintenance tickets", "csv": "maintenance-tickets.csv",
           "choices": {"Site": ["Lisbon", "Porto"], "Priority": ["Low", "Normal", "High"],
                       "Category": ["HVAC", "Electrical", "Plumbing", "Building", "Safety"],
                       "Status": ["Open", "In progress", "Closed"]},
           "defaults": {"Priority": "Normal", "Status": "Open"}, "numbers": []}
LIBRARIES = ["ASPA quotes", "ASPA reports"]
Transport = Callable[[str, str, Any], tuple[int, Any]]


def graph_transport(token: str) -> Transport:
    def send(method: str, path: str, body: Any) -> tuple[int, Any]:
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request("https://graph.microsoft.com/v1.0/" + path.lstrip("/"), data=data, method=method,
                                     headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                raw = r.read()
                return r.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read()
            return e.code, json.loads(raw) if raw else None
    return send


def list_definition(spec: dict) -> dict:
    cols = []
    for name, choices in spec["choices"].items():
        col = {"name": name, "choice": {"choices": choices}}
        if name in spec["defaults"]:
            col["defaultValue"] = {"value": spec["defaults"][name]}
        cols.append(col)
    cols += [{"name": n, "number": {"decimalPlaces": "none", "minimum": 0}} for n in spec["numbers"]]
    return {"displayName": spec["name"], "columns": cols, "list": {"template": "genericList"}}


def seed_items(spec: dict) -> list[dict]:
    with (SEED / spec["csv"]).open(encoding="utf-8") as f:
        return [{k: (int(v) if k in spec["numbers"] else v) for k, v in row.items()} for row in csv.DictReader(f)]


class Graph:
    def __init__(self, send: Transport, host: str, dry_run: bool = False, site_path: str = DEFAULT_SITE):
        self.send, self.host, self.dry_run, self.log, self.site_path = send, host, dry_run, [], site_path

    def get(self, path: str) -> Any:
        status, body = self.send("GET", path, None)
        return body if status < 400 else None

    def write(self, method: str, path: str, body: Any, what: str) -> Any:
        self.log.append(f"{method} {path.split('?')[0].split(':')[0]}  # {what}")
        if self.dry_run:
            return {"id": f"dry-{len(self.log)}"}
        status, resp = self.send(method, path, body)
        if status >= 400:
            raise RuntimeError(f"{method} failed with {status}: {what}")
        return resp

    def site(self) -> str:
        found = self.get(f"sites/{self.host}:{self.site_path}")
        if not found:
            raise SystemExit(f"site {self.site_path} not reachable: check the path and your access to the site")
        return found["id"]

    def find_list(self, site: str, name: str) -> dict | None:
        rows = (self.get(f"sites/{site}/lists?$select=id,displayName") or {}).get("value", [])
        return next((r for r in rows if r["displayName"] == name), None)

    def count_items(self, site: str, list_id: str) -> int:
        return len((self.get(f"sites/{site}/lists/{list_id}/items?$select=id&$top=500") or {}).get("value", []))


def ensure_list(g: Graph, site: str, spec: dict) -> list[str]:
    lst = g.find_list(site, spec["name"]) or g.write("POST", f"sites/{site}/lists", list_definition(spec), f"list {spec['name']}")
    if g.dry_run or g.count_items(site, lst["id"]) == 0:
        for it in seed_items(spec):
            g.write("POST", f"sites/{site}/lists/{lst['id']}/items", {"fields": it}, f"item {it['Title']}")
        return [f"{spec['name']}: {len(seed_items(spec))} items"]
    return [f"{spec['name']}: already has items, left as it is"]


def ensure_library(g: Graph, site: str, name: str) -> list[str]:
    if g.find_list(site, name):
        return [f"{name}: present"]
    g.write("POST", f"sites/{site}/lists", {"displayName": name, "list": {"template": "documentLibrary"}}, f"library {name}")
    return [f"{name}: created"]


def dv_flows(dv: dvlite.Dataverse) -> list[dict]:
    rows = dv.all("workflows", f"category eq 5 and startswith(name,'{FLOW_PREFIX}')", "workflowid,name,statecode")
    return sorted((r for r in rows if r["name"].startswith(FLOW_PREFIX)), key=lambda r: r["name"])


def dv_requests(dv: dvlite.Dataverse) -> list[dict]:
    rows = dv.all("cpr_purchaserequests", f"startswith({TITLE},'{dvlite.quote_odata(REQUEST_PREFIX)}')",
                  f"cpr_purchaserequestid,{TITLE}")
    return [r for r in rows if r[TITLE].startswith(REQUEST_PREFIX)]


def check(g: Graph | None, dv: dvlite.Dataverse | None) -> list[str]:
    out = []
    if g:
        site = g.site()
        out.append("OK lab site reachable")
        for spec in (EQUIPMENT, TICKETS):
            lst = g.find_list(site, spec["name"])
            out.append(f"INFO list {spec['name']}: " + (f"{g.count_items(site, lst['id'])} items" if lst else "not created"))
        for name in LIBRARIES:
            out.append(f"INFO library {name}: " + ("present" if g.find_list(site, name) else "not created"))
        files = (g.get(f"me/drive/root:/{FOLDER}:/children?$select=name") or {}).get("value", [])
        out.append(f"INFO OneDrive /{FOLDER}: " + (", ".join(sorted(f["name"] for f in files)) if files else "empty or missing"))
    else:
        out.append("SKIP SharePoint and OneDrive (no Graph token)")
    if dv:
        n = len(dv.get("cpr_purchaserequests?$select=cpr_requestnumber&$top=5").get("value", []))
        out.append(f"OK purchase requests readable ({n} of the first 5)")
        flows = dv_flows(dv)
        out.append(f"INFO ASPA flows in Dataverse: {len(flows)}" + "".join(
            f"\n     {f['name']} ({'on' if f.get('statecode') == 1 else 'off'})" for f in flows))
        out.append(f"INFO ASPA test requests: {len(dv_requests(dv))}")
        appr = [r for n in APPROVAL_FLOWS for r in dv.all("workflows", f"category eq 5 and name eq '{n}'", "name,statecode")]
        out.append("INFO build-along approval flow: " + (", ".join(
            f"{r['name']} {'ON (turn it off before the practice run)' if r.get('statecode') == 1 else 'off'}" for r in appr) or "not found"))
    else:
        out.append("SKIP flows and purchase requests (no Dataverse token)")
    return out


def prepare_practice(g: Graph, downloads: Path, today: date, writer=None) -> list[str]:
    site = g.site()
    out = ensure_list(g, site, TICKETS) + ensure_library(g, site, "ASPA reports")
    if writer is None:
        from make_aspa_files import build_assets as writer  # noqa: PLC0415
    if g.dry_run:
        out.append(f"PLAN write ASPA-Assets.xlsx to {downloads.name}")
    else:
        downloads.mkdir(parents=True, exist_ok=True)
        writer(downloads / "ASPA-Assets.xlsx", today)
        out.append(f"ASPA-Assets.xlsx written to {downloads.name}")
    return out


def flows_off(dv: dvlite.Dataverse) -> list[str]:
    out = []
    for f in dv_flows(dv):
        if f.get("statecode") == 1:
            dv.write("PATCH", f"workflows({f['workflowid']})", {"statecode": 0, "statuscode": 1}, f"turn off {f['name']}")
            out.append(f"{f['name']}: turned off")
        else:
            out.append(f"{f['name']}: already off")
    return out or ["no ASPA flows"]


def teardown(g: Graph | None, dv: dvlite.Dataverse | None) -> list[str]:
    out = []
    if dv:
        for f in dv_flows(dv):
            if f.get("statecode") == 1:
                dv.write("PATCH", f"workflows({f['workflowid']})", {"statecode": 0, "statuscode": 1}, f"turn off {f['name']}")
            dv.write("DELETE", f"workflows({f['workflowid']})", None, f"delete {f['name']}")
            out.append(f"{f['name']}: deleted")
        for r in dv_requests(dv):
            dv.write("DELETE", f"cpr_purchaserequests({r['cpr_purchaserequestid']})", None, f"request {r[TITLE]}")
            out.append(f"request {r[TITLE]}: deleted")
        out.append("REMINDER flows outside Dataverse (My flows, not in a solution) named ASPA...: delete them in the portal")
    if g:
        site = g.site()
        for name in [EQUIPMENT["name"], TICKETS["name"], *LIBRARIES]:
            found = g.find_list(site, name)
            if found:
                g.write("DELETE", f"sites/{site}/lists/{found['id']}", None, name)
                out.append(f"{name}: deleted")
        folder = g.get(f"me/drive/root:/{FOLDER}")
        if folder:
            g.write("DELETE", f"me/drive/items/{folder['id']}", None, f"OneDrive folder /{FOLDER}")
            out.append(f"OneDrive /{FOLDER}: deleted")
    return out or ["nothing to delete"]


def clients(dry_run: bool, need_graph: bool, need_dv: bool, graph_send=None, dv_send=None, host=None,
            site_path: str = DEFAULT_SITE):
    g = dv = None
    if need_graph:
        if graph_send is None:
            token, host = os.environ.get("GRAPH_ACCESS_TOKEN"), os.environ.get("SHAREPOINT_HOST")
            if token and host:
                graph_send = graph_transport(token)
        if graph_send is not None:
            g = Graph(graph_send, host or "contoso.example", dry_run, site_path)
    if need_dv:
        if dv_send is None and os.environ.get("DATAVERSE_URL") and os.environ.get("DATAVERSE_ACCESS_TOKEN"):
            dv_send = dvlite.from_environment("DATAVERSE_URL")
        if dv_send is not None:
            dv = dvlite.Dataverse(dv_send, dry_run=dry_run)
    return g, dv


def main(argv: list[str] | None = None, graph_send=None, dv_send=None, host=None, writer=None, today=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "prepare-quotes", "prepare-list", "prepare-practice", "flows-off",
                                        "teardown"])
    ap.add_argument("--site", default=DEFAULT_SITE, help="server-relative path of the SharePoint site")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--downloads", type=Path, default=Path.home() / "Downloads")
    a = ap.parse_args(argv)
    cmd = a.command
    g, dv = clients(a.dry_run, cmd != "flows-off", cmd in ("check", "teardown", "flows-off"), graph_send, dv_send, host,
                    a.site)
    if cmd == "flows-off" and dv is None:
        raise SystemExit("set DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN first (see the README)")
    if cmd == "teardown" and g is None and dv is None:
        raise SystemExit("set the Graph and Dataverse variables first (see the README)")
    if cmd.startswith("prepare") and g is None:
        raise SystemExit("set SHAREPOINT_HOST and GRAPH_ACCESS_TOKEN first (see the README)")
    if cmd == "check":
        lines = check(g, dv)
    elif cmd == "prepare-quotes":
        lines = ensure_library(g, g.site(), "ASPA quotes")
    elif cmd == "prepare-list":
        lines = ensure_list(g, g.site(), EQUIPMENT)
    elif cmd == "prepare-practice":
        lines = prepare_practice(g, a.downloads, today or date.today(), writer)
    elif cmd == "flows-off":
        lines = flows_off(dv)
    else:
        lines = teardown(g, dv)
    for line in lines:
        print(line)
    for client in (g, dv):
        for line in (client.log if client else []):
            print("PLAN" if a.dry_run else "DONE", line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
