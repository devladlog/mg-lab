"""ab620_lab.py against an in-memory Dataverse: check, sample and requests only read; cleanup writes only with --yes
and only the rows tagged AB620-."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src" / "scripts"))

import ab620_lab as lab  # noqa: E402
from fakedv import FakeDataverse  # noqa: E402

PUB = {"publisherid": "p1", "uniquename": "ContosoFacilitiesGroup", "friendlyname": "Contoso Facilities Group",
       "customizationprefix": "cpr"}
SOL = {"solutionid": "s1", "uniquename": "AB620AgentLab", "version": "1.0.0.0", "ismanaged": False,
       "_publisherid_value": "p1"}
META = [{"LogicalName": t, "EntitySetName": t + "s", "PrimaryIdAttribute": t + "id"} for t, _ in lab.TABLES]
VARS = [{"schemaname": "cpr_FinanceThreshold", "defaultvalue": "10000"},
        {"schemaname": "cpr_ThreeQuoteThreshold", "defaultvalue": "2500"},
        {"schemaname": "cpr_FinanceApprover", "defaultvalue": None}]
SEED = [{"cpr_purchaserequestid": "r1", "cpr_requestnumber": "PR-00011", "cpr_title": "Mop heads for Porto",
         "cpr_status": 726060010, "cpr_legacyref": "XL-2025-00011"},
        {"cpr_purchaserequestid": "r2", "cpr_requestnumber": "PR-00012", "cpr_title": "Door closers for Lisbon",
         "cpr_status": 726060007, "cpr_legacyref": "XL-2025-00012"}]
LAB_ROWS = [{"cpr_purchaserequestid": "r9", "cpr_requestnumber": "PR-01509", "cpr_title": "Office chair",
             "cpr_status": 726060001, "cpr_legacyref": "AB620-LAB"},
            {"cpr_purchaserequestid": "r10", "cpr_requestnumber": "PR-01510", "cpr_title": "Laptop, 14 inch",
             "cpr_status": 726060004, "cpr_legacyref": "AB620-LAB"}]
LINES = [{"cpr_purchaserequestlineid": "l1", "_cpr_purchaserequestid_value": "r9", "cpr_quantity": 4,
          "cpr_unitprice": 222.07},
         {"cpr_purchaserequestlineid": "l2", "_cpr_purchaserequestid_value": "r10", "cpr_quantity": 10,
          "cpr_unitprice": 1269.33},
         {"cpr_purchaserequestlineid": "l3", "_cpr_purchaserequestid_value": "r1", "cpr_quantity": 1,
          "cpr_unitprice": 9.5}]
LOGS = [{"cpr_approvallogid": "g1", "_cpr_purchaserequestid_value": "r10", "cpr_stage": 726060001,
         "cpr_outcome": 726060000, "cpr_approvername": "Marta Sousa", "cpr_comments": "Budget confirmed"}]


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
    t = {"publishers": [PUB], "solutions": [SOL], "solutioncomponents": [{"solutioncomponentid": "x",
                                                                          "_solutionid_value": "s1"}],
         "bots": [{"botid": "b1", "name": lab.AGENT}], "EntityDefinitions": META,
         "environmentvariabledefinitions": VARS,
         "cpr_purchaserequests": SEED + LAB_ROWS, "cpr_purchaserequestlines": LINES, "cpr_approvallogs": LOGS,
         "cpr_costcentres": [{"cpr_costcentreid": f"c{i}"} for i in range(24)],
         "cpr_catalogitems": [{"cpr_catalogitemid": f"i{i}"} for i in range(160)]}
    t.update(extra)
    return t


def test_check_reads_only_and_reports_everything(capsys):
    dv = CountingDataverse(lab_tables())
    assert lab.main(["check"], dv) == 0
    out = capsys.readouterr().out
    assert "OK      solution AB620AgentLab: unmanaged, version 1.0.0.0, publisher cpr, 1 components" in out
    assert "OK      agent Contoso Procurement Concierge: present" in out
    assert "OK      table cpr_costcentre               24 rows (episode 6)" in out
    assert "OK      variable cpr_FinanceApprover: no default" in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_check_fails_without_the_solution(capsys):
    assert lab.main(["check"], CountingDataverse(lab_tables(solutions=[], bots=[]))) == 1
    out = capsys.readouterr().out
    assert "MISSING solution AB620AgentLab: not found (episode 2 creates it)" in out
    assert "INFO    agent Contoso Procurement Concierge: not created yet" in out


def test_sample_picks_a_seed_request_never_a_lab_row(capsys):
    assert lab.main(["sample"], FakeDataverse(lab_tables())) == 0
    assert capsys.readouterr().out.strip() == "SAMPLE  PR-00012  Ordered  Door closers for Lisbon"


def test_sample_without_seed_data(capsys):
    assert lab.main(["sample"], FakeDataverse(lab_tables(cpr_purchaserequests=LAB_ROWS))) == 1
    assert "load the Contoso Procure seed first" in capsys.readouterr().out


def test_requests_lists_lab_rows_with_amounts_and_logs(capsys):
    dv = FakeDataverse(lab_tables())
    assert lab.main(["requests"], dv) == 0
    out = capsys.readouterr().out
    assert "REQUEST PR-01509  Submitted         EUR     888.28  1 line(s)  Office chair" in out
    assert "REQUEST PR-01510  Approved          EUR  12,693.30  1 line(s)  Laptop, 14 inch" in out
    assert "  LOG   Finance   Approved  by Marta Sousa: Budget confirmed" in out
    assert "TOTAL   2 lab request(s)" in out
    assert "PR-00012" not in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_requests_before_any_lab_row(capsys):
    lab.main(["requests"], FakeDataverse(lab_tables(cpr_purchaserequests=SEED)))
    assert "INFO    no lab requests yet" in capsys.readouterr().out


def test_cleanup_is_a_dry_run_by_default(capsys):
    dv = FakeDataverse(lab_tables())
    assert lab.main(["cleanup"], dv) == 0
    out = capsys.readouterr().out
    assert "WOULD   PR-01510 (1 line(s), 1 log(s))" in out
    assert "DRY RUN 2 lab request(s) tagged AB620-" in out
    assert {m for m, _ in dv.requests} == {"GET"}


def test_cleanup_yes_deletes_only_tagged_rows(capsys):
    dv = FakeDataverse(lab_tables())
    assert lab.main(["cleanup", "--yes"], dv) == 0
    left = {r["cpr_requestnumber"] for r in dv.tables["cpr_purchaserequests"]}
    assert left == {"PR-00011", "PR-00012"}
    assert [x["cpr_purchaserequestlineid"] for x in dv.tables["cpr_purchaserequestlines"]] == ["l3"]
    assert dv.tables["cpr_approvallogs"] == []
    deletes = [p for m, p in dv.requests if m == "DELETE"]
    assert deletes == ["cpr_purchaserequestlines(l1)", "cpr_purchaserequests(r9)", "cpr_approvallogs(g1)",
                       "cpr_purchaserequestlines(l2)", "cpr_purchaserequests(r10)"]

