"""The part 1B model in the shared schema: shared files identical, formula and rollup rules from Learn, keys."""
import re

from conftest import BRAND_PATH, PART_1A, SCHEMA_PATH, SCRIPTS


def table(schema, name):
    return next(t for t in schema["tables"] if t["logicalName"] == name)


def column(schema, tname, cname):
    return next(c for c in table(schema, tname)["columns"] if c["logicalName"] == cname)


def test_shared_files_are_identical_to_part_1a():
    assert SCHEMA_PATH.read_bytes() == (PART_1A / "src" / "schema" / "contosoprocure.schema.json").read_bytes()
    assert BRAND_PATH.read_bytes() == (PART_1A / "src" / "brand" / "brand.yaml").read_bytes()
    assert (SCRIPTS / "dv.py").read_bytes() == (PART_1A / "src" / "scripts" / "dv.py").read_bytes()


def test_request_number_and_status(schema):
    assert column(schema, "cpr_purchaserequest", "cpr_requestnumber")["format"] == "PR-{SEQNUM:5}"
    assert column(schema, "cpr_purchaseorder", "cpr_ponumber")["format"] == "PO-{SEQNUM:5}"
    status = column(schema, "cpr_purchaserequest", "cpr_status")
    assert len(status["options"]) == 12 and status["default"] == status["options"][0][1]
    assert table(schema, "cpr_purchaserequest")["ownership"] == "UserOwned"


def test_formula_columns_follow_learn(schema):
    """1,000 characters at most; the line total must stay a simple formula (same row) so a rollup can sum it."""
    line_total = column(schema, "cpr_purchaserequestline", "cpr_linetotal")
    assert line_total["expression"] == "Quantity * 'Unit price'"
    names = {c["displayName"] for c in table(schema, "cpr_purchaserequestline")["columns"]}
    assert {"Quantity", "Unit price"} <= names
    remaining = column(schema, "cpr_costcentre", "cpr_remaining")
    assert remaining["expression"] == "'Annual budget' - Committed"
    for t in schema["tables"]:
        for c in t["columns"]:
            if c["type"] == "formula":
                assert len(c["expression"]) <= 1000 and c["resultType"] == "decimal"
                for ref in re.findall(r"'([^']+)'|\b([A-Z][a-z]+)\b", c["expression"]):
                    name = ref[0] or ref[1]
                    assert name in {x["displayName"] for x in t["columns"]}, (c["logicalName"], name)


def test_no_rollup_over_a_rollup(schema):
    """Learn: a rollup over a rollup column isn't supported, so Committed sums the stored Committed amount, not Total."""
    for t in schema["tables"]:
        for c in t["columns"]:
            if c["type"] == "rollup":
                source = column(schema, c["source"], c["sourceColumn"])
                assert source["type"] != "rollup", c["logicalName"]
    assert column(schema, "cpr_costcentre", "cpr_committed")["sourceColumn"] == "cpr_committedamount"


def test_parental_lines_and_restrict_delete_on_money(schema):
    rels = {r["name"]: r for r in schema["relationships"]}
    assert rels["cpr_PurchaseRequest_cpr_PurchaseRequestId_cpr_PurchaseRequestLine"]["behavior"] == "Parental"
    for name in ("cpr_CostCentre_cpr_DepartmentId_cpr_Department", "cpr_PurchaseRequest_cpr_CostCentreId_cpr_CostCentre", "cpr_purchaserequest_purchaseorder",
                 "cpr_purchaseorder_supplierinvoice"):
        assert rels[name]["behavior"] == "RestrictDelete"


def test_alternate_keys(schema):
    keys = {k["name"]: k for k in schema["keys"]}
    assert len(keys) == len(schema["keys"])
    per_table = {}
    for k in schema["keys"]:
        per_table[k["table"]] = per_table.get(k["table"], 0) + 1
    assert max(per_table.values()) <= 10                  # Learn: up to 10 keys per table
    assert {"cpr_costcentre_code", "cpr_catalogitem_sku", "cpr_account_taxid"} <= {k for k, v in keys.items() if v["manual"]}
    for k in schema["keys"]:
        for c in k["columns"]:
            assert column(schema, k["table"], c)["type"] == "text"


def test_vendors_are_accounts_and_files_are_10_mb(schema):
    account = table(schema, "account")
    assert account.get("standard") and {"cpr_taxid", "cpr_iban", "cpr_blocked"} <= {c["logicalName"] for c in account["columns"]}
    files = [c for t in schema["tables"] for c in t["columns"] if c["type"] == "file"]
    assert len(files) == 3 and all(c["maxSizeKB"] == 10240 for c in files)


def test_every_1b_table_has_a_business_description(schema):
    for t in schema["tables"]:
        assert len(t["description"].split()) >= 8, t["logicalName"]
