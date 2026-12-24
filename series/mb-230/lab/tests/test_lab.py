"""Offline tests for the MB-230 lab kit: an in-memory fake replaces the Dataverse Web API (tests only; the kit itself
runs against your environment). Run: python3 -m pytest -q tests"""
import json
import re
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
import mb230_lab as kit  # noqa: E402
from historical import historical_cases  # noqa: E402

KEYS = {"subjects": "subjectid", "products": "productid", "accounts": "accountid", "contacts": "contactid",
        "knowledgearticles": "knowledgearticleid", "incidents": "incidentid", "annotations": "annotationid",
        "languagelocales": "languagelocaleid", "uomschedules": "uomscheduleid", "uoms": "uomid",
        "slakpiinstances": "slakpiinstanceid"}
LAB_EMAIL = "lab.account@lab.example"


class FakeApi:
    def __init__(self):
        self.t = {k: [] for k in KEYS}
        self.n = 0
        self.calls = []
        self.t["languagelocales"] = [{"languagelocaleid": "L1033", "localeid": 1033, "code": "en-US", "statecode": 0},
                                     {"languagelocaleid": "L2070", "localeid": 2070, "code": "pt-PT", "statecode": 0}]
        self.t["uomschedules"] = [{"uomscheduleid": "S1", "name": "Default Unit"}]
        self.t["uoms"] = [{"uomid": "U1", "name": "Primary Unit", "_uomscheduleid_value": "S1", "isschedulebaseuom": True}]

    def _id(self, es):
        self.n += 1
        return f"{es[:3]}-{self.n}"

    def whoami(self):
        return {"id": "me", "email": LAB_EMAIL, "name": "lab account"}

    def find(self, entityset, select, formatted=False, **eq):
        return [dict(r) for r in self.t[entityset] if all(r.get(k) == v for k, v in eq.items())]

    def create(self, entityset, body, key):
        row = {k: v for k, v in body.items() if not k.endswith("@odata.bind")}
        for k, v in body.items():
            if k.endswith("@odata.bind"):
                row["_" + k.split("@")[0].split("_")[0] + "_value"] = v.split("(")[1].rstrip(")")
        row[key] = self._id(entityset)
        if entityset == "contacts":
            row["fullname"] = f"{body['firstname']} {body['lastname']}"
        if entityset == "knowledgearticles":
            row.setdefault("statecode", 0)
            row["islatestversion"] = True
        if entityset == "incidents":
            row["statecode"] = 0
        if entityset == "products":
            row["statecode"] = 2
        self.t[entityset].append(row)
        self.calls.append(("create", entityset))
        return row[key]

    def _row(self, entityset, rid):
        return next(r for r in self.t[entityset] if r[KEYS[entityset]] == rid)

    def update(self, entityset, rid, body):
        self._row(entityset, rid).update(body)
        self.calls.append(("update", entityset))

    def delete(self, entityset, rid):
        self.t[entityset] = [r for r in self.t[entityset] if r[KEYS[entityset]] != rid]
        self.calls.append(("delete", entityset))

    def action(self, name, body):
        self.calls.append(("action", name))
        if name == "CreateKnowledgeArticleTranslation":
            src = self._row("knowledgearticles", body["Source"]["knowledgearticleid"])
            new = dict(src, knowledgearticleid=self._id("knowledgearticles"), statecode=0, islatestversion=True,
                       _languagelocaleid_value=body["Language"]["languagelocaleid"])
            new.pop("importsequencenumber", None)
            self.t["knowledgearticles"].append(new)
            return {"knowledgearticleid": new["knowledgearticleid"]}
        if name == "CloseIncident":
            rid = body["IncidentResolution"]["incidentid@odata.bind"].split("(")[1].rstrip(")")
            self._row("incidents", rid).update(statecode=1, statuscode=body["Status"])
            return {}
        raise AssertionError(name)

    def bound(self, entityset, rid, name, body):
        assert name == "PublishProductHierarchy"
        self._row(entityset, rid)["statecode"] = 0
        self.calls.append(("bound", name))
        return {}


@pytest.fixture()
def data():
    return kit.load_seed(), kit.load_historical()


def test_historical_json_matches_generator(data):
    assert data[1] == historical_cases()


def test_plan_offline_sends_nothing(data):
    pl = kit.Planner()
    created = kit.Seeder(pl, *data, out=lambda s: None).run()
    assert created > 80 and all(w[0] in ("create", "update", "action") for w in pl.writes)


def test_seed_creates_everything_once(data):
    seed, hist = data
    api = FakeApi()
    kit.Seeder(api, seed, hist, out=lambda s: None).run()
    t = api.t
    assert len(t["subjects"]) == 4 and len(t["accounts"]) == 2 and len(t["contacts"]) == 6
    assert len(t["products"]) == 3 and all(p["statecode"] == 0 for p in t["products"])
    sender = next(c for c in t["contacts"] if c["fullname"] == "Casey Morgan")
    assert sender["emailaddress1"] == LAB_EMAIL
    published = [a for a in t["knowledgearticles"] if a["statecode"] == 3]
    assert len(published) == 15 and len([a for a in t["knowledgearticles"] if a["statecode"] == 0]) == 1
    pt = [a for a in published if a["_languagelocaleid_value"] == "L2070"]
    assert sorted(a["title"] for a in pt) == sorted(x["title"] for x in seed["translations"])
    assert len([c for c in t["incidents"] if c["statecode"] == 0]) == 10
    assert len([c for c in t["incidents"] if c["statecode"] == 1]) == 60
    assert len(t["annotations"]) == sum(len(c["notes"]) for c in seed["open_cases"])
    assert all(r.get("importsequencenumber") == seed["marker"] for es in ("accounts", "contacts", "incidents", "products")
               for r in t[es])
    again = kit.Seeder(api, seed, hist, out=lambda s: None)
    before = len(api.calls)
    assert again.run() == 0 and len(api.calls) == before


def test_check_and_kb_check(data):
    seed, hist = data
    api = FakeApi()
    assert kit.check(api, seed, hist, out=lambda s: None) == 1
    kit.Seeder(api, seed, hist, out=lambda s: None).run()
    lines = []
    assert kit.check(api, seed, hist, out=lines.append) == 0 and lines[-1] == "Lab ready."
    lines = []
    kit.kb_check(api, out=lines.append)
    assert lines[-1].startswith("12 of 16 ")
    pt_rows = [l for l in lines if " pt-PT " in l]
    assert len(pt_rows) == 3 and all(l.rstrip().endswith("language") for l in pt_rows)


def test_copilot_language_table():
    assert kit.copilot_language("en-US") and kit.copilot_language("pt-BR") and kit.copilot_language("de-DE")
    assert not kit.copilot_language("pt-PT") and not kit.copilot_language("uk-UA") and not kit.copilot_language("")


def test_teardown_touches_only_seeded_rows(data):
    seed, hist = data
    api = FakeApi()
    kit.Seeder(api, seed, hist, out=lambda s: None).run()
    api.t["accounts"].append({"accountid": "keep-1", "name": "Fabrikam (not seeded)"})
    kit.teardown(api, seed, hist, out=lambda s: None)
    assert [a["name"] for a in api.t["accounts"]] == ["Fabrikam (not seeded)"]
    assert not api.t["incidents"] and not api.t["knowledgearticles"] and not api.t["contacts"]


def test_dry_run_teardown_writes_nothing(data):
    seed, hist = data
    api = FakeApi()
    kit.Seeder(api, seed, hist, out=lambda s: None).run()
    before = len(api.calls)
    pl = kit.Planner(api)
    kit.teardown(pl, seed, hist, out=lambda s: None)
    assert len(api.calls) == before and pl.writes


def test_data_rules(data):
    seed, hist = data
    by_skill = {}
    for c in hist:
        assert len(c["description"].split()) > 40, c["title"]
        by_skill[c["skill"]] = by_skill.get(c["skill"], 0) + 1
    assert by_skill == {"Warranty": 15, "Repairs": 15, "E-bike electrical": 15, "Orders": 15}
    for c in seed["open_cases"]:
        assert len(c["description"].split()) >= 38, c["title"]   # case summaries need about 38 words
    titles = [c["title"] for c in hist] + [c["title"] for c in seed["open_cases"]]
    assert len(titles) == len(set(titles))
    for a in seed["articles"] + seed["translations"] + seed["draft_articles"]:
        assert len(a["description"]) <= 155, a["title"]
    keys = {a["key"] for a in seed["articles"]}
    assert all(t["of"] in keys and t["of"] != "battery" for t in seed["translations"])  # battery is translated in the episode
    raw = (LAB / "data" / "seed.json").read_text(encoding="utf-8")
    assert not re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", raw, re.I)
    assert all(m.endswith(".example") for m in re.findall(r"[\w.-]+@([\w.-]+)", raw))


def test_sla_lists_kpi_instances_of_one_case():
    api = FakeApi()
    api.t["incidents"] = [{"incidentid": "c1", "title": "Brake cable snapped on a rental E-Bike X1",
                           "ticketnumber": "CAS-0001"}]
    api.t["slakpiinstances"] = [
        {"slakpiinstanceid": "k2", "_regarding_value": "c1", "name": "First response by", "createdon": "2",
         "status": 0, "status@OData.Community.Display.V1.FormattedValue": "In Progress"},
        {"slakpiinstanceid": "k1", "_regarding_value": "c1", "name": "First response by", "createdon": "1",
         "status": 2, "status@OData.Community.Display.V1.FormattedValue": "Canceled"},
        {"slakpiinstanceid": "k9", "_regarding_value": "other", "name": "Resolve by", "createdon": "3"}]
    lines = []
    assert kit.sla(api, "Brake cable snapped on a rental E-Bike X1", out=lines.append) == 0
    assert lines[0] == "CAS-0001 Brake cable snapped on a rental E-Bike X1: 2 SLA KPI instance(s)"
    assert "Canceled" in lines[2] and "In Progress" in lines[3]
    assert kit.sla(api, "No such case", out=lines.append) == 1
