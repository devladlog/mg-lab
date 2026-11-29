"""Minimal Dataverse Web API client shared by the Contoso Procure scripts (standard library only, Python 3.10+).

It never signs in: the caller passes a bearer token (DATAVERSE_ACCESS_TOKEN). With plan=True nothing that changes data
is sent; every write is printed instead. Tests pass a fake transport, so no network is used there.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

API = "/api/data/v9.2/"


class DataverseError(Exception):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status = status
        self.body = body


def urllib_transport(method, url, headers, body):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers or {}), err.read()


def quote_key(value):
    """An alternate key value inside a URL: single quotes doubled, then percent-encoded."""
    return urllib.parse.quote(str(value).replace("'", "''"), safe="")


class DataverseClient:
    def __init__(self, env_url, token=None, transport=None, plan=False, out=print):
        self.base = env_url.rstrip("/") + API
        self.token = token if token is not None else os.environ.get("DATAVERSE_ACCESS_TOKEN", "")
        self.transport = transport or urllib_transport
        self.plan = plan
        self.out = out
        self.writes = []

    def _headers(self, extra=None):
        h = {"Accept": "application/json", "OData-MaxVersion": "4.0", "OData-Version": "4.0",
             "Content-Type": "application/json; charset=utf-8"}
        if self.token:
            h["Authorization"] = "Bearer " + self.token
        h.update(extra or {})
        return h

    def request(self, method, path, body=None, headers=None):
        url = path if path.startswith("http") else self.base + path
        url = url.replace(" ", "%20")   # $filter values contain spaces; urllib refuses them unencoded (found on the first real run)
        data = None if body is None else (body if isinstance(body, bytes) else json.dumps(body).encode("utf-8"))
        status, resp_headers, raw = self.transport(method, url, self._headers(headers), data)
        if status >= 400:
            raise DataverseError(status, raw.decode("utf-8", "replace"))
        text = raw.decode("utf-8") if raw else ""
        return status, resp_headers, (json.loads(text) if text.strip().startswith(("{", "[")) else text)

    def get(self, path):
        return self.request("GET", path)[2]

    def exists(self, path):
        try:
            self.get(path)
            return True
        except DataverseError as err:
            if err.status == 404:
                return False
            raise

    def write(self, method, path, body=None, solution=None, label="", name=""):
        """POST, PATCH or DELETE. In plan mode only prints the line and records it."""
        extra = {"MSCRM.SolutionUniqueName": solution} if solution else {}
        self.writes.append((method, path, label))
        if self.plan:
            self.out(f"{label:<13} {method:<7} {path}" + (f"  {name}" if name else ""))
            return None
        return self.request(method, path, body, extra)
