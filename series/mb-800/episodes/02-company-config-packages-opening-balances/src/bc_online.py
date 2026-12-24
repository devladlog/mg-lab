#!/usr/bin/env python3
"""Read-only Business Central online API v2.0 client for the MB-800 lab (your trial, delegated token).

Learn (API endpoint structure): https://api.businesscentral.dynamics.com/v2.0/{environment name}/api/v2.0/{endpoint},
optionally with the tenant's Microsoft Entra ID before the environment name. Learn (web services authentication): web
service access keys aren't supported online, so calls carry an OAuth access token.

Environment (never printed):
  BC_TOKEN        access token for Business Central (src/get_token.py: you sign in with a device code)
  BC_ENVIRONMENT  environment name (default Production)
  BC_TENANT       optional tenant segment

CLI (prints names and numbers only, never a URL, an id or the token):
  python src/bc_online.py companies
  python src/bc_online.py customers --company "Contoso Office Supply" --top 10
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from typing import Any, Callable, Dict, Iterator, List, Optional
from urllib.parse import quote

import requests

BASE = "https://api.businesscentral.dynamics.com/v2.0"


class BcError(Exception):
    pass


class BcOnline:
    def __init__(self, token: str, environment: str = "Production", tenant: Optional[str] = None, *,
                 session: Optional[requests.Session] = None, max_retries: int = 4,
                 sleep: Callable[[float], None] = time.sleep, timeout: float = 60):
        if not token:
            raise BcError("BC_TOKEN is empty: get a token with src/get_token.py")
        seg = f"{tenant}/" if tenant else ""
        self.root = f"{BASE}/{seg}{quote(environment)}/api/v2.0"
        self._auth = "Bearer " + token
        self.session = session or requests.Session()
        self.max_retries, self._sleep, self.timeout = max_retries, sleep, timeout

    def url(self, company_id: Optional[str], entity: str, *, select: Optional[List[str]] = None,
            orderby: Optional[str] = None, top: Optional[int] = None) -> str:
        parts = []
        if select:
            parts.append("$select=" + ",".join(select))
        if orderby:
            parts.append("$orderby=" + quote(orderby, safe=","))
        if top:
            parts.append(f"$top={int(top)}")
        path = f"companies({company_id})/{entity}" if company_id else entity
        return f"{self.root}/{path}" + ("?" + "&".join(parts) if parts else "")

    def get(self, url: str) -> Dict[str, Any]:
        headers = {"Authorization": self._auth, "Accept": "application/json"}
        for attempt in range(self.max_retries + 1):
            r = self.session.request("GET", url, headers=headers, timeout=self.timeout)
            if r.status_code in (429, 503) and attempt < self.max_retries:
                self._sleep(float(r.headers.get("Retry-After") or 2 ** attempt))
                continue
            if r.status_code == 401:
                raise BcError("HTTP 401: the token was refused or expired; get a new one with src/get_token.py")
            if r.status_code >= 400:
                raise BcError(f"HTTP {r.status_code}: the API refused the request (check the environment name and permissions)")
            return r.json()
        raise BcError("the API kept answering 429/503")  # pragma: no cover

    def get_all(self, url: str) -> Iterator[Dict[str, Any]]:
        while url:
            page = self.get(url)
            yield from page.get("value", [])
            url = page.get("@odata.nextLink")

    def companies(self) -> List[Dict[str, Any]]:
        return list(self.get_all(self.url(None, "companies")))

    def company_id(self, name: str) -> str:
        for c in self.companies():
            if name in (c.get("name"), c.get("displayName")):
                return c["id"]
        raise BcError(f"company {name!r} not found in this environment")


def from_env(**kw) -> BcOnline:
    return BcOnline(os.environ.get("BC_TOKEN", ""), os.environ.get("BC_ENVIRONMENT") or "Production",
                    os.environ.get("BC_TENANT") or None, **kw)


def main(argv: Optional[List[str]] = None, api: Optional[BcOnline] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("companies")
    c = sub.add_parser("customers")
    c.add_argument("--company", default="Contoso Office Supply")
    c.add_argument("--top", type=int, default=10)
    args = ap.parse_args(argv)
    try:
        api = api or from_env()
        if args.cmd == "companies":
            names = sorted(x.get("name", "") for x in api.companies())
            print(f"{len(names)} compan{'y' if len(names) == 1 else 'ies'} in this environment")
            for n in names:
                print("  " + n)
        else:
            cid = api.company_id(args.company)
            rows = list(api.get_all(api.url(cid, "customers", select=["number", "displayName"], orderby="number", top=args.top)))
            print(f"{len(rows)} customer(s) in {args.company}")
            for r in rows:
                print(f"  {r.get('number', ''):8} {r.get('displayName', '')}")
    except BcError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
