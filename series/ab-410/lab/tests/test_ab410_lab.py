"""Runs ab410_lab.py against an in-memory Dataverse: metadata discovery, idempotent seed, check, guarded teardown."""
import itertools
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "scripts"))
import ab410_lab as lab  # noqa: E402

TABLES = {
    lab.APP: ("cpr_supplierapplications", "cpr_companyname", "cpr_supplierapplicationid"),
    lab.DOC: ("cpr_supplierdocuments", "cpr_documentname", "cpr_supplierdocumentid"),
    lab.POL: ("cpr_supplierpolicies", "cpr_policyname", "cpr_supplierpolicyid"),
    lab.CAT: ("cpr_suppliercategories", "cpr_categoryname", "cpr_suppliercategoryid"),
}
SET_KEY = {v[0]: v[2] for v in TABLES.values()} | {"accounts": "accountid", "contacts": "contactid",
                                                    "solutions": "solutionid"}


def opts(labels, start=183420000):
    return {"Options": [{"Value": start + i, "Label": {"UserLocalizedLabel": {"Label": x}}} for i, x in enumerate(labels)]}


class Fake:
    def __init__(self, with_nn=True):
        self.data = {k: [] for k in SET_KEY}
        self.data["solutions"].append({"solutionid": "s1", "uniquename": "AB410Lab"})
        self.links = []
        self.with_nn = with_nn
        self.ids = (f"id-{n}" for n in itertools.count(1))
        self.calls = []

    def __call__(self, method, path, body):
        self.calls.append((method, path))
        m = re.match(r"EntityDefinitions\(LogicalName='(\w+)'\)(.*)", path)
        if m:
            table, rest = m.groups()
            if table not in TABLES:
                return 404, {"error": {"message": "not found"}}
            es, name, pk = TABLES[table]
            if rest.startswith("?"):
                return 200, {"EntitySetName": es, "PrimaryNameAttribute": name, "PrimaryIdAttribute": pk}
            if "/Attributes(LogicalName='cpr_stage')" in rest:
                return 200, {"OptionSet": opts(lab.STAGES), "GlobalOptionSet": None}
            if "cpr_risklevel" in rest or "cpr_appliestorisklevel" in rest:
                return 200, {"OptionSet": None, "GlobalOptionSet": opts(lab.RISKS, 183420100)}
            if "cpr_documenttype" in rest:
                return 200, {"OptionSet": opts(lab.DOCTYPES, 183420200), "GlobalOptionSet": None}
            if "/ManyToOneRelationships" in rest:
                return 200, {"value": [{"ReferencingAttribute": "cpr_contact", "ReferencedEntity": "contact", "ReferencingEntityNavigationPropertyName": "cpr_Contact"},
                                       {"ReferencingAttribute": "cpr_supplierapplication", "ReferencedEntity": lab.APP, "ReferencingEntityNavigationPropertyName": "cpr_SupplierApplication"},
                                       {"ReferencingAttribute": "owninguser", "ReferencedEntity": "systemuser", "ReferencingEntityNavigationPropertyName": "owninguser"}]}
            if "/ManyToManyRelationships" in rest:
                v = [{"SchemaName": "cpr_supplierapplication_suppliercategory", "Entity1LogicalName": lab.APP,
                      "Entity2LogicalName": lab.CAT}] if self.with_nn else []
                return 200, {"value": v}
            raise AssertionError(path)
        m = re.fullmatch(r"(\w+)(?:\(([^)]*)\))?(?:/(\w+)/\$ref)?(?:\?(.*))?", path)
        es, rid, nav, query = m.groups()
        rows = self.data[es]
        if method == "GET":
            q = unquote(query or "")
            f = re.search(r"\$filter=(\w+) eq '([^']*)'", q)
            out = [r for r in rows if not f or r.get(f.group(1)) == f.group(2)]
            return 200, {"value": out}
        if method == "POST" and nav:
            self.links.append((es, rid, nav, body["@odata.id"]))
            return 204, None
        if method == "POST":
            row = dict(body)
            row[SET_KEY[es]] = next(self.ids)
            if es == "contacts":
                row["fullname"] = f"{row['firstname']} {row['lastname']}"
            rows.append(row)
            return 201, row
        if method == "DELETE":
            self.data[es] = [r for r in rows if r[SET_KEY[es]] != rid]
            return 204, None
        if method == "PATCH":
            for r in rows:
                if r[SET_KEY[es]] == rid:
                    r.update(body)
            return 204, None
        raise AssertionError((method, path))


def test_plan_sizes_and_fictional_names():
    p = lab.plan()
    assert (len(p["accounts"]), len(p["contacts"]), len(p["apps"]), len(p["docs"]), len(p["policies"])) == (10, 20, 60, 150, 12)
    assert len({a["name"] for a in p["apps"]}) == 60
    assert all(a["name"].split()[0] in ("Fabrikam", "Northwind") for a in p["apps"])
    assert all(c["account"] in p["accounts"] for c in p["contacts"])


def test_seed_is_idempotent_and_uses_discovered_metadata(capsys):
    fake = Fake()
    assert lab.main(["seed"], transport=fake) == 0
    app = fake.data["cpr_supplierapplications"]
    assert len(app) == 60 and len(fake.data["cpr_supplierdocuments"]) == 150
    assert len(fake.data["contacts"]) == 20 and len(fake.data["accounts"]) == 10
    assert app[0]["cpr_stage"] in range(183420000, 183420005) and app[0]["cpr_risklevel"] >= 183420100
    assert "cpr_Contact@odata.bind" in app[0]
    assert "cpr_SupplierApplication@odata.bind" in fake.data["cpr_supplierdocuments"][0]
    assert len(fake.links) == 120
    writes = len([c for c in fake.calls if c[0] == "POST"])
    assert lab.main(["seed"], transport=fake) == 0
    assert len([c for c in fake.calls if c[0] == "POST"]) == writes      # second run writes nothing


def test_seed_without_nn_skips_links(capsys):
    fake = Fake(with_nn=False)
    assert lab.main(["seed"], transport=fake) == 0
    assert fake.links == [] and "category links skipped" in capsys.readouterr().out


def test_dry_run_writes_nothing():
    fake = Fake()
    assert lab.main(["seed", "--dry-run"], transport=fake) == 0
    assert not any(c[0] == "POST" for c in fake.calls)


def test_check_before_and_after_ab410_03(capsys):
    fake = Fake()
    assert lab.main(["check", "--episode", "4"], transport=fake) == 1          # tables empty: AB410-04 can't start
    lab.main(["seed"], transport=fake)
    assert lab.main(["check", "--episode", "4"], transport=fake) == 0
    out = capsys.readouterr().out
    assert "table cpr_supplierapplication: 60 rows" in out and "token" not in out.lower()


def test_teardown_needs_confirm_and_deletes_only_lab_rows():
    fake = Fake()
    lab.main(["seed"], transport=fake)
    fake.data["contacts"].append({"contactid": "real", "firstname": "Kept", "lastname": "Person", "description": None})
    assert lab.main(["teardown"], transport=fake) == 2
    assert lab.main(["teardown", "--confirm", "AB410"], transport=fake) == 0
    assert [c["contactid"] for c in fake.data["contacts"]] == ["real"]
    assert all(not fake.data[TABLES[t][0]] for t in TABLES)


def test_touch_resends_the_same_stage(capsys):
    fake = Fake()
    lab.main(["seed"], transport=fake)
    name = lab.plan()["apps"][3]["name"]
    before = [dict(r) for r in fake.data["cpr_supplierapplications"]]
    assert lab.main(["touch"], transport=fake) == 2
    assert lab.main(["touch", "--name", "Nobody Here"], transport=fake) == 1
    assert lab.main(["touch", "--name", name], transport=fake) == 0
    assert [c for c in fake.calls if c[0] == "PATCH"] and fake.data["cpr_supplierapplications"] == before
    assert "unchanged" in capsys.readouterr().out
