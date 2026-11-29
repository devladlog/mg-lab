"""cpr_import.py: bodies with typed values and key binds, $batch format, owners, key readiness, failures reported."""
import json

import cpr_import as imp
from conftest import URL, FakeDataverse
from dv import DataverseClient


def importer(fake=None, plan=False, owners=None, batch_size=imp.BATCH_SIZE):
    schema = json.loads(imp.SCHEMA.read_text(encoding="utf-8"))
    return imp.Importer(DataverseClient(URL, token="t", transport=fake, plan=plan, out=lambda *_: None), schema, owners, batch_size)


def test_plan_prints_counts_and_one_sample_per_table():
    out = []
    assert imp.main(["--env-url", URL], out=out.append) == 0
    assert out[0] == "departments          8 rows  1 batch(es)  PATCH cpr_departments(cpr_code='OPS')"
    assert any(line.startswith("requests          1508 rows  4 batch(es)") for line in out)
    assert out[-1] == "14427 rows planned, nothing sent"


def test_a_request_body(schema):
    fake = FakeDataverse(schema, {"1a", "1b"})
    fake.users["alex.demo@contoso.com"] = "00000000-0000-0000-0000-00000000a1e7"
    i = importer(fake, owners={"alex": "alex.demo@contoso.com"})
    row = {"cpr_legacyref": "XL-2026-01504", "cpr_title": "Safety helmets for the Porto site", "cpr_status": "726060004",
           "cpr_revision": "1", "cpr_solesource": "false", "cpr_committedamount": "112.35", "cpr_submittedon": "",
           "cpr_CostCentreId@cpr_costcentre.cpr_code": "OPS-POR-01", "ownerid@systemuser.alias": "alex"}
    body = i.body("cpr_purchaserequest", "cpr_legacyref", row)
    assert body == {"cpr_title": "Safety helmets for the Porto site", "cpr_status": 726060004, "cpr_revision": 1,
                    "cpr_solesource": False, "cpr_committedamount": 112.35,
                    "cpr_CostCentreId@odata.bind": "/cpr_costcentres(cpr_code='OPS-POR-01')",
                    "ownerid@odata.bind": "/systemusers(00000000-0000-0000-0000-00000000a1e7)"}
    assert i.url("cpr_purchaserequest", "cpr_legacyref", "XL-2026-01504") == "cpr_purchaserequests(cpr_legacyref='XL-2026-01504')"


def test_quotes_in_key_values_are_escaped(schema):
    i = importer(FakeDataverse(schema, {"1a", "1b"}))
    body = i.body("account", "cpr_taxid", {"cpr_taxid": "LAB-TX-1", "name": "Margie's Office",
                                            "parentcustomerid_account@account.cpr_taxid": "O'Neil"})
    assert body["parentcustomerid_account@odata.bind"] == "/accounts(cpr_taxid='O''Neil')"
    assert i.url("account", "cpr_taxid", "O'Neil") == "accounts(cpr_taxid='O%27%27Neil')"


def test_batch_body_is_multipart_with_absolute_urls(schema):
    i = importer(FakeDataverse(schema, {"1a", "1b"}))
    text = i.batch_body([("cpr_departments(cpr_code='OPS')", {"cpr_name": "Operations"})], "batch_x").decode()
    assert text.startswith("--batch_x\r\nContent-Type: application/http\r\nContent-Transfer-Encoding: binary\r\n\r\n")
    assert f"PATCH {URL}/api/data/v9.2/cpr_departments(cpr_code='OPS') HTTP/1.1" in text
    assert text.endswith("--batch_x--\r\n")


def test_apply_sends_batches_of_at_most_500_and_counts(schema):
    fake = FakeDataverse(schema, {"1a", "1b"})
    out = []
    code = imp.main(["--env-url", URL, "--apply", "--tables", "departments,cost_centres,vendors,contacts,catalog_items,requests"],
                    transport=fake, out=out.append)
    assert code == 0
    sizes = [b.count("PATCH ") for b in fake.batches]
    assert max(sizes) <= 500 and sum(sizes) == 8 + 24 + 45 + 56 + 160 + 1508
    assert "requests          1508 rows  1508 upserted  0 failed" in out
    posts = [h for m, path, h, _ in fake.calls if m == "POST"]
    assert all(h["Prefer"] == "odata.continue-on-error" and h["Content-Type"].startswith("multipart/mixed; boundary=batch_") for h in posts)


def test_failed_rows_are_reported_and_the_exit_code_says_so(schema):
    fake = FakeDataverse(schema, {"1a", "1b"})
    fake.fail_marker = "cpr_code='SEC-POR-01'"
    out = []
    assert imp.main(["--env-url", URL, "--apply", "--tables", "cost_centres"], transport=fake, out=out.append) == 1
    assert "cost_centres        24 rows  23 upserted  1 failed" in out


def test_keys_must_be_active_before_upserts(schema):
    fake = FakeDataverse(schema, {"1a", "1b"})
    fake.key_status = "InProgress"
    out = []
    assert imp.main(["--env-url", URL, "--apply", "--tables", "departments"], transport=fake, out=out.append) == 1
    assert not fake.batches and any("wait for Active" in line for line in out)


def test_an_unknown_owner_stops_the_run(schema):
    fake = FakeDataverse(schema, {"1a", "1b"})
    out = []
    code = imp.main(["--env-url", URL, "--apply", "--tables", "requests", "--owner", "alex=nobody@contoso.com"],
                    transport=fake, out=out.append)
    assert code == 2 and out[-1].startswith("ERROR HTTP 404")


def test_alex_rows_are_created_as_alex(schema):
    fake = FakeDataverse(schema, {"1a", "1b"})
    fake.users["alex.demo@contoso.com"] = "00000000-0000-0000-0000-00000000a1e7"
    out = []
    code = imp.main(["--env-url", URL, "--apply", "--tables", "requests,request_lines", "--owner", "alex=alex.demo@contoso.com",
                     "--impersonate", "alex"], transport=fake, out=out.append)
    assert code == 0, out
    singles = [(p, h) for m, p, h, _ in fake.calls if m == "PATCH"]
    assert len(singles) == 38 + 101
    assert all(h["CallerObjectId"] == "11111111-0000-0000-0000-00000000a1e7" for _, h in singles)
    assert sum(b.count("PATCH ") for b in fake.batches) == 1508 - 38 + 3843 - 101
    assert "requests          1508 rows  1508 upserted  0 failed" in out


def test_impersonate_needs_an_owner():
    import pytest
    with pytest.raises(SystemExit):
        imp.main(["--env-url", URL, "--impersonate", "alex"], out=lambda *_: None)
