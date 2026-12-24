"""as_canvas_lab.py against an in-memory Dataverse: check and practice-check only read; teardown deletes only ASC-
catalog items; practice-setup creates one table with its columns and 12 rows; practice-teardown deletes that table only.
Run: python3 -m pytest -q tests/test_as_canvas_lab.py (no tenant, no network)."""
import datetime as dt
import re
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src" / "scripts"))
sys.path.insert(0, str(HERE))   # fakedv.py: the PPL-33 in-memory Dataverse, copied unchanged

import as_canvas_lab as lab  # noqa: E402
from fakedv import FakeDataverse  # noqa: E402

TODAY = dt.date(2027, 1, 13)   # a Wednesday


class Fake(FakeDataverse):
    """FakeDataverse plus the metadata paths the script uses (EntityDefinitions, /Attributes, /Keys)."""

    def __init__(self, tables=None, keys=None, entities=None):
        super().__init__(tables)
        self.keys = keys or []
        self.entities = entities or []          # logical names of custom tables that exist
        self.attributes = []

    def __call__(self, method, path, body):
        if not path.startswith("EntityDefinitions"):
            return super().__call__(method, path, body)
        self.requests.append((method, path.split("?")[0]))
        if path.endswith("/Keys?$select=LogicalName,EntityKeyIndexStatus"):
            return 200, {"value": self.keys}
        if method == "GET":
            name = re.search(r"LogicalName eq '(\w+)'", unquote(path)).group(1)
            return 200, {"value": [{"LogicalName": name}] if name in self.entities else []}
        if method == "POST" and path == "EntityDefinitions":
            self.entities.append(body["SchemaName"].lower())
            self.tables.setdefault(lab.ENTITY_SET, [])
            return 204, None
        if method == "POST" and path.endswith("/Attributes"):
            self.attributes.append(body["SchemaName"].lower())
            return 204, None
        if method == "DELETE":
            name = re.search(r"LogicalName='(\w+)'", path).group(1)
            self.entities.remove(name)
            self.tables.pop(lab.ENTITY_SET, None)
            return 204, None
        raise AssertionError(f"unexpected {method} {path}")


SEED = [{"cpr_catalogitemid": "c1", "cpr_sku": "FAC-0001", "cpr_name": "LED panel 60x60", "cpr_active": True, "cpr_unitprice": 37.49},
        {"cpr_catalogitemid": "c2", "cpr_sku": "TLS-0008", "cpr_name": "Extension reel", "cpr_active": False, "cpr_unitprice": 25.0}]
OURS = [{"cpr_catalogitemid": "c3", "cpr_sku": "ASC-0001", "cpr_name": "ASC Nitrile gloves, box of 100", "cpr_active": True, "cpr_unitprice": 8.4}]


def fake(items, apps=(), keys=None, entities=None, visits=None):
    tables = {"cpr_catalogitems": items, "solutions": [{"solutionid": "s1", "uniquename": "ContosoLab"}],
              "canvasapps": [{"canvasappid": f"a{i}", "displayname": n} for i, n in enumerate(apps)]}
    if visits is not None:
        tables[lab.ENTITY_SET] = visits
    return Fake(tables, keys if keys is not None else [{"LogicalName": "cpr_catalogitem_sku", "EntityKeyIndexStatus": "Active"}], entities)


def test_check_reads_only_and_lists_our_rows(capsys):
    dv = fake(SEED + OURS, apps=["ASC Catalog Manager"])
    assert lab.main(["check"], dv) == 0
    out = capsys.readouterr().out
    assert "OK      active catalog items: 2" in out
    assert "INFO    canvas app ASC Catalog Manager: present" in out
    assert "INFO    canvas app ASC Drill Phone: not created yet" in out
    assert "INFO    ASC- catalog items: 1" in out and "ASC-0001" in out and "8.40" in out
    assert "OK      alternate key Catalog item SKU: Active" in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_check_warns_when_the_key_is_missing_and_fails_without_the_solution(capsys):
    dv = Fake({"cpr_catalogitems": SEED, "solutions": [], "canvasapps": []}, keys=[])
    assert lab.main(["check"], dv) == 1
    assert "WARN    alternate key Catalog item SKU: missing" in capsys.readouterr().out


def test_teardown_dry_run_changes_nothing_then_deletes_only_asc_rows(capsys):
    dv = fake(SEED + OURS)
    lab.main(["teardown", "--dry-run"], dv)
    assert len(dv.tables["cpr_catalogitems"]) == 3
    assert "1 deletions planned (dry run)" in capsys.readouterr().out
    lab.main(["teardown"], dv)
    assert [r["cpr_sku"] for r in dv.tables["cpr_catalogitems"]] == ["FAC-0001", "TLS-0008"]


def test_practice_setup_creates_the_table_in_the_solution_and_seeds_12_rows(capsys):
    dv = fake(SEED)
    assert lab.main(["practice-setup"], dv, today=TODAY, wait=lambda s: None) == 0
    assert dv.entities == ["cpr_sitevisit"]
    assert dv.attributes == ["cpr_company", "cpr_host", "cpr_visitdate", "cpr_purpose", "cpr_badgenumber",
                             "cpr_escortrequired", "cpr_parkingneeded", "cpr_notes"]
    rows = dv.tables[lab.ENTITY_SET]
    assert len(rows) == 12 and sum(r["cpr_visitdate"] < TODAY.isoformat() for r in rows) == 3
    assert [r["cpr_badgenumber"] for r in rows] == [f"V-{n}" for n in range(1001, 1013)]
    assert all(r["cpr_purpose"] in lab.PURPOSES for r in rows)
    # idempotent: a second run creates nothing
    n = len(dv.requests)
    lab.main(["practice-setup"], dv, today=TODAY, wait=lambda s: None)
    assert not [r for r in dv.requests[n:] if r[0] != "GET"]
    assert "rows already present" in capsys.readouterr().out


def test_practice_table_definition_matches_the_brief():
    t = lab.table()
    assert t["SchemaName"] == "cpr_SiteVisit" and t["OwnershipType"] == "OrganizationOwned"
    assert t["Attributes"][0]["IsPrimaryName"] and t["Attributes"][0]["MaxLength"] == 100
    cols = {c["SchemaName"]: c for c in lab.columns()}
    assert cols["cpr_VisitDate"]["DateTimeBehavior"] == {"Value": "DateOnly"}
    assert cols["cpr_VisitDate"]["RequiredLevel"]["Value"] == "ApplicationRequired"
    assert [o["Value"] for o in cols["cpr_Purpose"]["OptionSet"]["Options"]] == [726060000, 726060001, 726060002, 726060003]
    assert cols["cpr_Notes"]["MaxLength"] == 2000 and cols["cpr_BadgeNumber"]["MaxLength"] == 10


def test_practice_check_prints_the_morgan_lee_row(capsys):
    visits = lab.seed_rows(TODAY) + [{"cpr_sitevisitid": "v13", "cpr_name": "Morgan Lee", "cpr_company": "Fabrikam",
                                      "cpr_host": "Facilities desk", "cpr_visitdate": "2027-01-18", "cpr_purpose": 726060001,
                                      "cpr_badgenumber": "V-2041", "cpr_escortrequired": True, "cpr_parkingneeded": False}]
    dv = fake(SEED, apps=["ASP Visitor Desk"], entities=["cpr_sitevisit"], visits=visits)
    assert lab.main(["practice-check"], dv, today=TODAY) == 0
    out = capsys.readouterr().out
    assert "OK      table Site visit: 13 rows (3 past, 10 upcoming)" in out
    assert "INFO    canvas app ASP Visitor Desk: present" in out
    assert "Fabrikam / Facilities desk / 2027-01-18 (Monday) / Delivery / V-2041 / escort Yes / parking No" in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_practice_check_without_the_table_says_so(capsys):
    dv = fake(SEED)
    assert lab.main(["practice-check"], dv, today=TODAY) == 1
    assert "MISSING table Site visit" in capsys.readouterr().out


def test_practice_teardown_deletes_only_the_practice_table(capsys):
    dv = fake(SEED + OURS, entities=["cpr_sitevisit"], visits=lab.seed_rows(TODAY))
    lab.main(["practice-teardown", "--dry-run"], dv)
    assert dv.entities == ["cpr_sitevisit"]
    lab.main(["practice-teardown"], dv)
    assert dv.entities == [] and len(dv.tables["cpr_catalogitems"]) == 3
    assert [r for r in dv.requests if r[0] == "DELETE"] == [("DELETE", "EntityDefinitions(LogicalName='cpr_sitevisit')")]
