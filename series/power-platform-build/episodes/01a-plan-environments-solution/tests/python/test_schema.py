"""The shared schema: same file as the series copy, valid names and prefixes, and the part 1A components."""
import re

from conftest import BRAND_PATH, CANONICAL_BRAND, CANONICAL_SCHEMA, SCHEMA_PATH

EXPECTED_ENV_VARS = {
    "cpr_FinanceThreshold": ("Number", "10000"),
    "cpr_ThreeQuoteThreshold": ("Number", "2500"),
    "cpr_PriceTolerancePct": ("Number", "2"),
    "cpr_PortalBaseUrl": ("String", ""),
    "cpr_ProcurementTeamsChannel": ("String", ""),
}
PARTS = {"1a", "1b", "2a", "2b", "3a", "3b", "3c", "4a", "4b", "5", "6a", "6b", "7", "8a", "8b", "9", "10a", "10b"}
KEY_TYPES = {"text", "decimal", "whole", "date", "datetime", "choice"}


def test_schema_and_brand_are_the_series_copies():
    assert SCHEMA_PATH.read_bytes() == CANONICAL_SCHEMA.read_bytes()
    assert BRAND_PATH.read_bytes() == CANONICAL_BRAND.read_bytes()


def test_publisher_follows_the_rules_on_learn(schema):
    pub = schema["publisher"]
    assert re.fullmatch(r"[A-Za-z0-9]{2,8}", pub["prefix"]) and not pub["prefix"].lower().startswith("mscrm")
    assert 10000 <= pub["optionValuePrefix"] <= 99999
    assert re.fullmatch(r"[A-Za-z0-9_]+", pub["uniqueName"]) and re.fullmatch(r"[A-Za-z0-9_]+", schema["solution"]["uniqueName"])
    assert re.fullmatch(r"\d+\.\d+\.\d+\.\d+", schema["solution"]["version"])


def test_environment_variables(schema):
    # Part 1A creates these; later parts add their own (4A: the two approver variables), each with a description.
    got = {v["schemaName"]: (v["type"], v["default"]) for v in schema["environmentVariables"] if v["part"] == "1a"}
    assert got == EXPECTED_ENV_VARS
    assert all(v["description"] and v["schemaName"].startswith("cpr_") for v in schema["environmentVariables"])


def _all_options(schema):
    for c in schema["globalChoices"]:
        yield c["name"], c["options"]
    for t in schema["tables"]:
        for col in t["columns"]:
            if "options" in col:
                yield f"{t['logicalName']}.{col['logicalName']}", col["options"]


def test_every_choice_value_carries_the_option_value_prefix(schema):
    prefix = schema["publisher"]["optionValuePrefix"]
    for name, options in _all_options(schema):
        values = [v for _, v in options]
        assert values == list(range(prefix * 10000, prefix * 10000 + len(values))), name
        assert len({label for label, _ in options}) == len(options), name


def test_names_use_the_prefix_and_parts_are_known(schema):
    for t in schema["tables"]:
        assert t["part"] in PARTS
        if not t.get("standard"):
            assert t["logicalName"].startswith("cpr_") and t["schemaName"].lower() == t["logicalName"]
            assert t["ownership"] in {"OrgOwned", "UserOwned"} and t["description"]
        for c in t["columns"]:
            assert c["logicalName"].startswith("cpr_") and c["part"] in PARTS, c
    for r in schema["relationships"]:
        assert r["lookup"].startswith("cpr_") and r["lookupSchemaName"].lower() == r["lookup"]


def test_references_resolve(schema):
    tables = {t["logicalName"]: t for t in schema["tables"]}
    choices = {c["name"] for c in schema["globalChoices"]}
    rels = {r["name"]: r for r in schema["relationships"]}
    for t in schema["tables"]:
        for c in t["columns"]:
            if "globalChoice" in c:
                assert c["globalChoice"] in choices
            if c["type"] == "rollup":
                rel = rels[c["via"]]
                assert rel["referenced"] == t["logicalName"] and rel["referencing"] == c["source"]
                assert c["sourceColumn"] in {x["logicalName"] for x in tables[c["source"]]["columns"]}
    for r in schema["relationships"]:
        assert r["referenced"] in tables and r["referencing"] in tables
        assert r["behavior"] in {"Parental", "Referential", "RestrictDelete"}
    for k in schema["keys"]:
        cols = {c["logicalName"]: c["type"] for c in tables[k["table"]]["columns"]}
        assert all(cols[c] in KEY_TYPES for c in k["columns"]), k


def test_a_table_has_at_most_one_parental_relationship(schema):
    parental = [r["referencing"] for r in schema["relationships"] if r["behavior"] == "Parental"]
    assert len(parental) == len(set(parental))


def test_part_1a_builds_exactly_the_foundation(schema):
    tables = [t["logicalName"] for t in schema["tables"] if t["part"] == "1a"]
    assert tables == ["cpr_department", "cpr_costcentre"]
    assert [c["name"] for c in schema["globalChoices"] if c["part"] == "1a"] == ["cpr_site"]
    assert [r["name"] for r in schema["relationships"] if r["part"] == "1a"] == ["cpr_CostCentre_cpr_DepartmentId_cpr_Department"]
    cc = next(t for t in schema["tables"] if t["logicalName"] == "cpr_costcentre")
    assert [c["logicalName"] for c in cc["columns"] if c["part"] == "1a"] == ["cpr_code", "cpr_site", "cpr_annualbudget"]
    assert all(t["ownership"] == "OrgOwned" for t in schema["tables"] if t["part"] == "1a")


def test_money_is_decimal_so_formulas_work(schema):
    """Formula columns can't produce currency (Learn), so no column in the model is currency."""
    assert not any(c["type"] == "currency" for t in schema["tables"] for c in t["columns"])
