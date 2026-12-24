"""Runs ab210_lab.py against an in-memory Dataverse: the data plan, bootstrap, idempotent seed, check, guarded teardown.
No tenant, no network. Run: python -m pytest -q tests"""
import datetime as dt
import itertools
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "scripts"))
import ab210_lab as lab  # noqa: E402

SEED_DAY = dt.date(2027, 1, 18)
GUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
KEYS = {"accounts": "accountid", "contacts": "contactid", "leads": "leadid", "opportunities": "opportunityid",
        "territories": "territoryid", "competitors": "competitorid", "publishers": "publisherid",
        "solutions": "solutionid"}
OPTIONS = {
    ("account", "industrycode"): ["Accounting", "Business Services", "Consulting", "Durable Manufacturing", "Financial",
                                  "Food and Tobacco Processing", "Service Retail", "Transportation", "Wholesale"],
    ("lead", "industrycode"): ["Business Services", "Consulting", "Financial", "Service Retail", "Transportation",
                               "Wholesale"],
    ("lead", "leadsourcecode"): ["Advertisement", "Employee Referral", "External Referral", "Partner", "Public Relations",
                                 "Seminar", "Trade Show", "Web", "Word of Mouth", "Other"],
    ("lead", "purchasetimeframe"): ["Immediate", "This Quarter", "Next Quarter", "This Year", "Unknown"],
    ("opportunity", "msdyn_forecastcategory"): ["Pipeline", "Best Case", "Committed", "Omitted", "Won", "Lost"],
}


class Fake:
    def __init__(self):
        self.data = {k: [] for k in KEYS}
        self.data["accounts"].append({"accountid": "keep-1", "name": "Someone else's account", "description": None})
        self.ids = (f"id-{n}" for n in itertools.count(1))
        self.calls, self.closes = [], []

    def _filter(self, rows, flt):
        if not flt:
            return rows
        m = re.fullmatch(r"startswith\((\w+),'(.*)'\)", flt)
        if m:
            col, val = m.groups()
            return [r for r in rows if (r.get(col) or "").startswith(val.replace("''", "'"))]
        m = re.fullmatch(r"(\w+) eq '(.*)'", flt)
        col, val = m.groups()
        return [r for r in rows if r.get(col) == val.replace("''", "'")]

    def __call__(self, method, path, body):
        self.calls.append((method, path))
        if path == "WhoAmI":
            return 200, {"UserId": "user-1"}
        m = re.match(r"EntityDefinitions\(LogicalName='(\w+)'\)/Attributes\(LogicalName='(\w+)'\)", path)
        if m:
            labels = OPTIONS[m.groups()]
            return 200, {"OptionSet": {"Options": [{"Value": 100 + i, "Label": {"UserLocalizedLabel": {"Label": x}}}
                                                   for i, x in enumerate(labels)]}, "GlobalOptionSet": None}
        if method == "POST" and path in ("WinOpportunity", "LoseOpportunity"):
            opp_id = re.search(r"opportunities\((.+)\)", body["OpportunityClose"]["opportunityid@odata.bind"]).group(1)
            row = next(r for r in self.data["opportunities"] if r["opportunityid"] == opp_id)
            row["statecode"] = 1 if path == "WinOpportunity" else 2
            row["statuscode"] = body["Status"]
            self.closes.append((path, body))
            return 204, None
        m = re.fullmatch(r"leads\((.+)\)/Microsoft\.Dynamics\.CRM\.QualifyLead", path)
        if m:
            assert body == {"CreateAccount": False, "CreateContact": False, "CreateOpportunity": False, "Status": 3}
            row = next(r for r in self.data["leads"] if r["leadid"] == m.group(1))
            row["statecode"], row["statuscode"] = 1, 3
            return 200, {"value": []}
        m = re.fullmatch(r"(\w+)(?:\(([^)]*)\))?(?:\?(.*))?", path)
        es, rid, query = m.groups()
        rows = self.data[es]
        key = KEYS[es]
        if method == "GET":
            q = dict(part.split("=", 1) for part in (query or "").split("&") if part)
            out = self._filter(rows, unquote(q.get("$filter", "")))
            if "$top" in q:
                out = out[: int(q["$top"])]
            return 200, {"value": [dict(r) for r in out]}
        if method == "POST":
            row = {k: v for k, v in body.items() if "@odata.bind" not in k}
            row[key] = next(self.ids)
            row.setdefault("statecode", 0)
            row["_binds"] = {k: v for k, v in body.items() if "@odata.bind" in k}
            if es == "contacts":
                row["fullname"] = f"{body['firstname']} {body['lastname']}"
            rows.append(row)
            return 201, dict(row)
        target = next(r for r in rows if r[key] == rid)
        if method == "PATCH":
            target.update(body)
            return 204, None
        if method == "DELETE":
            rows.remove(target)
            return 204, None
        raise AssertionError(path)


def run(fake, *args, capsys=None):
    rc = lab.main(list(args), transport=fake)
    out = capsys.readouterr().out if capsys else ""
    return rc, out


def test_plan_counts_and_uniqueness():
    p = lab.plan(SEED_DAY)
    assert len(p["accounts"]) == 8 and len(p["contacts"]) == 32
    outcomes = [x["outcome"] for x in p["leads"]]
    assert (outcomes.count("qualified"), outcomes.count("disqualified"), outcomes.count("open")) == (110, 110, 80)
    opp = [x["outcome"] for x in p["opportunities"]]
    assert (opp.count("won"), opp.count("lost"), opp.count("open")) == (70, 60, 70)
    assert len({x["topic"] for x in p["leads"]}) == 300
    assert len({x["name"] for x in p["opportunities"]}) == 200
    emails = [x["email"] for x in p["leads"]] + [c["email"] for c in p["contacts"]]
    assert len(set(emails)) == len(emails) and all(e.endswith("@example.com") for e in emails)
    assert lab.plan(SEED_DAY) == p   # deterministic


def test_dates_fit_the_learn_minimums():
    p = lab.plan(SEED_DAY)
    two_years = SEED_DAY - dt.timedelta(days=730)
    closed_leads = [x for x in p["leads"] if x["outcome"] != "open"]
    assert all(lab.HISTORY_START <= x["created"] < SEED_DAY for x in p["leads"])
    assert sum(x["outcome"] == "qualified" and x["created"] >= two_years for x in closed_leads) >= 40
    assert sum(x["outcome"] == "disqualified" and x["created"] >= two_years for x in closed_leads) >= 40
    won = [o for o in p["opportunities"] if o["outcome"] == "won"]
    lost = [o for o in p["opportunities"] if o["outcome"] == "lost"]
    assert len(won) >= 40 and len(lost) >= 40
    for o in won + lost:
        assert o["created"] < o["close"] < SEED_DAY
    assert sum(o["actual"] > 0 for o in won) > 10   # premium forecasting: more than 10 closed with actual values
    for o in p["opportunities"]:
        if o["outcome"] == "open":
            assert o["close"] > SEED_DAY and o["forecast"] in ("Pipeline", "Best case", "Committed", "Omitted")


def test_planted_stories():
    s = lab.stories(lab.plan(SEED_DAY))
    q, n = s["partner_transport"]
    q2, n2 = s["other"]
    assert n >= 10 and q / n > q2 / n2 + 0.2            # story 1: partner transportation leads qualify more often
    assert s["lost_iberia_q3"] >= 5 and s["lost_iberia_q3_tailwind"] > s["lost_iberia_q3"] / 2   # story 2
    w = s["wins_current_quarter"]
    assert w["DACH"] > w["Iberia"] > 0                   # story 3


def test_stories_hold_for_any_seed_day():
    day = dt.date(2027, 1, 4)
    while day < dt.date(2027, 7, 1):                      # weekly seed days through the first half of 2027
        s = lab.stories(lab.plan(day))
        w = s["wins_current_quarter"]
        assert w["DACH"] > 1.5 * w["Iberia"] > 0, day
        q, n = s["partner_transport"]
        q2, n2 = s["other"]
        assert q / n > q2 / n2 + 0.2, day
        assert s["lost_iberia_q3_tailwind"] > s["lost_iberia_q3"] / 2, day
        day += dt.timedelta(days=7)


def test_bootstrap_seed_check_idempotent(capsys):
    fake = Fake()
    assert run(fake, "bootstrap")[0] == 0
    assert run(fake, "bootstrap")[0] == 0
    assert len(fake.data["territories"]) == 4 and len(fake.data["solutions"]) == 1
    europe = next(t for t in fake.data["territories"] if t["name"] == "Europe")
    iberia = next(t for t in fake.data["territories"] if t["name"] == "Iberia")
    assert iberia["_binds"]["parentterritoryid@odata.bind"] == f"/territories({europe['territoryid']})"
    assert run(fake, "seed", "--seed-day", SEED_DAY.isoformat())[0] == 0
    leads, opps = fake.data["leads"], fake.data["opportunities"]
    assert len(leads) == 300 and len(opps) == 200
    assert [sum(r["statecode"] == s for r in leads) for s in (0, 1, 2)] == [80, 110, 110]
    assert [sum(r["statecode"] == s for r in opps) for s in (0, 1, 2)] == [70, 70, 60]
    assert all(r["description"].startswith(lab.MARK) for es in ("accounts", "contacts", "leads", "opportunities")
               for r in fake.data[es] if r[KEYS[es]] != "keep-1")
    assert all(r["overriddencreatedon"].endswith("T09:00:00Z") for r in leads + opps)
    tailwind = [b for p, b in fake.closes if p == "LoseOpportunity" and "competitorid@odata.bind" in b["OpportunityClose"]]
    assert tailwind and all(b["Status"] == lab.OPP_OUTSOLD for b in tailwind)
    calls = len(fake.calls)
    capsys.readouterr()
    rc, out = run(fake, "seed", "--seed-day", SEED_DAY.isoformat(), capsys=capsys)
    assert rc == 0 and "WROTE 0 rows" in out                       # second run writes nothing
    assert all(m == "GET" for m, _ in fake.calls[calls:])
    rc, out = run(fake, "check", "--episode", "7", "--seed-day", SEED_DAY.isoformat(), capsys=capsys)
    assert rc == 0 and "80/110/110" in out and "70/70/60" in out and "story 3" in out
    assert not GUID.search(out) and "id-" not in out               # names and counts only


def test_check_before_bootstrap_reports_missing(capsys):
    rc, out = run(Fake(), "check", "--episode", "2", capsys=capsys)
    assert rc == 1 and "MISSING solution" in out


def test_seed_needs_bootstrap(capsys):
    rc, out = run(Fake(), "seed", capsys=capsys)
    assert rc == 1 and "run bootstrap first" in out


def test_dry_run_writes_nothing():
    fake = Fake()
    assert run(fake, "bootstrap", "--dry-run")[0] == 0
    assert run(fake, "seed", "--dry-run", "--seed-day", SEED_DAY.isoformat())[0] == 0
    assert all(m == "GET" for m, _ in fake.calls)


def test_teardown_is_guarded_and_keeps_unmarked_rows(capsys):
    fake = Fake()
    run(fake, "bootstrap")
    run(fake, "seed", "--seed-day", SEED_DAY.isoformat())
    rc, out = run(fake, "teardown", capsys=capsys)
    assert rc == 2 and "--confirm AB210" in out
    assert run(fake, "teardown", "--confirm", "AB210")[0] == 0
    assert [r["name"] for r in fake.data["accounts"]] == ["Someone else's account"]
    assert not fake.data["leads"] and not fake.data["opportunities"] and not fake.data["territories"]
    assert len(fake.data["solutions"]) == 1 and len(fake.data["publishers"]) == 1   # customizations stay
