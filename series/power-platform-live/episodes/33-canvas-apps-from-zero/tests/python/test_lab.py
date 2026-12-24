"""ppl33_lab.py against an in-memory Dataverse: check only reads; teardown deletes only PPL33- catalog items."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src" / "scripts"))

import ppl33_lab as lab  # noqa: E402
from fakedv import FakeDataverse  # noqa: E402

SEED = [{"cpr_catalogitemid": "c1", "cpr_sku": "FAC-0001", "cpr_name": "Mop head", "cpr_active": True},
        {"cpr_catalogitemid": "c2", "cpr_sku": "FAC-0002", "cpr_name": "Old ladder", "cpr_active": False}]
OURS = [{"cpr_catalogitemid": "c3", "cpr_sku": "PPL33-0001", "cpr_name": "PPL33 Nitrile gloves", "cpr_active": False},
        {"cpr_catalogitemid": "c4", "cpr_sku": "PPL33-0001-C", "cpr_name": "Copy of PPL33 Nitrile gloves",
         "cpr_active": True}]


def fake(items):
    return FakeDataverse({"cpr_catalogitems": items, "solutions": [{"solutionid": "s1", "uniquename": "ContosoLab"}],
                          "canvasapps": []})


def test_check_reads_only_and_lists_our_rows(capsys):
    dv = fake(SEED + OURS)
    assert lab.main(["check"], dv) == 0
    out = capsys.readouterr().out
    assert "OK      active catalog items: 2" in out
    assert "INFO    PPL33- catalog items: 2" in out and "PPL33-0001-C" in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_check_fails_without_the_solution(capsys):
    dv = FakeDataverse({"cpr_catalogitems": SEED, "solutions": [], "canvasapps": []})
    assert lab.main(["check"], dv) == 1


def test_teardown_dry_run_changes_nothing_then_deletes_only_ppl33_rows(capsys):
    dv = fake(SEED + OURS)
    lab.main(["teardown", "--dry-run"], dv)
    assert len(dv.tables["cpr_catalogitems"]) == 4
    assert "2 deletions planned (dry run)" in capsys.readouterr().out
    lab.main(["teardown"], dv)
    assert [r["cpr_sku"] for r in dv.tables["cpr_catalogitems"]] == ["FAC-0001", "FAC-0002"]
