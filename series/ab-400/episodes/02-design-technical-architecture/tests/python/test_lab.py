"""Offline tests for src/scripts/ab400_02_lab.py: no tenant, every request goes to an in-memory fake.
Run: python -m pytest tests/python -q   (from the episode folder)"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "scripts"))
import ab400_02_lab as lab  # noqa: E402


class Fake:
    """Answers the handful of requests the script makes; records every write."""

    def __init__(self, rule_on_server: bool = True, rows=None):
        self.rule_on_server = rule_on_server
        self.rows = list(rows or [])
        self.writes: list[tuple[str, str]] = []

    def __call__(self, method, path, body):
        p = unquote(path)
        if method == "GET":
            if p.startswith("EntityDefinitions"):
                return 404, {"error": {"message": "not found"}}
            if p.startswith("cpr_purchaserequests"):
                m = re.search(r"startswith\(cpr_title,'([^']+)'\)|cpr_title eq '([^']+)'", p)
                prefix, exact = m.groups()
                hits = [r for r in self.rows if (prefix and r["cpr_title"].startswith(prefix)) or r["cpr_title"] == exact]
                return 200, {"value": hits}
            return 200, {"value": []}
        self.writes.append((method, p.split("?")[0]))
        if method == "POST" and p == "cpr_purchaserequests":
            if body.get("cpr_solesource") and not body.get("cpr_justification") and self.rule_on_server:
                return 400, {"error": {"message": "A sole-source request needs a justification."}}
            row = dict(body, cpr_purchaserequestid=f"id-{len(self.rows) + 1}")
            self.rows.append(row)
            return 201, row
        if method == "DELETE":
            rid = re.search(r"\(([^)]+)\)", p).group(1)
            self.rows = [r for r in self.rows if r["cpr_purchaserequestid"] != rid]
            return 204, None
        raise AssertionError(f"unexpected {method} {p}")


def test_probe_reports_the_rule_message_and_creates_nothing(capsys):
    fake = Fake(rule_on_server=True)
    assert lab.main(["probe-rule"], transport=fake) == 0
    out = capsys.readouterr().out
    assert "HTTP 400: A sole-source request needs a justification." in out
    assert fake.rows == []


def test_probe_deletes_its_row_when_the_rule_is_form_scoped(capsys):
    fake = Fake(rule_on_server=False)
    assert lab.main(["probe-rule"], transport=fake) == 1
    assert fake.rows == []                      # created, then deleted again
    assert ("DELETE", "cpr_purchaserequests(id-1)") in fake.writes
    assert "did not run on the server" in capsys.readouterr().out


def test_ensure_demo_row_is_idempotent():
    fake = Fake()
    lab.main(["ensure-demo-row"], transport=fake)
    lab.main(["ensure-demo-row"], transport=fake)
    assert [r["cpr_title"] for r in fake.rows] == [lab.DEMO_TITLE]


def test_teardown_deletes_only_tagged_rows_and_dry_run_deletes_nothing():
    rows = [{"cpr_purchaserequestid": "a", "cpr_title": "AB400-02 Budget check demo"},
            {"cpr_purchaserequestid": "b", "cpr_title": "PR for printer toner"}]
    fake = Fake(rows=rows)
    lab.main(["teardown", "--dry-run"], transport=fake)
    assert fake.writes == []
    lab.main(["teardown"], transport=fake)
    assert [r["cpr_title"] for r in fake.rows] == ["PR for printer toner"]
