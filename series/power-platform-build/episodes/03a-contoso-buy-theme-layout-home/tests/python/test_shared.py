"""The schema and the brand are shared by every part: this episode keeps byte-identical copies, and the app uses their names."""
import json
import re

import pytest

from conftest import EPISODE, SHARED_BRAND, SHARED_SCHEMA, SRC

APP = SRC / "app" / "Src"


@pytest.mark.parametrize("copy,shared", [(SRC / "schema" / "contosoprocure.schema.json", SHARED_SCHEMA),
                                         (SRC / "brand" / "brand.yaml", SHARED_BRAND)])
def test_copies_are_byte_identical_to_the_shared_files(copy, shared):
    assert shared.exists(), shared
    assert copy.read_bytes() == shared.read_bytes(), (
        f"{copy.relative_to(EPISODE)} differs from {shared.name} in series/power-platform-build/solution: copy the shared file over it, "
        "then fix the app and the tests that depend on the change.")


def _table(schema, name):
    return next(t for t in schema["tables"] if t["logicalName"] == name)


def test_the_logical_names_the_app_uses_exist_in_the_schema():
    schema = json.loads((SRC / "schema" / "contosoprocure.schema.json").read_text(encoding="utf-8"))
    app = "\n".join(p.read_text(encoding="utf-8") for p in APP.glob("*.pa.yaml"))
    pr = _table(schema, "cpr_purchaserequest")
    columns = {c["logicalName"]: c for c in pr["columns"]} | {pr["primary"]["logicalName"]: pr["primary"]}
    for logical in set(re.findall(r"\bcpr_[a-z]+\b", app)):
        assert logical in columns, logical
    assert columns["cpr_requestnumber"]["type"] == "autonumber" and columns["cpr_requestnumber"]["format"] == "PR-{SEQNUM:5}"
    # the reason the app writes cpr_status: the column's display name is the same as the system Status column's
    assert columns["cpr_status"]["displayName"] == "Status"


def test_the_status_values_in_the_app_are_the_schema_labels():
    schema = json.loads((SRC / "schema" / "contosoprocure.schema.json").read_text(encoding="utf-8"))
    labels = {o[0] for o in next(c for c in _table(schema, "cpr_purchaserequest")["columns"] if c["logicalName"] == "cpr_status")["options"]}
    app = (APP / "App.pa.yaml").read_text(encoding="utf-8")
    used = {q or plain for q, plain in re.findall(r"'Status \(Purchase requests\)'\.(?:'([A-Za-z ]+)'|([A-Za-z]+))", app)}
    assert used and used <= labels
    assert len(labels) == 12


def test_the_display_names_the_app_types_exist():
    schema = json.loads((SRC / "schema" / "contosoprocure.schema.json").read_text(encoding="utf-8"))
    pr, cc = _table(schema, "cpr_purchaserequest"), _table(schema, "cpr_costcentre")
    pr_names = {c["displayName"] for c in pr["columns"]} | {pr["primary"]["displayName"]}
    cc_names = {c["displayName"] for c in cc["columns"]} | {cc["primary"]["displayName"]}
    lookups = {r["lookupDisplayName"] for r in schema["relationships"] if r["referencing"] == "cpr_purchaserequest"}
    assert {"Request number", "Title", "Total", "Needed by"} <= pr_names
    assert "Cost centre" in lookups
    assert {"Code", "Remaining", "Annual budget", "Name"} <= cc_names
