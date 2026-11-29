"""cpr_provision.py: payloads per column type, the plan for part 1B, idempotency against an in-memory Dataverse."""
import json

import pytest

import cpr_provision as p
from conftest import URL, FakeDataverse


def plan(*args):
    out = []
    code = p.main(["--env-url", URL, *args], out=out.append)
    return code, out


def test_offline_plan_for_1b():
    code, out = plan("--part", "1b", "--offline")
    assert code == 0
    assert out[0] == "Plan for solution ContosoProcure (publisher prefix cpr), part 1b: nothing is sent."
    assert "Table         POST    EntityDefinitions  cpr_rfq" in out
    assert "Column        POST    EntityDefinitions(LogicalName='account')/Attributes  account.cpr_categories" in out
    assert "Relationship  POST    RelationshipDefinitions  cpr_rfq_quote (lookup cpr_rfqid)" in out
    assert "Key           POST    EntityDefinitions(LogicalName='contact')/Keys  cpr_contact_legacyref (cpr_legacyref)" in out
    assert out[-1].endswith("requests planned for part 1b")


def test_manual_components_are_left_to_the_designer():
    _, out = plan("--part", "1b", "--offline")
    text = "\n".join(out)
    for clicked in ("EntityDefinitions  cpr_purchaserequest\n", "EntityDefinitions  cpr_quote\n", "cpr_purchaserequest.cpr_status",
                    "account.cpr_taxid", "cpr_PurchaseRequest_cpr_PurchaseRequestId_cpr_PurchaseRequestLine (", "cpr_account_taxid"):
        assert clicked not in text + "\n", clicked
    assert "Manual        cpr_purchaserequestline.cpr_linetotal (formula: create it in the table designer)" in out
    assert "Manual        cpr_costcentre.cpr_committed (rollup: create it in the table designer)" in out


def test_include_manual_builds_everything_but_calculated_columns():
    _, out = plan("--part", "1b", "--offline", "--include-manual")
    assert "Table         POST    EntityDefinitions  cpr_purchaserequest" in out
    assert "Column        POST    EntityDefinitions(LogicalName='cpr_purchaserequest')/Attributes  cpr_purchaserequest.cpr_requestnumber" in out
    assert not any("cpr_linetotal" in line and "POST" in line for line in out)


def test_1a_foundation_can_be_scripted_for_a_new_environment():
    _, out = plan("--part", "1a", "--offline", "--include-manual")
    labels = [line.split()[0] for line in out[1:-1]]
    assert labels[:7] == ["Publisher", "Solution", "EnvVar", "EnvVar", "EnvVar", "EnvVar", "EnvVar"]
    assert "Table         POST    EntityDefinitions  cpr_department" in out


@pytest.mark.parametrize("col,odata,check", [
    ({"logicalName": "cpr_x", "displayName": "X", "type": "autonumber", "format": "PR-{SEQNUM:5}"}, "StringAttributeMetadata", ("AutoNumberFormat", "PR-{SEQNUM:5}")),
    ({"logicalName": "cpr_x", "displayName": "X", "type": "decimal", "precision": 2, "min": 0, "max": 10}, "DecimalAttributeMetadata", ("Precision", 2)),
    ({"logicalName": "cpr_x", "displayName": "X", "type": "whole", "min": 1, "max": 9}, "IntegerAttributeMetadata", ("MinValue", 1)),
    ({"logicalName": "cpr_x", "displayName": "X", "type": "date"}, "DateTimeAttributeMetadata", ("Format", "DateOnly")),
    ({"logicalName": "cpr_x", "displayName": "X", "type": "file", "maxSizeKB": 10240}, "FileAttributeMetadata", ("MaxSizeInKB", 10240)),
    ({"logicalName": "cpr_x", "displayName": "X", "type": "multichoice", "globalChoice": "cpr_category"}, "MultiSelectPicklistAttributeMetadata",
     ("GlobalOptionSet@odata.bind", "/GlobalOptionSetDefinitions(Name='cpr_category')")),
    ({"logicalName": "cpr_x", "displayName": "X", "type": "boolean", "default": True}, "BooleanAttributeMetadata", ("DefaultValue", True)),
])
def test_column_payloads(col, odata, check):
    body = p.column_payload(col)
    assert body["@odata.type"] == "Microsoft.Dynamics.CRM." + odata
    assert body[check[0]] == check[1] and body["SchemaName"] == "cpr_x"


def test_local_choice_and_calculated_columns():
    body = p.column_payload({"logicalName": "cpr_s", "displayName": "S", "type": "choice", "default": 726060000,
                             "options": [["Draft", 726060000], ["Submitted", 726060001]]})
    assert [o["Value"] for o in body["OptionSet"]["Options"]] == [726060000, 726060001] and body["DefaultFormValue"] == 726060000
    with pytest.raises(ValueError):
        p.column_payload({"logicalName": "cpr_f", "displayName": "F", "type": "formula"})


def test_relationship_and_table_payloads(schema):
    rel = next(r for r in schema["relationships"] if r["name"] == "cpr_PurchaseRequest_cpr_PurchaseRequestId_cpr_PurchaseRequestLine")
    body = p.relationship_payload(rel)
    assert body["CascadeConfiguration"]["Delete"] == "Cascade" and body["ReferencedAttribute"] == "cpr_purchaserequestid"
    vendor = p.relationship_payload(next(r for r in schema["relationships"] if r["name"] == "cpr_account_rfq"))
    assert vendor["CascadeConfiguration"]["Delete"] == "RemoveLink" and vendor["ReferencedAttribute"] == "accountid"
    restrict = p.relationship_payload(next(r for r in schema["relationships"] if r["name"] == "cpr_PurchaseRequest_cpr_CostCentreId_cpr_CostCentre"))
    assert restrict["CascadeConfiguration"]["Delete"] == "Restrict"
    t = p.table_payload(next(t for t in schema["tables"] if t["logicalName"] == "cpr_rfq"))
    assert t["OwnershipType"] == "OrganizationOwned" and t["Attributes"][0]["IsPrimaryName"] is True


def test_apply_on_an_1a_environment_with_the_manual_parts_done_then_nothing_twice(schema):
    built = {"1a"}
    fake = FakeDataverse(schema, built)
    for t in schema["tables"]:                    # what the episode clicks before running the script
        for c in t["columns"]:
            if c["part"] == "1b" and c.get("manual"):
                fake.entities.setdefault(t["logicalName"], set()).add(c["logicalName"])
    for r in schema["relationships"]:
        if r["part"] == "1b" and r.get("manual"):
            fake.relationships.add(r["name"])
    out = []
    assert p.main(["--env-url", URL, "--part", "1b", "--apply"], transport=fake, out=out.append) == 0
    posts = [(path, headers) for method, path, headers, _ in fake.calls if method == "POST"]
    assert len(posts) > 50 and posts[-1][0] == "PublishAllXml"
    assert all(h.get("MSCRM.SolutionUniqueName") == "ContosoProcure" for path, h in posts if path != "PublishAllXml")
    tables = [json.loads(b)["SchemaName"] for m, path, _, b in fake.calls if m == "POST" and path == "EntityDefinitions"]
    assert tables == ["cpr_CatalogItem", "cpr_ApprovalLog", "cpr_Rfq", "cpr_PurchaseOrder", "cpr_SupplierInvoice"]
    fake.calls.clear()
    out2 = []
    assert p.main(["--env-url", URL, "--part", "1b", "--apply"], transport=fake, out=out2.append) == 0
    assert not [c for c in fake.calls if c[0] == "POST"]
    assert out2[-1] == "0 requests sent for part 1b"


def test_global_choice_columns_bind_the_choice_by_metadata_id(schema):
    # Found on the first real apply: binding by Name fails with "Guid should contain 32 digits with 4 dashes".
    fake = FakeDataverse(schema, {"1a"})
    for t in schema["tables"]:                    # the tables the episode clicks before running the script
        if t["part"] == "1b" and t.get("manual"):
            fake.entities.setdefault(t["logicalName"], set())
    assert p.main(["--env-url", URL, "--part", "1b", "--apply"], transport=fake, out=[].append) == 0
    binds = [json.loads(b).get("GlobalOptionSet@odata.bind") for m, path, _, b in fake.calls
             if m == "POST" and path.endswith("/Attributes") and b and b"GlobalOptionSet" in b]
    assert binds and all("(Name=" not in x and x.startswith("/GlobalOptionSetDefinitions(0000") for x in binds)
