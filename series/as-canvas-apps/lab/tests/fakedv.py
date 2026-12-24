"""An in-memory stand-in for the Dataverse Web API for the prepare scripts: $select, $filter (eq, ne, and,
startswith, contains), $top, POST, PATCH, DELETE. Every request is recorded so tests can assert on the plan."""
from __future__ import annotations

import itertools
import re
from urllib.parse import unquote


def key_of(entity_set: str) -> str:
    special = {"EntityDefinitions": "MetadataId"}
    return special.get(entity_set, entity_set[:-1] + "id")


class FakeDataverse:
    def __init__(self, tables: dict | None = None):
        self.tables: dict[str, list[dict]] = {k: [dict(r) for r in v] for k, v in (tables or {}).items()}
        self.ids = (f"00000000-0000-0000-0000-{n:012d}" for n in itertools.count(1))
        self.requests: list[tuple[str, str]] = []

    def __call__(self, method: str, path: str, body: dict | None):
        self.requests.append((method, path.split("?")[0]))
        m = re.fullmatch(r"(\w+)(?:\(([^)]*)\))?(?:\?(.*))?", path)
        entity_set, rid, query = m.groups()
        rows = self.tables.setdefault(entity_set, [])
        if method == "GET":
            return 200, {"value": self.query(rows, unquote(query or ""))}
        if method == "POST":
            row = dict(body)
            row[key_of(entity_set)] = next(self.ids)
            rows.append(row)
            return 201, row
        row = next(r for r in rows if r[key_of(entity_set)] == rid)
        if method == "DELETE":
            rows.remove(row)
            return 204, None
        if method in ("PATCH", "PUT"):
            row.update(body)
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
            part = part.strip()
            c = re.fullmatch(r"(contains|startswith)\((\w+),'(.*)'\)", part)
            if c:
                value = str(row.get(c.group(2), ""))
                if (c.group(3) not in value) if c.group(1) == "contains" else not value.startswith(c.group(3)):
                    return False
                continue
            e = re.fullmatch(r"(\w+) (eq|ne) (?:'(.*)'|(\S+))", part)
            if not e:
                raise AssertionError(f"filter not modelled: {part}")
            want = e.group(3).replace("''", "'") if e.group(3) is not None else e.group(4)
            v = row.get(e.group(1))
            v = str(v).lower() if isinstance(v, bool) else str(v)   # PPL-33: OData booleans are true/false
            if (v == want) != (e.group(2) == "eq"):
                return False
        return True
