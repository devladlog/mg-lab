"""An in-memory stand-in for the Dataverse Web API: enough OData ($select, $filter with eq/and/contains, $top) for the
prepare scripts, plus the two actions they call. Every request is recorded so tests can assert on the plan."""
from __future__ import annotations

import itertools
import re
from urllib.parse import unquote

KEYS = {"uomschedules": "uomscheduleid", "uoms": "uomid", "products": "productid", "pricelevels": "pricelevelid",
        "productpricelevels": "productpricelevelid", "leads": "leadid", "opportunities": "opportunityid",
        "quotes": "quoteid", "salesorders": "salesorderid", "invoices": "invoiceid", "accounts": "accountid",
        "organizations": "organizationid", "transactioncurrencies": "transactioncurrencyid",
        "publishers": "publisherid", "solutions": "solutionid", "EntityDefinitions": "MetadataId", "tasks": "activityid"}


class FakeDataverse:
    def __init__(self, tables: dict | None = None, product_state_on_create: int = 0):
        self.tables = {k: [] for k in KEYS}
        for k, rows in (tables or {}).items():
            self.tables[k] = [dict(r) for r in rows]
        self.ids = (f"00000000-0000-0000-0000-{n:012d}" for n in itertools.count(1))
        self.requests: list[tuple[str, str]] = []
        self.product_state_on_create = product_state_on_create

    def __call__(self, method: str, path: str, body: dict | None):
        self.requests.append((method, path.split("?")[0]))
        m = re.fullmatch(r"(\w+)(?:\(([^)]*)\))?(?:/Microsoft\.Dynamics\.CRM\.(\w+))?(?:\?(.*))?", path)
        entity_set, rid, action, query = m.groups()
        if action == "PublishProductHierarchy":
            self.row(entity_set, rid)["statecode"] = 0
            return 204, None
        if method == "GET":
            return 200, {"value": self.query(entity_set, unquote(query or ""))}
        if method == "POST":
            row = {k: v for k, v in body.items() if "@odata.bind" not in k}
            for k, v in body.items():
                if k.endswith("@odata.bind"):
                    row[f"_{k.split('@')[0]}_value"] = re.search(r"\(([^)]*)\)", v).group(1)
            row[KEYS[entity_set]] = next(self.ids)
            if entity_set == "products":
                row.setdefault("statecode", self.product_state_on_create)
            if entity_set == "uomschedules":
                self.tables["uoms"].append({"uomid": next(self.ids), "name": body["baseuomname"], "_uomscheduleid_value": row["uomscheduleid"]})
            self.tables[entity_set].append(row)
            return 201, row
        if method == "DELETE":
            self.tables[entity_set].remove(self.row(entity_set, rid))
            return 204, None
        if method in ("PATCH", "PUT"):
            self.row(entity_set, rid).update(body)
            return 204, None
        raise AssertionError(f"unexpected {method} {path}")

    def row(self, entity_set, rid):
        return next(r for r in self.tables[entity_set] if r[KEYS[entity_set]] == rid)

    def query(self, entity_set, query):
        params = dict(p.split("=", 1) for p in query.split("&") if p)
        rows = self.tables[entity_set]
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
            n = re.fullmatch(r"(\w+) ne null", part)
            if n:
                if row.get(n.group(1)) is None:
                    return False
                continue
            e = re.fullmatch(r"(\w+) eq (?:'(.*)'|(\S+))", part)
            if not e:
                raise AssertionError(f"filter not modelled: {part}")
            want = e.group(2).replace("''", "'") if e.group(2) is not None else e.group(3)
            if str(row.get(e.group(1))) != want:
                return False
        return True
