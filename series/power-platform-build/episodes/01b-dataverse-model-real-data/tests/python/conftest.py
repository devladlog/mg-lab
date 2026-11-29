"""Shared paths and an in-memory fake of the Dataverse Web API routes the 1B scripts use (metadata lookups and
creates, $batch upserts). Nothing goes to the network."""
import json
import re
import sys
import urllib.parse
from pathlib import Path

import pytest

EPISODE = Path(__file__).resolve().parents[2]
SERIES = EPISODE.parents[1]
SRC = EPISODE / "src"
SCHEMA_PATH = SRC / "schema" / "contosoprocure.schema.json"
CANONICAL_SCHEMA = SERIES / "solution" / "schema" / "contosoprocure.schema.json"
BRAND_PATH = SRC / "brand" / "brand.yaml"
CANONICAL_BRAND = SERIES / "solution" / "brand" / "brand.yaml"
PART_1A = SERIES / "episodes" / "01a-plan-environments-solution"
SCRIPTS = SRC / "scripts"
SEED = SRC / "seed"
DATA = SEED / "data"
URL = "https://contoso-dev.crm4.dynamics.com"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SEED))


@pytest.fixture(scope="session")
def schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


class FakeDataverse:
    """Keeps tables (with attributes and keys), relationships and global choices; POSTs to the metadata collections
    add to them, so a second provisioning run can see the first. $batch answers 204 for every part, or a given status
    for parts whose URL contains a marker."""

    def __init__(self, schema=None, built=()):
        self.entities, self.relationships, self.choices, self.keys = {}, set(), set(), {}
        self.publishers, self.solutions, self.envvars, self.users = [], [], [], {}
        self.calls, self.batches, self.fail_marker, self.key_status = [], [], None, "Active"
        self.roles = {"Basic User": "00000000-0000-0000-0000-0000000000b1"}
        self.user_roles = {}
        for std in ("account", "contact", "systemuser"):
            self.entities[std] = set()
        if schema:
            self._build(schema, set(built))

    def _build(self, schema, parts):
        pub, sol = schema["publisher"], schema["solution"]
        if "1a" in parts:
            self.publishers.append({"uniquename": pub["uniqueName"], "publisherid": "00000000-0000-0000-0000-000000000001"})
            self.solutions.append({"uniquename": sol["uniqueName"], "solutionid": "00000000-0000-0000-0000-000000000002"})
            self.envvars = [{"schemaname": v["schemaName"]} for v in schema["environmentVariables"]]
        self.choices |= {c["name"] for c in schema["globalChoices"] if c["part"] in parts}
        for t in schema["tables"]:
            if t["part"] in parts or t.get("standard"):
                self.entities.setdefault(t["logicalName"], set())
                self.entities[t["logicalName"]] |= {c["logicalName"] for c in t["columns"] if c["part"] in parts}
        for r in schema["relationships"]:
            if r["part"] in parts:
                self.relationships.add(r["name"])
                self.entities[r["referencing"]].add(r["lookup"])
        for k in schema["keys"]:
            if k["part"] in parts:
                self.keys.setdefault(k["table"], set()).add(k["name"])

    def __call__(self, method, url, headers, body):
        path = urllib.parse.unquote(url.split("/api/data/v9.2/", 1)[1])
        self.calls.append((method, path, headers, body))

        def ok(obj, status=200):
            return status, {}, json.dumps(obj).encode()

        missing = (404, {}, b'{"error":{"message":"not found"}}')
        if method == "POST" and path == "roles":
            name = json.loads(body)["name"]
            self.roles[name] = f"00000000-0000-0000-0000-{len(self.roles):012d}"
            return 204, {}, b""
        m = re.match(r"systemusers\(([^)]+)\)/systemuserroles_association/\$ref$", path)
        if method == "POST" and m:
            rid = json.loads(body)["@odata.id"].rsplit("(", 1)[1].rstrip(")")
            name = next(n for n, i in self.roles.items() if i == rid)
            self.user_roles.setdefault(m.group(1), set()).add(name)
            return 204, {}, b""
        if method == "POST" and "AddPrivilegesRole" in path:
            return 204, {}, b""
        if method == "POST":
            data = json.loads(body) if body and path != "$batch" else {}
            if path == "$batch":
                self.batches.append(body.decode("utf-8"))
                out = []
                for line in body.decode("utf-8").splitlines():
                    if line.startswith("PATCH "):
                        bad = self.fail_marker and self.fail_marker in line
                        out.append("HTTP/1.1 400 Bad Request" if bad else "HTTP/1.1 204 No Content")
                return 200, {}, "\r\n".join(out).encode()
            if path == "EntityDefinitions":
                self.entities[data["SchemaName"].lower()] = {data["Attributes"][0]["SchemaName"]}
            elif path == "GlobalOptionSetDefinitions":
                self.choices.add(data["Name"])
            elif path == "RelationshipDefinitions":
                self.relationships.add(data["SchemaName"])
                self.entities[data["ReferencingEntity"]].add(data["Lookup"]["SchemaName"].lower())
            else:
                m = re.match(r"EntityDefinitions\(LogicalName='([^']+)'\)/(Attributes|Keys)$", path)
                if m and m.group(2) == "Attributes":
                    self.entities[m.group(1)].add(data["SchemaName"].lower())
                elif m:
                    self.keys.setdefault(m.group(1), set()).add(data["SchemaName"].lower())
            return 204, {}, b""
        if method != "GET":
            return 204, {}, b""
        m = re.match(r"(publishers|solutions)\?.*uniquename eq '([^']+)'", path)
        if m:
            rows = self.publishers if m.group(1) == "publishers" else self.solutions
            return ok({"value": [r for r in rows if r["uniquename"] == m.group(2)]})
        if path.startswith("environmentvariabledefinitions?"):
            return ok({"value": self.envvars})
        if path.startswith("businessunits?"):
            return ok({"value": [{"businessunitid": "00000000-0000-0000-0000-0000000000bb"}]})
        m = re.match(r"roles\?.*name eq '(.+?)' and _businessunitid_value", path)
        if m:
            name = m.group(1).replace("''", "'")
            return ok({"value": [{"roleid": self.roles[name]}] if name in self.roles else []})
        if path.startswith("RetrieveRolePrivilegesRole("):
            return ok({"RolePrivileges": [{"PrivilegeId": "00000000-0000-0000-0000-0000000000c1", "PrivilegeName": "prvReadUser",
                                           "Depth": "Global", "BusinessUnitId": "00000000-0000-0000-0000-0000000000bb"}]})
        m = re.match(r"privileges\?.*name eq '([^']+)'", path)
        if m:
            return ok({"value": [{"privilegeid": "00000000-0000-0000-0000-0000000000d1", "name": m.group(1)}]})
        m = re.match(r"systemusers\(([^)]+)\)/systemuserroles_association", path)
        if m:
            return ok({"value": [{"name": n} for n in sorted(self.user_roles.get(m.group(1), set()))]})
        m = re.match(r"systemusers\?.*domainname eq '([^']+)'", path)
        if m:
            uid = self.users.get(m.group(1))
            return ok({"value": [{"systemuserid": uid, "azureactivedirectoryobjectid": "11111111-" + uid[9:]}] if uid else []})
        m = re.match(r"GlobalOptionSetDefinitions\(Name='([^']+)'\)", path)
        if m:
            mid = "00000000-0000-0000-0000-%012d" % (sum(map(ord, m.group(1))))
            return ok({"Name": m.group(1), "MetadataId": mid}) if m.group(1) in self.choices else missing
        m = re.match(r"RelationshipDefinitions\(SchemaName='([^']+)'\)", path)
        if m:
            return ok({"SchemaName": m.group(1)}) if m.group(1) in self.relationships else missing
        m = re.match(r"EntityDefinitions\(LogicalName='([^']+)'\)(?:/(Attributes|Keys)(?:\(LogicalName='([^']+)'\))?)?(\?.*)?$", path)
        if m:
            table, sub, name, query = m.groups()
            if table not in self.entities:
                return missing
            if sub == "Attributes":
                if name:
                    return ok({"LogicalName": name}) if name in self.entities[table] else missing
                return ok({"value": [{"LogicalName": a} for a in sorted(self.entities[table])]})
            if sub == "Keys":
                names = self.keys.get(table, set())
                if name:
                    return ok({"LogicalName": name}) if name in names else missing
                return ok({"value": [{"LogicalName": k, "EntityKeyIndexStatus": self.key_status} for k in sorted(names)]})
            if query and "EntitySetName" in query:
                return ok({"EntitySetName": table + "s"})
            return ok({"LogicalName": table})
        return 404, {}, b'{"error":{"message":"not faked"}}'
