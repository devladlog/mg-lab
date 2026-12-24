"""Tests for the AS-PA series lab code (no tenant): seed files, the offline truth table, the lab script's requests.

  python -m pytest -q tests          (from the series folder)
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("src/seed", "src/scripts", "src/tools"):
    sys.path.insert(0, str(ROOT / sub))

import aspa_lab  # noqa: E402
import aspa_truth  # noqa: E402
import make_aspa_files as seed  # noqa: E402



def test_stock_numbers_the_episodes_use():
    rows = seed.stock_rows()
    assert len(rows) == 600
    assert len(seed.low_stock(rows[:256])) == 35          # episode 2, first test run (no pagination)
    assert len(seed.low_stock(rows)) == 85                # episode 2, after pagination
    assert rows[41][0] == "CFG-0042"                       # episode 5 instant flow input


def test_workbooks_and_pdf(tmp_path):
    from openpyxl import load_workbook
    seed.main([str(tmp_path), "--today", "2027-02-15"])
    wb = load_workbook(tmp_path / "ASPA-Stock.xlsx")
    assert list(wb["Stock"].tables) == ["tblStock"] and list(wb["Suppliers"].tables) == []
    assets = load_workbook(tmp_path / "ASPA-Assets.xlsx")["Assets"]
    assert list(assets.tables) == ["tblAssets"] and assets.max_row == 41
    assert (tmp_path / "ASPA-Quote-Q0417.pdf").read_bytes().startswith(b"%PDF-1.4")


@pytest.mark.parametrize("today", ["2027-01-18", "2027-02-15", "2027-03-01"])
def test_six_assets_due_whatever_the_day(today):
    d = date.fromisoformat(today)
    assert len(seed.due_next_7_days(seed.asset_rows(d), d)) == 6


def _episode6_filter(values, now_iso, days=7):
    """Episode 6's Filter array, as typed: @and(greater(NextService, utcNow()), lessOrEquals(NextService,
    addDays(utcNow(), 7))). WDL compares strings as strings (Learn: greater/lessOrEquals take Integer, Float or String)."""
    from datetime import datetime, timedelta
    upper = (datetime.fromisoformat(now_iso.replace("Z", "")) + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.%f0Z")
    return [v for v in values if v > now_iso and v <= upper]


@pytest.mark.parametrize("today", ["2027-01-18", "2027-02-15", "2027-03-01"])
@pytest.mark.parametrize("run_time", ["T00:05:00.1234567Z", "T07:00:00.1234567Z", "T23:30:00.1234567Z"])
def test_episode6_filter_keeps_six_with_iso_dates_and_none_with_serials(today, run_time):
    d = date.fromisoformat(today)
    rows = seed.asset_rows(d)
    now = today + run_time
    iso = [r[4].isoformat() + "T00:00:00.000Z" for r in rows]          # DateTime Format ISO 8601 (format checked against Learn)
    date_only = [r[4].isoformat() for r in rows]                         # in case the connector returns dates only
    serial = [str((r[4] - date(1899, 12, 30)).days) for r in rows]       # Excel serial numbers: the gotcha
    assert len(_episode6_filter(iso, now)) == 6
    assert len(_episode6_filter(date_only, now)) == 6
    assert _episode6_filter(serial, now) == []


def test_trigger_truth_table():
    lines = aspa_truth.triggers(aspa_truth.definition(), json.loads(aspa_truth.ITEMS.read_text()))
    assert "Runs with trigger conditions: 3 of 6." in lines[-2]
    assert lines[-1].startswith("Path body/Status instead of body/Status/Value: 0 of 6 run")


def test_run_after_matrix():
    defn = aspa_truth.definition()
    item = json.loads(aspa_truth.ITEMS.read_text())[0]
    assert defn["actions"]["Alert_Teams_failed"]["runAfter"] == {"Tell_Lab_Admin_in_Teams": ["Failed", "TimedOut"]}
    got = {title: aspa_truth.run(d, ok, item) for title, d, ok in aspa_truth.scenarios(defn)}
    assert got["Teams OK"][1] == "Succeeded" and got["Teams OK"][0]["Alert_Teams_failed"] == "Skipped"
    assert got["Teams fails"][1].startswith("Failed (Terminate")
    assert got["Teams fails"][0]["Email_by_site"] == "Skipped" and got["Teams fails"][0]["Alert_Teams_failed"] == "Succeeded"
    # Logic Apps branch rule: the switch branch ends skipped after the failed post, so the run fails without Terminate
    assert got["no Terminate"][1].startswith("Failed (a branch ends after the failed post: Email_by_site")
    # with the alert as the only step after the post, the failure counts as handled
    assert got["alert only"][1] == "Succeeded (the failure counts as handled)"


class FakeGraph:
    def __init__(self, lists=None, items=0, files=()):
        self.lists, self.items, self.files, self.calls = dict(lists or {}), items, list(files), []

    def __call__(self, method, path, body):
        self.calls.append((method, path))
        if method == "GET" and path.startswith("sites/") and ":/sites/" in path:
            return 200, {"id": "site-1"}
        if method == "GET" and path.endswith("/lists?$select=id,displayName"):
            return 200, {"value": [{"id": i, "displayName": n} for n, i in self.lists.items()]}
        if method == "GET" and "/items?" in path:
            return 200, {"value": [{"id": str(n)} for n in range(self.items)]}
        if method == "GET" and path.startswith("me/drive/root:/ASPA:/children"):
            return 200, {"value": [{"name": f} for f in self.files]}
        if method == "GET" and path == "me/drive/root:/ASPA":
            return (200, {"id": "folder-1"}) if self.files else (404, None)
        if method == "POST" and path.endswith("/lists"):
            self.lists[body["displayName"]] = f"list-{len(self.lists)}"
            return 201, {"id": self.lists[body["displayName"]]}
        return (204, None) if method == "DELETE" else (201, {"id": "x"})


class FakeDataverse:
    def __init__(self, flows=(), requests=()):
        self.flows, self.requests, self.calls = list(flows), list(requests), []

    def __call__(self, method, path, body):
        self.calls.append((method, path))
        if method == "GET" and path.startswith("workflows") and "name%20eq" in path.replace(" ", "%20"):
            return 200, {"value": [{"name": "RequestApproval", "statecode": 0}]}
        if method == "GET" and path.startswith("workflows"):
            return 200, {"value": self.flows}
        if method == "GET" and path.startswith("cpr_purchaserequests?$select=cpr_requestnumber"):
            return 200, {"value": [{"cpr_requestnumber": "PR-1"}] * 5}
        if method == "GET" and path.startswith("cpr_purchaserequests"):
            return 200, {"value": self.requests}
        return 204, None


def test_check_prints_names_and_counts_only(capsys):
    g = FakeGraph(lists={"ASPA Equipment requests": "l1", "ASPA quotes": "l2"}, items=10, files=["ASPA-Stock.xlsx"])
    dv = FakeDataverse(flows=[{"workflowid": "w1", "name": "ASPA02 Weekday stock check", "statecode": 1}])
    assert aspa_lab.main(["check"], graph_send=g, dv_send=dv) == 0
    out = capsys.readouterr().out
    assert "INFO list ASPA Equipment requests: 10 items" in out and "ASPA02 Weekday stock check (on)" in out
    assert "RequestApproval off" in out
    assert not re.search(r"sharepoint\.com|site-1|w1\b|@", out)


def test_prepare_list_plans_one_list_and_ten_items(capsys):
    g = FakeGraph()
    aspa_lab.main(["prepare-list", "--dry-run"], graph_send=g)
    plan = [l for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN")]
    assert sum("# list ASPA Equipment requests" in l for l in plan) == 1
    assert sum("# item " in l for l in plan) == 10


def test_prepare_practice_writes_assets_locally(tmp_path, capsys):
    written = []
    g = FakeGraph()
    aspa_lab.main(["prepare-practice", "--downloads", str(tmp_path)], graph_send=g,
                  writer=lambda p, today: written.append((p.name, today)), today=date(2027, 2, 15))
    assert written == [("ASPA-Assets.xlsx", date(2027, 2, 15))]
    out = capsys.readouterr().out
    assert "ASPA Maintenance tickets: 8 items" in out and "ASPA reports: created" in out


def test_teardown_touches_only_aspa_things(capsys):
    g = FakeGraph(lists={"ASPA Equipment requests": "l1", "ASPA reports": "l4", "Documents": "d1"}, files=["a.xlsx"])
    dv = FakeDataverse(flows=[{"workflowid": "w1", "name": "ASPA04 New request triage", "statecode": 1}],
                       requests=[{"cpr_purchaserequestid": "r1", "cpr_title": "ASPA test request"}])
    aspa_lab.main(["teardown"], graph_send=g, dv_send=dv)
    assert [p for m, p in dv.calls if m == "DELETE"] == ["workflows(w1)", "cpr_purchaserequests(r1)"]
    assert [p for m, p in g.calls if m == "DELETE"] == ["sites/site-1/lists/l1", "sites/site-1/lists/l4",
                                                        "me/drive/items/folder-1"]     # never 'Documents'

    assert ("PATCH", "workflows(w1)") in dv.calls


def test_flows_off_patches_only_flows_that_are_on(capsys):
    dv = FakeDataverse(flows=[{"workflowid": "w1", "name": "ASPA02 Quote mail", "statecode": 1},
                              {"workflowid": "w2", "name": "ASPA02 Request receipt", "statecode": 0}])
    aspa_lab.main(["flows-off"], dv_send=dv)
    assert [c for c in dv.calls if c[0] != "GET"] == [("PATCH", "workflows(w1)")]
    out = capsys.readouterr().out
    assert "ASPA02 Quote mail: turned off" in out and "ASPA02 Request receipt: already off" in out


def test_practice_inbox_has_the_twelve_emails():
    html = (ROOT / "src/practice/inbox.html").read_text(encoding="utf-8")
    subjects = re.findall(r'^\s*\["([^"]+)", "', html, flags=re.M)
    assert subjects == ["Asset register", "Ticket receipts", "High-priority alert", "Only what matters", "Tell the lead",
                        "Site routing", "When Teams fails", "Weekly service list", "What's due",
                        "Urgent purchase requests", "Prove it: tickets", "Prove it: schedule"]


def test_no_real_identifiers_in_src():
    bad = re.compile(r"onmicro" r"soft\.com|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
    for f in (ROOT / "src").rglob("*"):
        if f.is_file() and f.suffix in (".py", ".json", ".csv", ".html"):
            assert not bad.search(f.read_text(encoding="utf-8")), f

