"""generated-names.yaml (what the Sales Trial generated on 24 Nov 2026) agrees with the specification: the option values
start with the publisher's choice value prefix and count up in the order of the spec's options, the schema names are
the spec's logical names with their case, and the relationship schema name follows the portal's pattern."""
import yaml

from conftest import SRC

SPEC = yaml.safe_load((SRC / "customization" / "contososaleslab.yaml").read_text(encoding="utf-8"))
GEN = yaml.safe_load((SRC / "customization" / "generated-names.yaml").read_text(encoding="utf-8"))


def spec_columns():
    cols = {c["logicalName"]: c for c in SPEC["newColumns"]["opportunity"]}
    for t in SPEC["newTables"]:
        cols.update({c["logicalName"]: c for c in t["columns"]})
        cols[t["primaryColumn"]["logicalName"]] = t["primaryColumn"]
    return cols


def test_publisher_matches_the_spec():
    assert GEN["publisher"]["uniqueName"] == SPEC["publisher"]["uniqueName"]
    assert GEN["publisher"]["prefix"] == SPEC["publisher"]["prefix"]
    assert 10000 <= GEN["publisher"]["choiceValuePrefix"] <= 99999


def test_option_values_come_from_the_choice_value_prefix_in_spec_order():
    base = GEN["publisher"]["choiceValuePrefix"] * 10000
    cols = spec_columns()
    for name, values in GEN["optionValues"].items():
        if cols[name]["type"] == "yesno":
            assert values == {"No": 0, "Yes": 1}
            continue
        assert list(values) == cols[name]["options"], name
        assert list(values.values()) == [base + i for i in range(len(values))], name


def test_schema_names_are_the_logical_names_with_case():
    cols = spec_columns()
    tables = {t["logicalName"] for t in SPEC["newTables"]}
    assert set(GEN["schemaNames"]) == set(cols) | tables
    for logical, schema in GEN["schemaNames"].items():
        assert schema.lower() == logical and schema.startswith(SPEC["publisher"]["prefix"] + "_")


def test_relationship_follows_the_portal_pattern_and_the_spec_lookup():
    rel = GEN["relationship"]
    lookup = [c for t in SPEC["newTables"] for c in t["columns"] if c["type"] == "lookup"][0]
    schema = GEN["schemaNames"][lookup["logicalName"]]
    assert rel["referenced"] == lookup["target"] and rel["referencing"] == SPEC["newTables"][0]["logicalName"]
    assert rel["schemaName"] == f"{rel['referencing']}_{schema.split('_', 1)[1]}_{rel['referenced']}"
    assert rel["cascade"]["delete"] == "RemoveLink"   # referential: deleting a deal keeps its visits


def test_form_and_quick_view_match_the_spec():
    assert GEN["form"]["name"] == SPEC["form"]["form"]
    assert GEN["quickView"] == SPEC["form"]["newTab"]["sections"][2]["quickView"]
