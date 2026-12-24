"""Tests for asa_lab.py against the in-memory fake. Run: python -m pytest -q tests (no tenant, no network)."""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parents[1] / "src" / "scripts"
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fakedv import FakeDataverse  # noqa: E402

spec = importlib.util.spec_from_file_location("asa_lab", LAB / "asa_lab.py")
asa_lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asa_lab)


def run(args, fake, capsys):
    code = asa_lab.main(args, transport=fake)
    return code, capsys.readouterr().out


def test_tiers_follow_the_onboarding_policy():
    assert asa_lab.tier(4999) == "Team lead"
    assert asa_lab.tier(5000) == "Procurement manager"
    assert asa_lab.tier(24999) == "Procurement manager"
    assert asa_lab.tier(25000) == "Finance director, after a security review"


def test_setup_creates_publisher_then_solution_once(capsys):
    fake = FakeDataverse()
    code, out = run(["setup"], fake, capsys)
    assert code == 0
    pub = fake.tables["publishers"][0]
    assert pub["customizationprefix"] == "contoso" and pub["customizationoptionvalueprefix"] == 72700
    sol = fake.tables["solutions"][0]
    assert sol["uniquename"] == "ContosoVendorDeskLab" and sol["_publisherid_value"] == pub["publisherid"]
    assert "DONE    POST publishers" in out and "DONE    POST solutions" in out
    code, out = run(["setup"], fake, capsys)     # idempotent
    assert code == 0 and len(fake.tables["publishers"]) == 1 and len(fake.tables["solutions"]) == 1
    assert "exists" in out and "DONE" not in out


def test_setup_dry_run_writes_nothing(capsys):
    fake = FakeDataverse()
    code, out = run(["setup", "--dry-run"], fake, capsys)
    assert code == 0 and not fake.tables.get("publishers") and not fake.tables.get("solutions")
    assert out.count("WOULD   POST") == 2


def test_seed_sets_the_autonumber_seed_and_creates_vr_0001_to_0005(capsys):
    fake = FakeDataverse()
    code, out = run(["seed"], fake, capsys)
    assert code == 0
    assert ("POST", "SetAutoNumberSeed") in fake.requests
    made = fake.tables["contoso_vendorrequests"]
    assert [r["contoso_requestnumber"] for r in made] == ["VR-0001", "VR-0002", "VR-0003", "VR-0004", "VR-0005"]
    vr3 = made[2]
    assert vr3["contoso_vendorname"] == "Adventure Works Travel"
    assert vr3["contoso_status"] == asa_lab.STATUSES["Submitted"] and vr3["contoso_approvaltier"] == "Procurement manager"
    assert all(isinstance(r["contoso_category"], int) for r in made), "choice columns take the number, not the label"


def test_without_the_seed_dataverse_would_start_at_1000():
    fake = FakeDataverse()
    fake("POST", "contoso_vendorrequests", {"contoso_vendorname": "x"})
    assert fake.tables["contoso_vendorrequests"][0]["contoso_requestnumber"] == "VR-1000"


def test_seed_is_idempotent_and_never_reseeds_a_table_with_rows(capsys):
    fake = FakeDataverse()
    run(["seed"], fake, capsys)
    before = len(fake.requests)
    code, out = run(["seed"], fake, capsys)
    assert code == 0 and len(fake.tables["contoso_vendorrequests"]) == 5
    assert ("POST", "SetAutoNumberSeed") not in fake.requests[before:]
    assert "5 seed rows were already there" in out


def test_seed_needs_the_table(capsys):
    fake = FakeDataverse(table_exists=False)
    code, out = run(["seed"], fake, capsys)
    assert code == 1 and "create the Vendor Request table first" in out and not fake.tables.get("contoso_vendorrequests")


def test_check_before_anything_exists(capsys):
    fake = FakeDataverse(table_exists=False)
    code, out = run(["check"], fake, capsys)
    assert code == 1
    assert "MISSING publisher Contoso Lab" in out and "MISSING solution Contoso Vendor Desk Lab" in out
    assert "agent Contoso Vendor Desk: not created yet" in out and "table Vendor Request: not created yet" in out


def test_check_lists_rows_with_labels_and_prints_no_secret(capsys, monkeypatch):
    monkeypatch.setenv("DATAVERSE_ACCESS_TOKEN", "secret-token-value")
    fake = FakeDataverse(tables={"bots": [{"name": "Contoso Vendor Desk"}]})
    run(["setup"], fake, capsys)
    run(["seed"], fake, capsys)
    code, out = run(["check"], fake, capsys)
    assert code == 0
    assert "OK      publisher Contoso Lab: prefix contoso, choice value prefix 72700" in out
    assert "agent Contoso Vendor Desk: present" in out and "5 rows" in out
    line = next(x for x in out.splitlines() if "VR-0003" in x)
    assert "Adventure Works Travel" in line and "Travel" in line and "18,500 EUR" in line and "Submitted" in line
    assert "secret-token-value" not in out and "dynamics.com" not in out


def test_teardown_refuses_while_the_table_exists(capsys):
    fake = FakeDataverse()
    run(["setup"], fake, capsys)
    code, out = run(["teardown"], fake, capsys)
    assert code == 1 and "delete the Vendor Request table first" in out and fake.tables["solutions"]


def test_teardown_refuses_a_solution_with_components(capsys):
    fake = FakeDataverse(table_exists=False)
    run(["setup"], fake, capsys)
    sol = fake.tables["solutions"][0]["solutionid"]
    fake.tables["solutioncomponents"] = [{"solutioncomponentid": "c1", "_solutionid_value": sol}]
    code, out = run(["teardown"], fake, capsys)
    assert code == 1 and "still holds 1 components" in out and fake.tables["solutions"]


def test_teardown_removes_solution_then_publisher(capsys):
    fake = FakeDataverse(table_exists=False)
    run(["setup"], fake, capsys)
    code, out = run(["teardown", "--dry-run"], fake, capsys)
    assert code == 0 and "WOULD   DELETE solutions(" in out and fake.tables["solutions"]
    code, out = run(["teardown"], fake, capsys)
    assert code == 0 and not fake.tables["solutions"] and not fake.tables["publishers"]


def test_kb_builds_the_four_open_policies(tmp_path, capsys):
    src = asa_lab.kbpack_src()
    if src is None:
        pytest.skip("the document builder (src/kbpack) was not found")
    pytest.importorskip("docx")
    code = asa_lab.main(["kb", "--out", str(tmp_path)])
    out = capsys.readouterr().out
    assert code == 0
    built = sorted(p.name for p in (tmp_path / "Policies").glob("*.docx"))
    assert built == ["vendor-onboarding-policy.docx", "vendor-payment-terms.docx",
                     "vendor-renewals-and-offboarding.docx", "vendor-security-requirements.docx"]
    assert "4 files for Add knowledge" in out
    assert not (tmp_path / "Restricted").exists()
