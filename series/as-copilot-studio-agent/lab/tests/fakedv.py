"""In-memory stand-in for the parts of the Dataverse Web API that asa_lab.py uses: GET with $select/$filter
(eq on strings, numbers and ids, joined with 'and'), $top; POST to a collection (ids, and the VR-#### autonumber of
contoso_vendorrequests, which starts at 1000 like Dataverse); the SetAutoNumberSeed action; DELETE by id.
Every request is recorded, so the tests can assert the plan. No network."""
from __future__ import annotations

import itertools
import re
from urllib.parse import unquote

KEYS = {"publishers": "publisherid", "solutions": "solutionid", "solutioncomponents": "solutioncomponentid",
        "contoso_vendorrequests": "contoso_vendorrequestid", "bots": "botid", "EntityDefinitions": "MetadataId"}


class FakeDataverse:
    def __init__(self, tables: dict | None = None, table_exists: bool = True):
        self.tables = {k: [dict(r) for r in v] for k, v in (tables or {}).items()}
        if table_exists:
            self.tables.setdefault("EntityDefinitions", []).append({"LogicalName": "contoso_vendorrequest", "MetadataId": "m1"})
        self.ids = (f"00000000-0000-0000-0000-{n:012d}" for n in itertools.count(1))
        self.next_number = 1000
        self.requests: list[tuple[str, str]] = []

    def __call__(self, method: str, path: str, body: dict | None):
        self.requests.append((method, path.split("?")[0]))
        if method == "POST" and path == "SetAutoNumberSeed":
            assert body["EntityName"] == "contoso_vendorrequest" and body["AttributeName"] == "contoso_requestnumber"
            self.next_number = int(body["Value"])
            return 204, None
        m = re.fullmatch(r"(\w+)(?:\(([^)]*)\))?(?:\?(.*))?", path)
        entity_set, rid, query = m.groups()
        rows = self.tables.setdefault(entity_set, [])
        key = KEYS.get(entity_set, entity_set[:-1] + "id")
        if method == "GET" and rid is None:
            return 200, {"value": self.query(rows, unquote(query or ""))}
        if method == "POST" and rid is None:
            row = dict(body)
            row[key] = next(self.ids)
            if entity_set == "contoso_vendorrequests":
                row["contoso_requestnumber"] = f"VR-{self.next_number:04d}"
                self.next_number += 1
            if entity_set == "solutions":
                row["_publisherid_value"] = row.pop("publisherid@odata.bind")[len("/publishers("):-1]
            rows.append(row)
            return 201, row
        if method == "DELETE":
            row = next(r for r in rows if r[key] == rid)
            rows.remove(row)
            return 204, None
        raise AssertionError(f"unexpected {method} {path}")

    def query(self, rows, query):
        params = dict(p.split("=", 1) for p in query.split("&") if p)
        if "$filter" in params:
            rows = [r for r in rows if self.matches(r, params["$filter"])]
        if "$top" in params:
            rows = rows[: int(params["$top"])]
        return [dict(r) for r in rows]

    @staticmethod
    def matches(row, expr):
        for part in expr.split(" and "):
            e = re.fullmatch(r"(\w+) eq (?:'(.*)'|(\S+))", part.strip())
            assert e, f"filter not supported by the fake: {part}"
            field, text, other = e.groups()
            want = text.replace("''", "'") if text is not None else other
            if str(row.get(field)) != str(want):
                return False
        return True
