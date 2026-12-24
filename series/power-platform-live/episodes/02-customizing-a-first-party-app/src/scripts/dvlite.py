"""Minimal Dataverse Web API client for the Power Platform Live prepare scripts (run before the demo, on your own machine).

The token comes from the DATAVERSE_ACCESS_TOKEN environment variable (az account get-access-token --resource <env url>,
signed in as Lab Admin); the environment URL from MG_SALES_URL or MG_DEV_URL. Neither is ever printed. The transport
is injectable so the tests run every request against an in-memory fake, with no tenant.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

Transport = Callable[[str, str, dict | None], tuple[int, Any]]


def http_transport(base_url: str, token: str) -> Transport:
    def send(method: str, path: str, body: dict | None) -> tuple[int, Any]:
        url = base_url.rstrip("/") + "/api/data/v9.2/" + path.lstrip("/")
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {token}", "Accept": "application/json", "Content-Type": "application/json",
            "OData-Version": "4.0", "OData-MaxVersion": "4.0", "Prefer": "return=representation"})
        try:
            with urllib.request.urlopen(req) as r:
                raw = r.read()
                return r.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read()
            return e.code, json.loads(raw) if raw else None
    return send


def from_environment(url_variable: str) -> Transport:
    base, token = os.environ.get(url_variable), os.environ.get("DATAVERSE_ACCESS_TOKEN")
    if not base or not token:
        raise SystemExit(f"set {url_variable} and DATAVERSE_ACCESS_TOKEN first (see the episode article)")
    return http_transport(base, token)


def quote_odata(value: str) -> str:
    return value.replace("'", "''")


class Dataverse:
    def __init__(self, send: Transport, dry_run: bool = False):
        self.send, self.dry_run, self.log = send, dry_run, []

    def get(self, path: str) -> Any:
        status, body = self.send("GET", path, None)
        if status >= 400:
            raise RuntimeError(f"GET {path.split('?')[0]} failed with {status}")
        return body

    def first(self, entity_set: str, filter_: str, select: str) -> dict | None:
        q = urllib.parse.quote(filter_, safe="='(),")
        rows = self.get(f"{entity_set}?$select={select}&$filter={q}&$top=1").get("value", [])
        return rows[0] if rows else None

    def all(self, entity_set: str, filter_: str, select: str) -> list[dict]:
        q = urllib.parse.quote(filter_, safe="='(),")
        return self.get(f"{entity_set}?$select={select}&$filter={q}").get("value", [])

    def write(self, method: str, path: str, body: dict | None, what: str) -> Any:
        self.log.append(f"{method} {path.split('?')[0]}  # {what}")
        if self.dry_run:
            return {"dry_run": True}
        status, resp = self.send(method, path, body)
        if status >= 400:
            raise RuntimeError(f"{method} {path.split('(')[0]} failed with {status}: {what}")
        return resp
