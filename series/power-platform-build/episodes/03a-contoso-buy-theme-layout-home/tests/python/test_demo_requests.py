"""The lab prep script that creates Alex's demo requests: impersonation header, schema values, idempotence, nothing sent in plan."""
import json
import sys

from conftest import SRC

sys.path.insert(0, str(SRC / "scripts"))
import demo_requests  # noqa: E402

ALEX = {"systemuserid": "00000000-0000-0000-0000-000000000001",
        "azureactivedirectoryobjectid": "00000000-0000-0000-0000-0000000000aa", "fullname": "Alex Demo"}
CENTRE = {"cpr_costcentreid": "00000000-0000-0000-0000-000000000020", "cpr_code": "OPS-LIS-01",
          "_cpr_departmentid_value": "00000000-0000-0000-0000-000000000010"}


class FakeDataverse:
    def __init__(self, existing=()):
        self.calls = []
        self.existing = list(existing)
        self.n = 100

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, headers, json.loads(body) if body else None))
        path = url.split("/api/data/v9.2/", 1)[1]
        if method == "GET" and path.startswith("systemusers"):
            return 200, {}, json.dumps({"value": [ALEX]}).encode()
        if method == "GET" and path.startswith("cpr_costcentres"):
            return 200, {}, json.dumps({"value": [CENTRE]}).encode()
        if method == "GET" and path.startswith("cpr_purchaserequests"):
            return 200, {}, json.dumps({"value": [{"cpr_title": t, "cpr_purchaserequestid": f"id-{t[:4]}"} for t in self.existing]}).encode()
        if method == "POST":
            self.n += 1
            return 201, {}, json.dumps({"cpr_purchaserequestid": f"00000000-0000-0000-0000-{self.n:012d}",
                                        "cpr_requestnumber": f"PR-{self.n:05d}"}).encode()
        return 200, {}, b"{}"


def run(command, fake):
    lines = []
    code = demo_requests.main([command, "--env-url", "https://contoso-dev.crm4.dynamics.com", "--user", "alex.demo@contoso.com"],
                              transport=fake, out=lines.append)
    return code, lines


def test_plan_sends_nothing():
    fake = FakeDataverse()
    code, lines = run("plan", fake)
    assert code == 0 and fake.calls == []
    assert lines[-1].endswith("nothing is sent") and len(lines) == 11


def test_apply_creates_ten_requests_and_lines_as_alex_with_schema_values():
    fake = FakeDataverse()
    code, lines = run("apply", fake)
    assert code == 0
    posts = [c for c in fake.calls if c[0] == "POST"]
    assert len(posts) == 20
    assert all(c[2]["CallerObjectId"] == ALEX["azureactivedirectoryobjectid"] for c in posts)
    schema = json.loads((SRC / "schema" / "contosoprocure.schema.json").read_text(encoding="utf-8"))
    status = dict(map(tuple, next(c for t in schema["tables"] if t["logicalName"] == "cpr_purchaserequest"
                                  for c in t["columns"] if c["logicalName"] == "cpr_status")["options"]))
    requests = [c[3] for c in posts if c[1].endswith("/cpr_purchaserequests")]
    assert [r["cpr_status"] for r in requests][:2] == [status["Closed"], status["Received"]]
    assert all(r["cpr_CostCentreId@odata.bind"] == f"/cpr_costcentres({CENTRE['cpr_costcentreid']})" for r in requests)
    lines_created = [c[3] for c in posts if c[1].endswith("/cpr_purchaserequestlines")]
    assert sum(lc["cpr_quantity"] * lc["cpr_unitprice"] for lc in lines_created) == 31670
    rollups = [c for c in fake.calls if "CalculateRollupField" in c[1]]
    assert len(rollups) == 10 and all("CallerObjectId" not in c[2] for c in rollups)
    assert "cpr_code eq 'OPS-LIS-01'" in next(c[1] for c in fake.calls if "cpr_costcentres" in c[1])


def test_apply_is_idempotent_by_title():
    data = json.loads((SRC / "data" / "alex-demo-requests.json").read_text(encoding="utf-8"))
    fake = FakeDataverse(existing=[r["title"] for r in data["requests"]])
    code, lines = run("apply", fake)
    assert code == 0 and not [c for c in fake.calls if c[0] == "POST"]
    assert sum(line.startswith("KEPT") for line in lines) == 10


def test_remove_deletes_only_alex_rows_with_known_titles():
    fake = FakeDataverse(existing=["Label printer tape", "Something Alex made by hand"])
    code, lines = run("remove", fake)
    deletes = [c for c in fake.calls if c[0] == "DELETE"]
    assert code == 0 and len(deletes) == 1 and lines == ["DELETED Label printer tape"]
    assert "_createdby_value eq " + ALEX["systemuserid"] in next(c[1] for c in fake.calls if c[1].split("v9.2/")[1].startswith("cpr_purchaserequests?"))


def test_the_script_never_signs_in_or_prints_the_token():
    text = (SRC / "scripts" / "demo_requests.py").read_text(encoding="utf-8")
    for forbidden in ("az login", "Get-Credential", "pac auth", "print(token", "print(self.token"):
        assert forbidden not in text
