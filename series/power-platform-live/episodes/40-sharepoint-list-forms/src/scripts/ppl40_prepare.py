#!/usr/bin/env python3
"""PPL-40 prepare and tear-down on a SharePoint site of yours, through Microsoft Graph.

  python ppl40_prepare.py check    --site /sites/FacilitiesLab   # site reachable? list present? how many items?
  python ppl40_prepare.py apply    --site /sites/FacilitiesLab   # list 'Facilities work orders', its columns, 12 seed items
  python ppl40_prepare.py teardown --site /sites/FacilitiesLab   # deletes exactly that list, nothing else on the site
  add --dry-run to print the requests without sending them (works offline, no token needed).

The custom form itself is NOT created here: you make it in the list (Integrate > Power Apps > Customize forms), and it
lives as an app in the environment designated for SharePoint forms. Removing the form app is a manual step (list settings,
Form settings, Use the default SharePoint form, then delete the app).
Reads SHAREPOINT_HOST (your tenant's SharePoint host name) and GRAPH_ACCESS_TOKEN (az account get-access-token --resource
https://graph.microsoft.com, signed in with an account that can create lists on the site). Neither is ever printed.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
SEED = HERE.parents[0] / "seed"
DEFAULT_SITE = "/sites/FacilitiesLab"
LIST = "Facilities work orders"
CHOICES = {"Site": ["Porto", "Lisbon", "Braga"],
           "Category": ["HVAC", "Electrical", "Plumbing", "Cleaning", "Security"],
           "Priority": ["Low", "Normal", "High"],
           "Status": ["New", "Assigned", "In progress", "Done"]}
Transport = Callable[[str, str, Any], tuple[int, Any]]


def http_transport(token: str) -> Transport:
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


def list_definition() -> dict:
    cols = [{"name": "Site", "choice": {"choices": CHOICES["Site"]}},
            {"name": "Category", "choice": {"choices": CHOICES["Category"]}},
            {"name": "Priority", "choice": {"choices": CHOICES["Priority"]}, "required": True,
             "defaultValue": {"value": "Normal"}},
            {"name": "Status", "choice": {"choices": CHOICES["Status"]}, "defaultValue": {"value": "New"}},
            {"name": "DueDate", "displayName": "Due date", "dateTime": {"format": "dateOnly"}},
            {"name": "EstimatedCost", "displayName": "Estimated cost", "currency": {"locale": "pt-PT"}},
            {"name": "Approver", "personOrGroup": {"allowMultipleSelection": False, "chooseFromType": "peopleOnly"}},
            {"name": "Notes", "text": {"allowMultipleLines": True}}]
    return {"displayName": LIST, "columns": cols, "list": {"template": "genericList"}}


def seed_items() -> list[dict]:
    with (SEED / "work-orders.csv").open(encoding="utf-8") as f:
        return [{"Title": r["Title"], "Site": r["Site"], "Category": r["Category"], "Priority": r["Priority"],
                 "Status": r["Status"], "DueDate": r["DueDate"], "EstimatedCost": float(r["EstimatedCost"]),
                 "Notes": r["Notes"]} for r in csv.DictReader(f)]


class Prep:
    def __init__(self, send: Transport | None, host: str, dry_run: bool = False, site_path: str = DEFAULT_SITE):
        self.send, self.host, self.dry_run, self.log, self.site_path = send, host, dry_run, [], site_path

    def get(self, path: str) -> Any:
        if self.send is None:
            return None
        status, body = self.send("GET", path, None)
        return body if status < 400 else None

    def write(self, method: str, path: str, body: Any, what: str) -> Any:
        self.log.append(f"{method} {path.split('?')[0]}  # {what}")
        if self.dry_run:
            return {"id": f"dry-{len(self.log)}"}
        status, resp = self.send(method, path, body)
        if status >= 400:
            raise RuntimeError(f"{method} failed with {status}: {what}")
        return resp

    def site_id(self) -> str:
        if self.dry_run and self.send is None:
            return "dry-site"
        site = self.get(f"sites/{self.host}:{self.site_path}")
        if not site:
            raise SystemExit(f"site {self.site_path} not reachable: check the path and your access to the site")
        return site["id"]

    def find_list(self, site: str) -> dict | None:
        rows = (self.get(f"sites/{site}/lists?$select=id,displayName") or {}).get("value", [])
        return next((r for r in rows if r["displayName"] == LIST), None)


def check(p: Prep) -> int:
    site = p.site_id()
    print("site: reachable")
    found = p.find_list(site)
    if not found:
        print(f"list {LIST}: missing")
        return 0
    items = (p.get(f"sites/{site}/lists/{found['id']}/items?$top=50") or {}).get("value", [])
    print(f"list {LIST}: present, {len(items)} items")
    return 0


def apply(p: Prep) -> int:
    site = p.site_id()
    lst = p.find_list(site) or p.write("POST", f"sites/{site}/lists", list_definition(), f"list {LIST}")
    items = (p.get(f"sites/{site}/lists/{lst['id']}/items?$top=1") or {}).get("value", [])
    if not items:
        for it in seed_items():
            p.write("POST", f"sites/{site}/lists/{lst['id']}/items", {"fields": it}, f"item {it['Title']}")
    return 0


def teardown(p: Prep) -> int:
    site = p.site_id()
    found = p.find_list(site)
    if found:
        p.write("DELETE", f"sites/{site}/lists/{found['id']}", None, LIST)
    return 0


def main(argv=None, transport: Transport | None = None, host: str | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "apply", "teardown"])
    ap.add_argument("--site", default=DEFAULT_SITE, help="server-relative path of the site, e.g. /sites/FacilitiesLab")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if transport is None and not a.dry_run:
        token, host = os.environ.get("GRAPH_ACCESS_TOKEN"), os.environ.get("SHAREPOINT_HOST")
        if not token or not host:
            raise SystemExit("set SHAREPOINT_HOST and GRAPH_ACCESS_TOKEN first (see the README)")
        transport = http_transport(token)
    p = Prep(transport, host or "contoso.example", dry_run=a.dry_run, site_path=a.site)
    rc = {"check": check, "apply": apply, "teardown": teardown}[a.command](p)
    for line in p.log:
        print(line)
    return rc


if __name__ == "__main__":
    sys.exit(main())
