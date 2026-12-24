"""Create the Contoso Procure model from the schema file through the Dataverse Web API, idempotently.

  python cpr_provision.py --env-url https://contoso-dev.crm4.dynamics.com --part 1b                    (plan, sends nothing)
  python cpr_provision.py --env-url https://contoso-dev.crm4.dynamics.com --part 1b --apply            (creates)
  python cpr_provision.py --env-url ... --part 1b --include-manual --apply   (also what the episodes build step by step in the maker portal)

Every create carries the MSCRM.SolutionUniqueName header, so each component lands in ContosoProcure. Each component is
looked up first and skipped if it exists, so a second run creates nothing. Formula and rollup columns are never created
here: they are defined in the table designer (in the part 1B walkthrough) and travel with the solution after that.
The token comes from DATAVERSE_ACCESS_TOKEN; the script never signs in.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dv import DataverseClient, DataverseError  # noqa: E402

SCHEMA = Path(__file__).resolve().parents[1] / "schema" / "contosoprocure.schema.json"
PARTS = ["1a", "1b", "2a", "2b", "3a", "3b", "3c", "4a", "4b", "5", "6a", "6b", "7", "8a", "8b", "9", "10a", "10b"]
NS = "Microsoft.Dynamics.CRM."
OWNERSHIP = {"OrgOwned": "OrganizationOwned", "UserOwned": "UserOwned"}
ENV_VAR_TYPES = {"String": 100000000, "Number": 100000001, "Boolean": 100000002, "JSON": 100000003}
CASCADE = {
    "Parental": {"Assign": "Cascade", "Delete": "Cascade", "Reparent": "Cascade", "Share": "Cascade", "Unshare": "Cascade"},
    "Referential": {"Assign": "NoCascade", "Delete": "RemoveLink", "Reparent": "NoCascade", "Share": "NoCascade", "Unshare": "NoCascade"},
    "RestrictDelete": {"Assign": "NoCascade", "Delete": "Restrict", "Reparent": "NoCascade", "Share": "NoCascade", "Unshare": "NoCascade"},
}
CALCULATED = {"formula", "rollup"}


def label(text):
    return {"@odata.type": NS + "Label", "LocalizedLabels": [{"@odata.type": NS + "LocalizedLabel", "Label": text, "LanguageCode": 1033}]}


def options(pairs):
    return [{"Value": value, "Label": label(text)} for text, value in pairs]


def required(col):
    return {"Value": "ApplicationRequired" if col.get("required") else "None"}


def column_payload(col):
    """The attribute metadata for one schema column (formula and rollup columns are not created here)."""
    t = col["type"]
    base = {"SchemaName": col["logicalName"], "DisplayName": label(col["displayName"]), "RequiredLevel": required(col)}
    if t in ("text", "autonumber"):
        body = {"@odata.type": NS + "StringAttributeMetadata", "MaxLength": col.get("maxLength", 100), "FormatName": {"Value": "Text"}}
        if t == "autonumber":
            body["AutoNumberFormat"] = col["format"]
    elif t == "multiline":
        body = {"@odata.type": NS + "MemoAttributeMetadata", "MaxLength": col["maxLength"], "Format": "TextArea"}
    elif t == "decimal":
        body = {"@odata.type": NS + "DecimalAttributeMetadata", "Precision": col["precision"], "MinValue": col["min"], "MaxValue": col["max"]}
    elif t == "whole":
        body = {"@odata.type": NS + "IntegerAttributeMetadata", "Format": "None", "MinValue": col["min"], "MaxValue": col["max"]}
    elif t == "boolean":
        body = {"@odata.type": NS + "BooleanAttributeMetadata", "DefaultValue": bool(col.get("default", False)),
                "OptionSet": {"TrueOption": {"Value": 1, "Label": label("Yes")}, "FalseOption": {"Value": 0, "Label": label("No")}}}
    elif t in ("date", "datetime"):
        body = {"@odata.type": NS + "DateTimeAttributeMetadata", "Format": "DateOnly" if t == "date" else "DateAndTime",
                "DateTimeBehavior": {"Value": "DateOnly" if t == "date" else "UserLocal"}}
    elif t in ("choice", "multichoice"):
        body = {"@odata.type": NS + ("PicklistAttributeMetadata" if t == "choice" else "MultiSelectPicklistAttributeMetadata")}
        if "globalChoice" in col:
            body["GlobalOptionSet@odata.bind"] = f"/GlobalOptionSetDefinitions(Name='{col['globalChoice']}')"
        else:
            body["OptionSet"] = {"@odata.type": NS + "OptionSetMetadata", "IsGlobal": False, "OptionSetType": "Picklist",
                                 "Options": options(col["options"])}
        if "default" in col:
            body["DefaultFormValue"] = col["default"]
    elif t == "file":
        body = {"@odata.type": NS + "FileAttributeMetadata", "MaxSizeInKB": col["maxSizeKB"]}
    else:
        raise ValueError(f"{col['logicalName']}: type {t} is created in the designer, not by this script")
    return {**body, **base}


def table_payload(table):
    prim = table["primary"]
    return {"@odata.type": NS + "EntityMetadata", "SchemaName": table["schemaName"],
            "DisplayName": label(table["displayName"]), "DisplayCollectionName": label(table["pluralName"]),
            "Description": label(table["description"]), "OwnershipType": OWNERSHIP[table["ownership"]],
            "HasActivities": False, "HasNotes": False, "IsActivity": False,
            "Attributes": [{"@odata.type": NS + "StringAttributeMetadata", "SchemaName": prim["logicalName"], "IsPrimaryName": True,
                            "MaxLength": prim["maxLength"], "FormatName": {"Value": "Text"},
                            "DisplayName": label(prim["displayName"]), "RequiredLevel": {"Value": "ApplicationRequired"}}]}


def primary_key(table_name):
    return f"{table_name}id"


def relationship_payload(rel):
    cascade = dict(CASCADE[rel["behavior"]])
    cascade["Merge"] = "Cascade" if rel["referenced"] in ("account", "contact") else "NoCascade"
    cascade["RollupView"] = "NoCascade"
    return {"@odata.type": NS + "OneToManyRelationshipMetadata", "SchemaName": rel["name"],
            "ReferencedEntity": rel["referenced"], "ReferencedAttribute": primary_key(rel["referenced"]),
            "ReferencingEntity": rel["referencing"], "CascadeConfiguration": cascade,
            "Lookup": {"@odata.type": NS + "LookupAttributeMetadata", "SchemaName": rel["lookupSchemaName"],
                       "DisplayName": label(rel["lookupDisplayName"]), "RequiredLevel": {"Value": "None"}}}


def key_payload(key):
    return {"SchemaName": key["name"], "DisplayName": label(key["displayName"]), "KeyAttributes": key["columns"]}


class Provisioner:
    def __init__(self, client, schema, part, include_manual=False):
        self.c, self.s, self.part, self.manual = client, schema, part, include_manual
        self.sol = schema["solution"]["uniqueName"]
        self.skipped = []

    def bind_choice(self, body):
        """The Web API binds a global choice by its MetadataId (a Name key here fails with 'Guid should contain 32 digits')."""
        bind = body.get("GlobalOptionSet@odata.bind", "")
        if "(Name='" not in bind:
            return body
        name = bind.split("(Name='", 1)[1].split("'", 1)[0]
        try:
            mid = self.c.get(f"GlobalOptionSetDefinitions(Name='{name}')?$select=MetadataId")["MetadataId"]
        except DataverseError as err:
            if err.status != 404 or not self.c.plan:
                raise
            mid = f"<{name} id>"
        return {**body, "GlobalOptionSet@odata.bind": f"/GlobalOptionSetDefinitions({mid})"}

    def wanted(self, component):
        return component["part"] == self.part and (self.manual or not component.get("manual"))

    def create(self, exists_path, method_path, body, label_, name):
        if self.c.exists(exists_path):
            return False
        self.c.write("POST", method_path, body, solution=self.sol, label=label_, name=name)
        return True

    def foundation(self):
        """Publisher, solution and environment variables (part 1A clicks these; a new environment can script them)."""
        pub, sol = self.s["publisher"], self.s["solution"]
        if self.wanted(pub) and not self.c.get(f"publishers?$select=publisherid&$filter=uniquename eq '{pub['uniqueName']}'")["value"]:
            self.c.write("POST", "publishers", {"uniquename": pub["uniqueName"], "friendlyname": pub["displayName"],
                                                "customizationprefix": pub["prefix"],
                                                "customizationoptionvalueprefix": pub["optionValuePrefix"]},
                         label="Publisher", name=pub["uniqueName"])
        if self.wanted(sol) and not self.c.get(f"solutions?$select=solutionid&$filter=uniquename eq '{sol['uniqueName']}'")["value"]:
            found = [] if self.c.plan else self.c.get(
                f"publishers?$select=publisherid&$filter=uniquename eq '{pub['uniqueName']}'")["value"]
            pid = found[0]["publisherid"] if found else "<new publisher id>"
            self.c.write("POST", "solutions", {"uniquename": sol["uniqueName"], "friendlyname": sol["displayName"],
                                               "version": sol["version"], "publisherid@odata.bind": f"/publishers({pid})"},
                         label="Solution", name=sol["uniqueName"])
        existing = {d["schemaname"] for d in self.c.get(
            "environmentvariabledefinitions?$select=schemaname&$filter=startswith(schemaname,'cpr_')")["value"]}
        for v in self.s["environmentVariables"]:
            if self.wanted(v) and v["schemaName"] not in existing:
                body = {"schemaname": v["schemaName"], "displayname": v["displayName"], "description": v["description"],
                        "type": ENV_VAR_TYPES[v["type"]]}
                if v["default"]:
                    body["defaultvalue"] = v["default"]
                self.c.write("POST", "environmentvariabledefinitions", body, solution=self.sol, label="EnvVar", name=v["schemaName"])

    def model(self):
        for ch in self.s["globalChoices"]:
            if self.wanted(ch):
                body = {"@odata.type": NS + "OptionSetMetadata", "Name": ch["name"], "DisplayName": label(ch["displayName"]),
                        "IsGlobal": True, "OptionSetType": "Picklist", "Options": options(ch["options"])}
                self.create(f"GlobalOptionSetDefinitions(Name='{ch['name']}')", "GlobalOptionSetDefinitions", body, "Choice", ch["name"])
        for t in self.s["tables"]:
            if not t.get("standard") and self.wanted(t):
                self.create(f"EntityDefinitions(LogicalName='{t['logicalName']}')?$select=LogicalName", "EntityDefinitions",
                            table_payload(t), "Table", t["logicalName"])
        for t in self.s["tables"]:
            for col in t["columns"]:
                if col["part"] != self.part:
                    continue
                if col["type"] in CALCULATED:
                    self.skipped.append(f"{t['logicalName']}.{col['logicalName']} ({col['type']}: create it in the table designer)")
                    continue
                if col.get("manual") and not self.manual:
                    continue
                path = f"EntityDefinitions(LogicalName='{t['logicalName']}')/Attributes"
                self.create(f"{path}(LogicalName='{col['logicalName']}')?$select=LogicalName", path, self.bind_choice(column_payload(col)),
                            "Column", f"{t['logicalName']}.{col['logicalName']}")
        for rel in self.s["relationships"]:
            if self.wanted(rel):
                self.create(f"RelationshipDefinitions(SchemaName='{rel['name']}')?$select=SchemaName", "RelationshipDefinitions",
                            relationship_payload(rel), "Relationship", f"{rel['name']} (lookup {rel['lookup']})")
        for key in self.s["keys"]:
            if self.wanted(key):
                path = f"EntityDefinitions(LogicalName='{key['table']}')/Keys"
                self.create(f"{path}(LogicalName='{key['name']}')?$select=LogicalName", path, key_payload(key), "Key",
                            f"{key['name']} ({', '.join(key['columns'])})")

    def run(self, out=print):
        self.foundation()
        self.model()
        if self.c.writes:
            self.c.write("POST", "PublishAllXml", {}, label="Publish")
        for line in self.skipped:
            out(f"Manual        {line}")
        out(f"{len(self.c.writes)} requests {'planned' if self.c.plan else 'sent'} for part {self.part}")
        return self.c.writes


def offline_transport(method, url, headers, body):
    """--offline: plan as if the environment were empty, without any network call."""
    if method == "GET" and "?" in url and "(" not in url.split("/api/data/v9.2/", 1)[1].split("?", 1)[0]:
        return 200, {}, b'{"value": []}'
    return 404, {}, b'{"error": {"message": "offline"}}'


def main(argv=None, transport=None, out=print):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env-url", required=True)
    ap.add_argument("--part", default="1b", choices=PARTS)
    ap.add_argument("--include-manual", action="store_true", help="also create what the episode builds step by step in the maker portal")
    ap.add_argument("--apply", action="store_true", help="send the requests (default: print the plan)")
    ap.add_argument("--offline", action="store_true", help="plan against an empty environment without any network call")
    ap.add_argument("--schema", default=str(SCHEMA))
    a = ap.parse_args(argv)
    schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    if a.offline and a.apply:
        ap.error("--offline only plans")
    client = DataverseClient(a.env_url, transport=offline_transport if a.offline else transport, plan=not a.apply, out=out)
    if client.plan:
        out(f"Plan for solution {schema['solution']['uniqueName']} (publisher prefix {schema['publisher']['prefix']}), part {a.part}: nothing is sent.")
    try:
        Provisioner(client, schema, a.part, a.include_manual).run(out)
        return 0
    except DataverseError as err:
        out(f"ERROR {err}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
