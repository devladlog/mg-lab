"""ab620_lab.py against an in-memory Dataverse: check only reads, before and after the solution take."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src" / "scripts"))

import ab620_lab as lab  # noqa: E402
from fakedv import FakeDataverse  # noqa: E402

PUB = {"publisherid": "p1", "uniquename": "ContosoFacilitiesGroup", "friendlyname": "Contoso Facilities Group",
       "customizationprefix": "cpr"}
META = [{"LogicalName": t, "EntitySetName": t + "s", "PrimaryIdAttribute": t + "id"} for t, _ in lab.TABLES]
VARS = [{"schemaname": "cpr_FinanceThreshold", "defaultvalue": "10000"},
        {"schemaname": "cpr_ThreeQuoteThreshold", "defaultvalue": "2500"}]


class CountingDataverse(FakeDataverse):
    """FakeDataverse plus $count=true (Dataverse returns @odata.count, capped at 5,000)."""

    def __call__(self, method, path, body):
        status, resp = super().__call__(method, path, body)
        if method == "GET" and "$count=true" in path:
            entity_set = path.split("?")[0]
            q = [p for p in path.split("?", 1)[1].split("&") if not p.startswith("$top")]
            resp["@odata.count"] = min(5000, len(super().query(self.tables.get(entity_set, []), "&".join(q))))
        return status, resp


def lab_tables(**extra):
    t = {"publishers": [PUB], "solutions": [], "solutioncomponents": [], "bots": [], "EntityDefinitions": META,
         "environmentvariabledefinitions": VARS,
         "cpr_purchaserequests": [{"cpr_purchaserequestid": f"r{i}"} for i in range(214)],
         "cpr_approvallogs": [{"cpr_approvallogid": "a1"}], "cpr_quotes": [], "cpr_costcentres": [{"cpr_costcentreid": "c"}],
         "cpr_catalogitems": [{"cpr_catalogitemid": f"i{i}"} for i in range(160)]}
    t.update(extra)
    return t


def test_check_before_the_solution_exists(capsys):
    dv = CountingDataverse(lab_tables())
    assert lab.main(["check"], dv) == 0
    out = capsys.readouterr().out
    assert "OK      publisher prefix cpr: Contoso Facilities Group" in out
    assert "INFO    solution AB620AgentLab: not created yet" in out
    assert "INFO    agent Contoso Procurement Concierge: not created yet (episode 3)" in out
    assert "cpr_purchaserequest       214 rows (episode 3)" in out
    assert "cpr_quote                   0 rows (episode 5)" in out
    assert "OK      variable cpr_FinanceThreshold: 10000" in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_check_after_the_solution_take(capsys):
    sol = {"solutionid": "s1", "uniquename": "AB620AgentLab", "friendlyname": "AB620 Agent Lab",
           "version": "1.0.0.0", "ismanaged": False, "_publisherid_value": "p1"}
    dv = CountingDataverse(lab_tables(solutions=[sol]))
    assert lab.main(["check"], dv) == 0
    out = capsys.readouterr().out
    assert "OK      solution AB620AgentLab: unmanaged, version 1.0.0.0, publisher cpr, 0 components" in out


def test_solution_with_another_publisher_is_flagged(capsys):
    sol = {"solutionid": "s1", "uniquename": "AB620AgentLab", "version": "1.0.0.0", "ismanaged": False,
           "_publisherid_value": "other"}
    lab.main(["check"], CountingDataverse(lab_tables(solutions=[sol])))
    assert "CHECK   solution AB620AgentLab: unmanaged, version 1.0.0.0, publisher other" in capsys.readouterr().out


def test_missing_tables_and_publisher(capsys):
    dv = CountingDataverse(lab_tables(publishers=[], EntityDefinitions=[], environmentvariabledefinitions=[]))
    assert lab.main(["check"], dv) == 1
    out = capsys.readouterr().out
    assert "MISSING publisher prefix cpr" in out
    assert "MISSING table cpr_purchaserequest" in out
    assert "MISSING variable cpr_FinanceThreshold: not found" in out


def test_counts_are_capped_like_dataverse(capsys):
    big = [{"cpr_purchaserequestid": f"r{i}"} for i in range(5003)]
    lab.main(["check"], CountingDataverse(lab_tables(cpr_purchaserequests=big)))
    assert "cpr_purchaserequest     5000+ rows" in capsys.readouterr().out

