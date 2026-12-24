"""Offline tests for src/scripts/ppl34_lab.py against an in-memory Dataverse (no tenant)."""
import datetime as dt
import json
import re
import sys
import urllib.parse
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "scripts"))
import ppl34_lab as lab  # noqa: E402

TODAY = dt.date(2027, 1, 11)
PRIO = {"Low": 726060000, "Normal": 726060001, "High": 726060002, "Urgent": 726060003}
STAT = {"New": 726060000, "Scheduled": 726060001, "In progress": 726060002, "Done": 726060003, "Cancelled": 726060004}


class FakeDV:
    def __init__(self, rule_active=True, privileges=(), app_roles=()):
        self.rows = {"cpr_facilities": [], "cpr_maintenancejobs": []}
        self.rule_active, self.privileges, self.app_roles = rule_active, set(privileges), list(app_roles)
        self.calls = []

    def __call__(self, method, path, body):
        self.calls.append((method, path, body))
        p = urllib.parse.unquote(path)
        if p.startswith("EntityDefinitions") and "EntitySetName" in p:
            name = re.search(r"LogicalName='(\w+)'", p).group(1)
            return 200, {"EntitySetName": {"cpr_facility": "cpr_facilities", "cpr_maintenancejob": "cpr_maintenancejobs"}[name]}
        if "PicklistAttributeMetadata" in p:
            opts = PRIO if "cpr_priority" in p else STAT
            return 200, {"OptionSet": {"Options": [{"Value": v, "Label": {"UserLocalizedLabel": {"Label": k}}}
                                                   for k, v in opts.items()]}}
        if "ManyToOneRelationships" in p:
            return 200, {"value": [{"ReferencingAttribute": "cpr_facility",
                                    "ReferencingEntityNavigationPropertyName": "cpr_Facility"}]}
        if p.startswith("solutions"):
            return 200, {"value": [{"solutionid": "s1"}]}
        if p.startswith("roles?"):
            return 200, {"value": [{"roleid": "r1", "name": "Facilities Technician"}]}
        if p.startswith("roles(r1)/roleprivileges_association"):
            return 200, {"value": [{"name": n} for n in self.privileges]}
        if p.startswith("appmodules?"):
            return 200, {"value": [{"appmoduleid": "a1", "name": "Contoso Facilities Desk"}]}
        if p.startswith("appmodules(a1)/appmoduleroles_association"):
            return 200, {"value": [{"name": n} for n in self.app_roles]}
        es = p.split("?")[0].split("(")[0]
        if method == "GET" and es in self.rows:
            m = re.search(r"cpr_name eq '(.*)'", p)
            rows = self.rows[es]
            if m:
                rows = [r for r in rows if r["cpr_name"] == m.group(1).replace("''", "'")]
            return 200, {"value": rows[:1] if "$top=1" in p else rows}
        if method == "POST" and es in self.rows:
            if es == "cpr_maintenancejobs" and self.rule_active and body.get("cpr_priority") == PRIO["Urgent"] \
                    and not body.get("cpr_duedate"):
                return 400, {"error": {"message": lab.RULE_MESSAGE}}
            key = "cpr_facilityid" if es == "cpr_facilities" else "cpr_maintenancejobid"
            row = dict(body, **{key: f"id{len(self.rows[es])}"})
            self.rows[es].append(row)
            return 201, row
        if method == "DELETE":
            return 204, None
        return 404, None


def test_seed_is_fictional_and_complete():
    data = lab.load_seed()
    assert len(data["facilities"]) == 5 and len(data["jobs"]) == 30
    names = {f["name"] for f in data["facilities"]}
    assert all(j["facility"] in names for j in data["jobs"])
    assert {j["priority"] for j in data["jobs"]} <= set(PRIO) and {j["status"] for j in data["jobs"]} <= set(STAT)
    text = json.dumps(data).lower()
    assert "@" not in text and "http" not in text


def test_seed_uses_values_read_from_the_tenant_and_is_idempotent(capsys):
    fake = FakeDV()
    assert lab.main(["seed"], transport=fake, today=TODAY) == 0
    assert len(fake.rows["cpr_facilities"]) == 5 and len(fake.rows["cpr_maintenancejobs"]) == 30
    job = next(r for r in fake.rows["cpr_maintenancejobs"] if r["cpr_name"] == "Service lift 2")
    assert job["cpr_priority"] == PRIO["High"] and job["cpr_jobstatus"] == STAT["Scheduled"]
    assert job["cpr_duedate"] == "2027-01-15" and job["cpr_contractorneeded"] is True
    assert job["cpr_Facility@odata.bind"].startswith("/cpr_facilities(")
    assert lab.main(["seed"], transport=fake, today=TODAY) == 0
    assert len(fake.rows["cpr_maintenancejobs"]) == 30
    assert "0 new jobs" in capsys.readouterr().out


def test_dry_run_writes_nothing():
    fake = FakeDV()
    assert lab.main(["seed", "--dry-run"], transport=fake, today=TODAY) == 0
    assert not any(m == "POST" for m, _, _ in fake.calls)


def test_probe_rule_reports_the_server_side_message(capsys):
    assert lab.main(["probe-rule"], transport=FakeDV(rule_active=True), today=TODAY) == 0
    assert lab.RULE_MESSAGE in capsys.readouterr().out


def test_probe_rule_cleans_up_when_the_rule_is_not_on_the_server(capsys):
    fake = FakeDV(rule_active=False)
    assert lab.main(["probe-rule"], transport=fake, today=TODAY) == 1
    assert any(m == "DELETE" for m, _, _ in fake.calls)
    assert "did not run on the server" in capsys.readouterr().out


def test_access_shows_the_gotcha_then_the_fix(capsys):
    gotcha = FakeDV(privileges={"prvReadAppModule"}, app_roles=["Facilities Technician"])
    assert lab.main(["access"], transport=gotcha) == 1
    out = capsys.readouterr().out
    assert "NO READ cpr_maintenancejob" in out and "shared with Facilities Technician" in out
    fixed = FakeDV(privileges={"prvReadAppModule", "prvCreatecpr_maintenancejob", "prvReadcpr_maintenancejob",
                               "prvWritecpr_maintenancejob", "prvAppendcpr_maintenancejob",
                               "prvAppendTocpr_maintenancejob", "prvReadcpr_facility", "prvAppendTocpr_facility"},
                   app_roles=["Facilities Technician"])
    assert lab.main(["access"], transport=fixed) == 0
    assert "Delete" not in capsys.readouterr().out.split("cpr_maintenancejob:")[1].split("\n")[0]


def test_access_matches_privilege_names_without_case(capsys):
    # Dataverse returns the table part as the schema name, e.g. prvReadcpr_Maintenancejob (24 Dec 2026)
    fixed = FakeDV(privileges={"prvReadAppModule", "prvReadcpr_Maintenancejob", "prvWritecpr_Maintenancejob",
                               "prvReadcpr_Facility", "prvAppendTocpr_Facility"},
                   app_roles=["Facilities Technician"])
    assert lab.main(["access"], transport=fixed) == 0
    out = capsys.readouterr().out
    assert "OK      cpr_maintenancejob: Read, Write" in out and "NO READ" not in out
