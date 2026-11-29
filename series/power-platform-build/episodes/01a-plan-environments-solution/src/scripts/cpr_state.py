"""Compare an environment with the Contoso Procure schema, or reset what one part built (for a clean retake).

  python cpr_state.py show  --env-url https://contoso-dev.crm4.dynamics.com --part 1a
  python cpr_state.py reset --env-url https://contoso-dev.crm4.dynamics.com --part 1a          (plan only)
  python cpr_state.py reset --env-url https://contoso-dev.crm4.dynamics.com --part 1a --yes    (deletes)

The token comes from DATAVERSE_ACCESS_TOKEN (az account get-access-token --resource <env url>). Reads only, except
reset --yes. Exit code 0 when the state matches, 1 when something is missing or wrong.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dv import DataverseClient, DataverseError  # noqa: E402

SCHEMA = Path(__file__).resolve().parents[1] / "schema" / "contosoprocure.schema.json"
PARTS = ["1a", "1b", "2a", "2b", "3a", "3b", "3c", "4a", "4b", "5", "6a", "6b", "7", "8a", "8b", "9", "10a", "10b"]
ENV_VAR_TYPES = {"String": 100000000, "Number": 100000001, "Boolean": 100000002, "JSON": 100000003}


def load_schema(path=SCHEMA):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def upto(part):
    """Every part up to and including this one."""
    return set(PARTS[: PARTS.index(part) + 1])


def expected(schema, part):
    """What must exist after `part`: publisher, solution, env vars, choices, tables with their columns, relationships."""
    want = upto(part)
    tables = []
    for t in schema["tables"]:
        cols = [c["logicalName"] for c in t["columns"] if c["part"] in want]
        if t["part"] in want or cols:
            tables.append((t["logicalName"], t.get("standard", False), cols))
    return {
        "env_vars": [v for v in schema["environmentVariables"] if v["part"] in want],
        "choices": [c["name"] for c in schema["globalChoices"] if c["part"] in want],
        "tables": tables,
        "lookups": [(r["referencing"], r["lookup"]) for r in schema["relationships"] if r["part"] in want],
    }


def check(client, schema, part, out=print):
    problems = []

    def report(ok, text):
        out(("OK      " if ok else "MISSING ") + text)
        if not ok:
            problems.append(text)

    pub = schema["publisher"]
    rows = client.get(f"publishers?$select=uniquename,customizationprefix,customizationoptionvalueprefix"
                      f"&$filter=uniquename eq '{pub['uniqueName']}'")["value"]
    report(bool(rows), f"publisher {pub['uniqueName']}")
    if rows:
        report(rows[0]["customizationprefix"] == pub["prefix"], f"publisher prefix {pub['prefix']}")
        report(rows[0]["customizationoptionvalueprefix"] == pub["optionValuePrefix"],
               f"choice value prefix {pub['optionValuePrefix']}")
    sol = schema["solution"]
    rows = client.get(f"solutions?$select=uniquename,version&$filter=uniquename eq '{sol['uniqueName']}'")["value"]
    report(bool(rows), f"solution {sol['uniqueName']}")

    exp = expected(schema, part)
    defs = {d["schemaname"]: d for d in client.get(
        "environmentvariabledefinitions?$select=schemaname,defaultvalue,type&$filter=startswith(schemaname,'cpr_')")["value"]}
    for v in exp["env_vars"]:
        d = defs.get(v["schemaName"])
        ok = bool(d) and d.get("type") == ENV_VAR_TYPES[v["type"]] and (d.get("defaultvalue") or "") == v["default"]
        report(ok, f"environment variable {v['schemaName']} = {v['default'] or '(no default)'}")
    for name in exp["choices"]:
        report(client.exists(f"GlobalOptionSetDefinitions(Name='{name}')"), f"choice {name}")
    for logical, standard, cols in exp["tables"]:
        if not standard:
            if not client.exists(f"EntityDefinitions(LogicalName='{logical}')?$select=LogicalName"):
                report(False, f"table {logical}")
                continue
            report(True, f"table {logical}")
        attrs = {a["LogicalName"] for a in client.get(
            f"EntityDefinitions(LogicalName='{logical}')/Attributes?$select=LogicalName")["value"]}
        for col in cols:
            report(col in attrs, f"column {logical}.{col}")
        for referencing, lookup in exp["lookups"]:
            if referencing == logical:
                report(lookup in attrs, f"lookup {logical}.{lookup}")
    out(f"{len(problems)} missing" if problems else f"state matches the schema up to part {part}")
    return problems


def reset(client, schema, part, out=print):
    """Delete what `part` (only that part) created, newest first: its columns on older tables, its tables, choices,
    variables, solution and publisher. Standard tables are never deleted, only the columns a part added to them."""
    for t in schema["tables"]:
        if t["part"] == part and not t.get("standard"):
            continue
        cols = [c["logicalName"] for c in t["columns"] if c["part"] == part]
        if cols and client.exists(f"EntityDefinitions(LogicalName='{t['logicalName']}')?$select=LogicalName"):
            attrs = {a["LogicalName"] for a in client.get(
                f"EntityDefinitions(LogicalName='{t['logicalName']}')/Attributes?$select=LogicalName")["value"]}
            for col in reversed(cols):
                if col in attrs:
                    client.write("DELETE", f"EntityDefinitions(LogicalName='{t['logicalName']}')/Attributes(LogicalName='{col}')",
                                 label="Column")
    own = [t for t in schema["tables"] if t["part"] == part and not t.get("standard")]
    for t in reversed(own):
        if client.exists(f"EntityDefinitions(LogicalName='{t['logicalName']}')?$select=LogicalName"):
            client.write("DELETE", f"EntityDefinitions(LogicalName='{t['logicalName']}')", label="Table")
    for c in schema["globalChoices"]:
        if c["part"] == part and client.exists(f"GlobalOptionSetDefinitions(Name='{c['name']}')"):
            client.write("DELETE", f"GlobalOptionSetDefinitions(Name='{c['name']}')", label="Choice")
    names = [v["schemaName"] for v in schema["environmentVariables"] if v["part"] == part]
    if names:
        defs = client.get("environmentvariabledefinitions?$select=schemaname,environmentvariabledefinitionid"
                          "&$filter=startswith(schemaname,'cpr_')")["value"]
        for d in defs:
            if d["schemaname"] in names:
                client.write("DELETE", f"environmentvariabledefinitions({d['environmentvariabledefinitionid']})",
                             label="EnvVar")
    if schema["solution"]["part"] == part:
        for s in client.get(f"solutions?$select=solutionid&$filter=uniquename eq '{schema['solution']['uniqueName']}'")["value"]:
            client.write("DELETE", f"solutions({s['solutionid']})", label="Solution")
    if schema["publisher"]["part"] == part:
        for p in client.get(f"publishers?$select=publisherid&$filter=uniquename eq '{schema['publisher']['uniqueName']}'")["value"]:
            client.write("DELETE", f"publishers({p['publisherid']})", label="Publisher")
    out(f"{len(client.writes)} deletes {'planned' if client.plan else 'sent'} for part {part}")
    return client.writes


def main(argv=None, transport=None, out=print):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["show", "reset"])
    ap.add_argument("--env-url", required=True)
    ap.add_argument("--part", default="1a", choices=PARTS)
    ap.add_argument("--yes", action="store_true", help="reset: really delete (default prints the plan)")
    ap.add_argument("--schema", default=str(SCHEMA))
    a = ap.parse_args(argv)
    schema = load_schema(a.schema)
    client = DataverseClient(a.env_url, transport=transport, plan=(a.command == "reset" and not a.yes), out=out)
    try:
        if a.command == "show":
            return 1 if check(client, schema, a.part, out) else 0
        reset(client, schema, a.part, out)
        return 0
    except DataverseError as err:
        out(f"ERROR {err}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
