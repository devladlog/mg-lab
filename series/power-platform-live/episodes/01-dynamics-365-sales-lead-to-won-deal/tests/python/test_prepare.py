"""ppl01_prepare.py against an in-memory Dataverse: what apply creates, that a second run creates nothing, that
products arriving as Draft are published, and that tear-down removes this episode's rows and nothing else."""
import json

import ppl01_prepare as prep
from conftest import SRC
from fakedv import FakeDataverse

SEED = json.loads((SRC / "seed" / "ppl01-demo-data.json").read_text(encoding="utf-8"))
SAMPLE = {"organizations": [{"organizationid": "org", "_basecurrencyid_value": "cur-1"}],
          "accounts": [{"accountid": "a1", "name": "Adventure Works (sample)"}]}


def posts(fake):
    return [p for m, p in fake.requests if m == "POST"]


def test_apply_creates_the_catalog_and_the_two_background_leads():
    fake = FakeDataverse(SAMPLE)
    assert prep.main(["apply"], transport=fake) == 0
    assert [p["productnumber"] for p in fake.tables["products"]] == ["PPL-SENSOR-KIT", "PPL-INSTALL"]
    assert [round(r["amount"], 2) for r in fake.tables["productpricelevels"]] == [480.00, 2500.00]
    assert fake.tables["pricelevels"][0]["_transactioncurrencyid_value"] == "cur-1"
    leads = {l["companyname"]: l for l in fake.tables["leads"]}
    assert set(leads) == {"Northwind Markets", "Litware Studios"}          # Dana Silva is typed on camera
    assert all(l["description"] == SEED["marker"] for l in leads.values())
    assert leads["Northwind Markets"]["purchasetimeframe"] == 2


def test_apply_twice_creates_nothing_the_second_time():
    fake = FakeDataverse(SAMPLE)
    prep.main(["apply"], transport=fake)
    before = len(posts(fake))
    prep.main(["apply"], transport=fake)
    assert len(posts(fake)) == before


def test_draft_products_are_published():
    fake = FakeDataverse(SAMPLE, product_state_on_create=2)
    prep.main(["apply"], transport=fake)
    assert all(p["statecode"] == 0 for p in fake.tables["products"])
    assert sum("PublishProductHierarchy" in p for p in posts(fake)) == 2


def test_apply_removes_an_on_camera_lead_left_by_an_earlier_take():
    old = {"leadid": "old", "subject": "Warehouse sensors for the Porto site", "companyname": "Fabrikam Logistics"}
    fake = FakeDataverse({**SAMPLE, "leads": [old]})
    prep.main(["apply"], transport=fake)
    assert all(l["leadid"] != "old" for l in fake.tables["leads"])


def test_teardown_removes_only_this_episodes_rows():
    keep_opp = {"opportunityid": "keep", "name": "4G Enabled Tablets (sample)"}
    deal = "Warehouse sensors for the Porto site"
    fake = FakeDataverse({**SAMPLE, "opportunities": [keep_opp, {"opportunityid": "o1", "name": deal}],
                          "quotes": [{"quoteid": "q1", "name": deal}], "salesorders": [{"salesorderid": "s1", "name": deal}],
                          "invoices": [{"invoiceid": "i1", "name": deal}]})
    prep.main(["apply"], transport=fake)
    prep.main(["teardown"], transport=fake)
    assert fake.tables["opportunities"] == [keep_opp]
    assert not fake.tables["quotes"] and not fake.tables["salesorders"] and not fake.tables["invoices"]
    assert not fake.tables["leads"] and not fake.tables["pricelevels"]
    assert fake.tables["accounts"] == SAMPLE["accounts"]


def test_dry_run_sends_no_writes(capsys):
    fake = FakeDataverse(SAMPLE)
    prep.main(["apply", "--dry-run"], transport=fake)
    assert all(m == "GET" for m, _ in fake.requests)
    assert "POST products" in capsys.readouterr().out


def test_check_reports_missing_sample_data(capsys):
    prep.main(["check"], transport=FakeDataverse({"organizations": SAMPLE["organizations"]}))
    assert "MISSING" in capsys.readouterr().out


def test_check_accepts_the_trials_own_demo_data_without_the_sample_suffix(capsys):
    trial = {"organizations": SAMPLE["organizations"], "accounts": [{"accountid": "a2", "name": "Fourth Coffee"}],
             "opportunities": [{"opportunityid": "o1", "name": "2 Cafe Duo for Fourth Coffee"}]}
    prep.main(["check"], transport=FakeDataverse(trial))
    assert "sample data: installed" in capsys.readouterr().out


def test_check_does_not_count_this_episodes_own_opportunities_as_sample_data(capsys):
    ours = {"organizations": SAMPLE["organizations"],
            "opportunities": [{"opportunityid": "o1", "name": SEED["leads"][0]["subject"]}]}
    prep.main(["check"], transport=FakeDataverse(ours))
    assert "MISSING" in capsys.readouterr().out
