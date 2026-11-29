"""Shared paths, helpers and an in-memory fake of the few Dataverse Web API routes the scripts use. Nothing here goes
to the network: pac only packs and unpacks, and the scripts get the fake transport."""
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

import pytest

EPISODE = Path(__file__).resolve().parents[2]
SERIES = EPISODE.parents[1]
SRC = EPISODE / "src"
SCHEMA_PATH = SRC / "schema" / "contosoprocure.schema.json"
BRAND_PATH = SRC / "brand" / "brand.yaml"
CANONICAL_SCHEMA = SERIES / "solution" / "schema" / "contosoprocure.schema.json"
CANONICAL_BRAND = SERIES / "solution" / "brand" / "brand.yaml"
SOLUTION = SRC / "solution" / "ContosoProcure"
SCRIPTS = SRC / "scripts"
sys.path.insert(0, str(SCRIPTS))


@pytest.fixture(scope="session")
def schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


class Result:
    def __init__(self, completed):
        self.code = completed.returncode
        self.out = completed.stdout + completed.stderr

    def __repr__(self):
        return f"exit {self.code}\n{self.out}"


def run(*cmd, timeout=180, cwd=None):
    return Result(subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=timeout, cwd=cwd))


@pytest.fixture
def source_copy(tmp_path):
    target = tmp_path / "ContosoProcure"
    shutil.copytree(SOLUTION, target)
    return target


class FakeDataverse:
    """Answers GET publishers/solutions/environmentvariabledefinitions with $filter, GlobalOptionSetDefinitions(Name=),
    EntityDefinitions(LogicalName=) and its /Attributes, and records every write."""

    def __init__(self):
        self.publishers, self.solutions, self.envvars, self.choices, self.entities = [], [], [], set(), {}
        self.calls = []

    @classmethod
    def built_up_to(cls, schema, part_set):
        fake = cls()
        pub, sol = schema["publisher"], schema["solution"]
        fake.publishers.append({"uniquename": pub["uniqueName"], "customizationprefix": pub["prefix"],
                                "customizationoptionvalueprefix": pub["optionValuePrefix"],
                                "publisherid": "00000000-0000-0000-0000-000000000001"})
        fake.solutions.append({"uniquename": sol["uniqueName"], "version": sol["version"],
                               "solutionid": "00000000-0000-0000-0000-000000000002"})
        types = {"String": 100000000, "Number": 100000001}
        for i, v in enumerate(schema["environmentVariables"]):
            if v["part"] in part_set:
                fake.envvars.append({"schemaname": v["schemaName"], "defaultvalue": v["default"] or None,
                                     "type": types[v["type"]],
                                     "environmentvariabledefinitionid": f"00000000-0000-0000-0000-0000000001{i:02d}"})
        fake.choices = {c["name"] for c in schema["globalChoices"] if c["part"] in part_set}
        for t in schema["tables"]:
            cols = {c["logicalName"] for c in t["columns"] if c["part"] in part_set}
            if t["part"] in part_set or t.get("standard"):
                prim = t.get("primary", {}).get("logicalName")
                fake.entities[t["logicalName"]] = cols | ({prim} if prim else set())
        for r in schema["relationships"]:
            if r["part"] in part_set and r["referencing"] in fake.entities:
                fake.entities[r["referencing"]].add(r["lookup"])
        return fake

    def __call__(self, method, url, headers, body):
        path = urllib.parse.unquote(url.split("/api/data/v9.2/", 1)[1])
        self.calls.append((method, path))
        if method != "GET":
            return 204, {}, b""

        def ok(obj):
            return 200, {}, json.dumps(obj).encode()

        m = re.match(r"(publishers|solutions)\?.*uniquename eq '([^']+)'", path)
        if m:
            rows = self.publishers if m.group(1) == "publishers" else self.solutions
            return ok({"value": [r for r in rows if r["uniquename"] == m.group(2)]})
        if path.startswith("environmentvariabledefinitions?"):
            return ok({"value": self.envvars})
        m = re.match(r"GlobalOptionSetDefinitions\(Name='([^']+)'\)", path)
        if m:
            return ok({"Name": m.group(1)}) if m.group(1) in self.choices else (404, {}, b'{"error":{}}')
        m = re.match(r"EntityDefinitions\(LogicalName='([^']+)'\)(/Attributes)?", path)
        if m:
            if m.group(1) not in self.entities:
                return 404, {}, b'{"error":{}}'
            if m.group(2):
                return ok({"value": [{"LogicalName": a} for a in sorted(self.entities[m.group(1)])]})
            return ok({"LogicalName": m.group(1)})
        return 404, {}, b'{"error":{"message":"not faked"}}'
