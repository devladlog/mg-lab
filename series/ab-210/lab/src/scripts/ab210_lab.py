#!/usr/bin/env python3
"""AB-210 Exam Prep lab data for your own Dynamics 365 Sales trial environment.
Run it as a user with the System Administrator role there: `bootstrap` and `seed` once, before episode 2; `check` is
read only and safe at any time (episodes 2 and 7 show it).

  python ab210_lab.py check [--episode N]                 # read only: names and counts, never ids or URLs
  python ab210_lab.py bootstrap [--dry-run]               # once, day 1: publisher, solution, territories, competitor
  python ab210_lab.py seed [--dry-run] [--seed-day D]     # idempotent: the fictional Contoso Smart Buildings history
  python ab210_lab.py teardown --confirm AB210 [--dry-run]  # only when you have finished the series

What it writes (every row carries the marker "[AB210 lab]" at the start of its description):
- bootstrap: publisher Contoso Sales Lab (prefix csl) and the empty unmanaged solution AB210 Lab; territories Europe >
  Iberia, DACH, Nordics (manager: the signed-in user); competitor Tailwind Traders. Business units, teams, roles, the
  product catalog and every customization are built step by step in their episodes, never here.
- seed: 8 accounts, 32 contacts, 300 leads (110 qualified, 110 disqualified, 80 open) and 200 opportunities (70 won,
  60 lost, 70 open). Created dates are backdated with overriddencreatedon (from 5 Jan 2026); opportunities close with
  backdated actual close dates. Three planted stories: partner-referred transportation leads qualify more often
  (scoring, AB210-07/08); Tailwind Traders is the competitor on most lost Iberia deals of Q3 2026 (Sales Research Agent,
  AB210-11); DACH wins more than Iberia in the current quarter (forecast and goals, AB210-07).
People, companies and e-mail addresses are invented (domain example.com, reserved). Nothing is ever e-mailed.
Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (dvlite); prints names and counts only, never ids, URLs or tokens.
"""
from __future__ import annotations

import argparse
import datetime as dt
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

MARK = "[AB210 lab]"
PUBLISHER = {"uniquename": "contososaleslab", "friendlyname": "Contoso Sales Lab", "customizationprefix": "csl",
             "customizationoptionvalueprefix": 52100, "description": f"{MARK} publisher of the AB-210 lab solution"}
SOLUTION = {"uniquename": "AB210Lab", "friendlyname": "AB210 Lab", "version": "1.0.0.0",
            "description": f"{MARK} every AB-210 customization goes here"}
TERRITORIES = [("Europe", None), ("Iberia", "Europe"), ("DACH", "Europe"), ("Nordics", "Europe")]
COMPETITOR = "Tailwind Traders"
SEED_DAY_FILE = Path(__file__).resolve().parent / "seed-day.txt"   # local, not secret: the day `seed` ran
HISTORY_START = dt.date(2026, 1, 5)
STORY_Q3 = (dt.date(2026, 7, 1), dt.date(2026, 9, 30))

# account name, country, territory, industry label
ACCOUNTS = [
    ("Fabrikam Logistics", "Portugal", "Iberia", "Transportation"),
    ("Northwind Markets", "Spain", "Iberia", "Wholesale"),
    ("Coho Winery", "Portugal", "Iberia", "Food and Tobacco Processing"),
    ("Litware Studios", "Germany", "DACH", "Business Services"),
    ("Tailspin Toys", "Austria", "DACH", "Durable Manufacturing"),
    ("Woodgrove Bank", "Switzerland", "DACH", "Financial"),
    ("Wide World Importers", "Sweden", "Nordics", "Transportation"),
    ("Adventure Works Cycles", "Norway", "Nordics", "Service Retail"),
]
CITIES = {"Portugal": ["Lisbon", "Porto", "Braga"], "Spain": ["Madrid", "Valencia", "Seville"],
          "Germany": ["Munich", "Hamburg", "Cologne"], "Austria": ["Vienna", "Graz"], "Switzerland": ["Zurich", "Basel"],
          "Sweden": ["Stockholm", "Gothenburg"], "Norway": ["Oslo", "Bergen"], "Denmark": ["Copenhagen"],
          "Finland": ["Helsinki"]}
REGION_COUNTRIES = {"Iberia": ["Portugal", "Spain"], "DACH": ["Germany", "Austria", "Switzerland"],
                    "Nordics": ["Sweden", "Norway", "Denmark", "Finland"]}
FIRST = ["Ana", "Bruno", "Carla", "Diogo", "Elena", "Felix", "Greta", "Hugo", "Ines", "Jonas", "Klara", "Lukas",
         "Marta", "Nils", "Olga", "Pedro", "Rita", "Sven", "Teresa", "Ulrich"]
LAST = ["Almeida", "Brandt", "Castro", "Dahl", "Eriksen", "Fischer", "Gomes", "Hansen", "Ibarra", "Jensen", "Keller",
        "Lindqvist", "Moreira", "Nyberg", "Ortega", "Pereira", "Quist", "Richter", "Sousa", "Toivonen"]
PROSPECTS = ["Alpine Ski House", "Bellows College", "Best For You Organics", "Blue Yonder Airlines",
             "City Power & Light", "Coho Vineyard", "Consolidated Messenger", "First Up Consultants", "Fourth Coffee",
             "Graphic Design Institute", "Humongous Insurance", "Lamna Healthcare", "Lucerne Publishing",
             "Margie's Travel", "Munson's Pickles", "Nod Publishers", "Relecloud", "School of Fine Art",
             "Southridge Video", "The Phone Company", "Trey Research", "VanArsdel", "Wingtip Toys", "A. Datum"]
SOURCES = ["Partner", "Web", "Trade Show", "Advertisement", "Employee Referral", "Word of Mouth"]
INDUSTRIES = ["Transportation", "Wholesale", "Financial", "Business Services", "Service Retail", "Consulting"]
TIMEFRAMES = ["Immediate", "This Quarter", "Next Quarter", "This Year", "Unknown"]
OFFERS = ["Room occupancy sensors", "Booking panels", "Air quality sensors", "Workplace analytics subscription",
          "Installation days", "Meeting room starter kits"]
DISQUALIFY = {"Lost": 4, "Cannot Contact": 5, "No Longer Interested": 6, "Canceled": 7}
LEAD_QUALIFIED = 3            # lead statuscode Qualified (state 1)
OPP_WON, OPP_CANCELED, OPP_OUTSOLD = 3, 4, 5   # opportunity statuscode values (states Won 1, Lost 2)


def quarter_start(d: dt.date) -> dt.date:
    return dt.date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)


def between(rng: random.Random, a: dt.date, b: dt.date) -> dt.date:
    return a + dt.timedelta(days=rng.randint(0, max((b - a).days, 0)))


def plan(seed_day: dt.date) -> dict:
    """The fictional data set: deterministic for a given seed day (dates of the open pipeline follow the seed day)."""
    rng = random.Random(210)
    last_closed = seed_day - dt.timedelta(days=1)
    qs = quarter_start(seed_day)
    accounts = [{"name": n, "country": c, "territory": t, "industry": i, "city": CITIES[c][0]} for n, c, t, i in ACCOUNTS]
    contacts = []
    for k in range(32):
        a = accounts[k % 8]
        f, l = FIRST[k % 20], LAST[(k * 7 + k // 20) % 20]
        contacts.append({"firstname": f, "lastname": l, "account": a["name"],
                         "email": f"{f}.{l}@example.com".lower(), "jobtitle": ["Facilities manager", "Head of operations",
                                                                              "Procurement lead", "IT manager"][k % 4]})
    leads = []
    for k in range(300):
        region = ["Iberia", "DACH", "Nordics"][k % 3]
        country = REGION_COUNTRIES[region][(k // 3) % len(REGION_COUNTRIES[region])]
        source = SOURCES[(k * 5 + k // 7) % 6]
        industry = INDUSTRIES[(k * 3 + k // 11) % 6]
        company = f"{PROSPECTS[k % 24]} {CITIES[country][k % len(CITIES[country])]}"
        f, l = FIRST[(k * 3) % 20], LAST[(k * 11 + 3) % 20]
        created = between(rng, HISTORY_START, seed_day - dt.timedelta(days=2))
        propensity = (0.35 + (0.25 if source == "Partner" else 0) + (0.15 if industry == "Transportation" else 0)
                      + (0.10 if source in ("Employee Referral", "Trade Show") else 0) + rng.uniform(-0.30, 0.30))
        leads.append({"key": k, "topic": f"{OFFERS[k % 6]} for {company} (L-{k + 1:03d})", "firstname": f, "lastname": l,
                      "company": company, "country": country, "city": CITIES[country][k % len(CITIES[country])],
                      "region": region, "source": source, "industry": industry, "timeframe": TIMEFRAMES[k % 5],
                      "budget": 4000 + (k * 7919) % 96000, "created": created, "propensity": propensity,
                      "email": f"{f}.{l}.{k:03d}@example.com".lower(), "outcome": "open"})
    # the 80 most recent leads stay open; the 220 older ones close: best 110 by propensity qualified, rest disqualified
    by_age = sorted(leads, key=lambda x: (x["created"], x["key"]))
    closed = by_age[:220]
    for i, ld in enumerate(sorted(closed, key=lambda x: (-x["propensity"], x["key"]))):
        ld["outcome"] = "qualified" if i < 110 else "disqualified"
        ld["reason"] = None if i < 110 else list(DISQUALIFY)[i % 4]
    opps = []
    for k in range(200):
        a = accounts[(k * 5 + k // 9) % 8]
        value = 5000 + (k * 6151) % 115000
        opps.append({"key": k, "name": f"{a['name']}: {OFFERS[k % 6].lower()} (O-{k + 1:03d})", "account": a["name"],
                     "territory": a["territory"], "value": value, "outcome": "open", "competitor": False})
    # outcomes: 70 won, 60 lost, 70 open (deterministic positions)
    for k, o in enumerate(opps):
        o["outcome"] = "won" if k % 20 < 7 else "lost" if k % 20 < 13 else "open"
    current_q_wins = {"DACH": 0, "Iberia": 0}
    for o in opps:
        if o["outcome"] == "open":
            o["created"] = between(rng, seed_day - dt.timedelta(days=120), seed_day - dt.timedelta(days=2))
            o["close"] = between(rng, seed_day + dt.timedelta(days=10), seed_day + dt.timedelta(days=180))
            o["forecast"] = ["Pipeline", "Best case", "Committed", "Pipeline", "Omitted"][o["key"] % 5]
            continue
        o["created"] = between(rng, HISTORY_START, last_closed - dt.timedelta(days=30))
        # history closes before the current quarter, so only story 3 decides what this quarter has won
        end = qs - dt.timedelta(days=1) if qs - dt.timedelta(days=1) > o["created"] + dt.timedelta(days=20) else last_closed
        o["close"] = between(rng, o["created"] + dt.timedelta(days=20), min(end, last_closed))
        if o["outcome"] == "lost" and o["territory"] == "Iberia":
            # story 2: Iberia losses land in Q3 2026 with Tailwind Traders when the history reaches that far
            if STORY_Q3[1] <= last_closed and o["key"] % 3 != 0:
                o["created"] = between(rng, dt.date(2026, 4, 1), dt.date(2026, 6, 20))
                o["close"] = between(rng, STORY_Q3[0], STORY_Q3[1])
                o["competitor"] = True
        o["forecast"] = "Won" if o["outcome"] == "won" else "Lost"
    # story 3: the latest wins fall in the current quarter, DACH ahead of Iberia
    quota = {"DACH": 6, "Iberia": 2}
    wins = [o for o in opps if o["outcome"] == "won" and o["territory"] in quota]
    # DACH's biggest wins and Iberia's smallest land in this quarter: DACH ahead whatever the seed day
    wins.sort(key=lambda x: (x["territory"] != "DACH", -x["value"] if x["territory"] == "DACH" else x["value"]))
    for i, o in enumerate(wins):
        if current_q_wins[o["territory"]] >= quota[o["territory"]]:
            continue
        o["close"] = max(qs, seed_day - dt.timedelta(days=3 + i)) if seed_day > qs else seed_day
        o["created"] = min(o["created"], o["close"] - dt.timedelta(days=20))
        current_q_wins[o["territory"]] += 1
    for o in opps:
        o["actual"] = round(o["value"] * (0.9 + 0.2 * ((o["key"] * 37) % 10) / 10), 2) if o["outcome"] == "won" else 0
    return {"accounts": accounts, "contacts": contacts, "leads": leads, "opportunities": opps,
            "seed_day": seed_day, "current_quarter_start": qs}


class Meta:
    """Option values by label (labels can differ slightly between releases: matched without case)."""

    def __init__(self, dv: Dataverse):
        self.dv, self.cache = dv, {}

    def options(self, table: str, column: str) -> dict:
        key = (table, column)
        if key not in self.cache:
            body = self.dv.get(f"EntityDefinitions(LogicalName='{table}')/Attributes(LogicalName='{column}')/"
                               "Microsoft.Dynamics.CRM.PicklistAttributeMetadata?$select=LogicalName"
                               "&$expand=OptionSet($select=Options),GlobalOptionSet($select=Options)")
            sets = [body.get("OptionSet") or {}, body.get("GlobalOptionSet") or {}]
            self.cache[key] = {o["Label"]["UserLocalizedLabel"]["Label"].strip().lower(): o["Value"]
                               for s in sets for o in s.get("Options", [])}
        return self.cache[key]

    def value(self, table: str, column: str, label: str) -> int:
        opts = self.options(table, column)
        v = opts.get(label.strip().lower())
        if v is None:
            raise SystemExit(f"MISSING option '{label}' in {table}.{column}: fix the label in ab210_lab.py first")
        return v


def marked(dv: Dataverse, entity_set: str, select: str) -> list[dict]:
    return dv.all(entity_set, f"startswith(description,'{quote_odata(MARK)}')", select)


def lab_user(dv: Dataverse) -> str:
    return dv.get("WhoAmI")["UserId"]


def bootstrap(dv: Dataverse) -> int:
    pub = dv.first("publishers", f"uniquename eq '{PUBLISHER['uniquename']}'", "publisherid")
    if pub:
        pub_id = pub["publisherid"]
        print(f"OK      publisher {PUBLISHER['friendlyname']} (prefix csl) exists")
    else:
        pub_id = (dv.write("POST", "publishers", dict(PUBLISHER), "publisher Contoso Sales Lab") or {}).get("publisherid")
    if dv.first("solutions", f"uniquename eq '{SOLUTION['uniquename']}'", "solutionid"):
        print(f"OK      solution {SOLUTION['friendlyname']} exists")
    else:
        body = dict(SOLUTION)
        if pub_id:
            body["publisherid@odata.bind"] = f"/publishers({pub_id})"
        dv.write("POST", "solutions", body, "solution AB210 Lab (unmanaged, empty)")
    me = lab_user(dv)
    ids = {r["name"]: r["territoryid"] for r in marked(dv, "territories", "territoryid,name")}
    for name, parent in TERRITORIES:
        if name in ids:
            continue
        body = {"name": name, "description": f"{MARK} sales territory", "managerid@odata.bind": f"/systemusers({me})"}
        if parent and ids.get(parent):
            body["parentterritoryid@odata.bind"] = f"/territories({ids[parent]})"
        ids[name] = (dv.write("POST", "territories", body, f"territory {name}") or {}).get("territoryid")
    if not marked(dv, "competitors", "competitorid"):
        dv.write("POST", "competitors", {"name": COMPETITOR, "description": f"{MARK} fictional competitor"},
                 f"competitor {COMPETITOR}")
    print(f"{'WOULD WRITE' if dv.dry_run else 'WROTE'} {len(dv.log)} rows (publisher, solution, 4 territories, "
          f"1 competitor when complete)")
    return 0


def seed(dv: Dataverse, seed_day: dt.date, state_file: Path | None = None) -> int:
    meta = Meta(dv)
    p = plan(seed_day)
    terr = {r["name"]: r["territoryid"] for r in marked(dv, "territories", "territoryid,name")}
    comp = marked(dv, "competitors", "competitorid,name")
    if (len(terr) < 4 or not comp) and not dv.dry_run:
        print("MISSING territories or competitor: run bootstrap first")
        return 1
    comp_id = comp[0]["competitorid"] if comp else None

    acc = {r["name"]: r["accountid"] for r in marked(dv, "accounts", "accountid,name")}
    for a in p["accounts"]:
        if a["name"] in acc:
            continue
        body = {"name": a["name"], "description": f"{MARK} customer account", "address1_country": a["country"],
                "address1_city": a["city"], "industrycode": meta.value("account", "industrycode", a["industry"])}
        if terr.get(a["territory"]):
            body["territoryid@odata.bind"] = f"/territories({terr[a['territory']]})"
        acc[a["name"]] = (dv.write("POST", "accounts", body, f"account {a['name']}") or {}).get("accountid")

    con = {r["emailaddress1"] for r in marked(dv, "contacts", "contactid,emailaddress1")}
    for c in p["contacts"]:
        if c["email"] in con:
            continue
        body = {"firstname": c["firstname"], "lastname": c["lastname"], "emailaddress1": c["email"],
                "jobtitle": c["jobtitle"], "description": f"{MARK} contact"}
        if acc.get(c["account"]):
            body["parentcustomerid_account@odata.bind"] = f"/accounts({acc[c['account']]})"
        dv.write("POST", "contacts", body, f"contact {c['firstname']} {c['lastname']}")

    existing = {r["subject"]: r for r in marked(dv, "leads", "leadid,subject,statecode")}
    for ld in p["leads"]:
        row = existing.get(ld["topic"])
        if not row:
            body = {"subject": ld["topic"], "firstname": ld["firstname"], "lastname": ld["lastname"],
                    "companyname": ld["company"], "emailaddress1": ld["email"], "address1_city": ld["city"],
                    "address1_country": ld["country"], "budgetamount": ld["budget"],
                    "leadsourcecode": meta.value("lead", "leadsourcecode", ld["source"]),
                    "industrycode": meta.value("lead", "industrycode", ld["industry"]),
                    "purchasetimeframe": meta.value("lead", "purchasetimeframe", ld["timeframe"]),
                    "description": f"{MARK} {ld['region']} lead", "overriddencreatedon": f"{ld['created']}T09:00:00Z"}
            row = {"leadid": (dv.write("POST", "leads", body, f"lead {ld['topic']}") or {}).get("leadid"),
                   "statecode": 0}
        if row.get("statecode", 0) != 0 or ld["outcome"] == "open" or not row.get("leadid"):
            continue
        if ld["outcome"] == "qualified":
            dv.write("POST", f"leads({row['leadid']})/Microsoft.Dynamics.CRM.QualifyLead",
                     {"CreateAccount": False, "CreateContact": False, "CreateOpportunity": False,
                      "Status": LEAD_QUALIFIED}, f"qualify lead {ld['topic']}")
        else:
            dv.write("PATCH", f"leads({row['leadid']})", {"statecode": 2, "statuscode": DISQUALIFY[ld["reason"]]},
                     f"disqualify lead {ld['topic']} ({ld['reason']})")

    existing = {r["name"]: r for r in marked(dv, "opportunities", "opportunityid,name,statecode")}
    for o in p["opportunities"]:
        row = existing.get(o["name"])
        if not row:
            body = {"name": o["name"], "estimatedvalue": o["value"], "estimatedclosedate": o["close"].isoformat(),
                    "description": f"{MARK} {o['territory']} opportunity", "isrevenuesystemcalculated": False,
                    "msdyn_forecastcategory": meta.value("opportunity", "msdyn_forecastcategory", o["forecast"])
                    if o["outcome"] == "open" else None,
                    "overriddencreatedon": f"{o['created']}T09:00:00Z"}
            body = {k: v for k, v in body.items() if v is not None}
            if acc.get(o["account"]):
                body["customerid_account@odata.bind"] = f"/accounts({acc[o['account']]})"
            row = {"opportunityid": (dv.write("POST", "opportunities", body, f"opportunity {o['name']}") or {})
                   .get("opportunityid"), "statecode": 0}
        if row.get("statecode", 0) != 0 or o["outcome"] == "open" or not row.get("opportunityid"):
            continue
        close = {"subject": f"{'Won' if o['outcome'] == 'won' else 'Lost'}: {o['name']}",
                 "opportunityid@odata.bind": f"/opportunities({row['opportunityid']})",
                 "actualend": o["close"].isoformat(), "description": f"{MARK} close"}
        if o["outcome"] == "won":
            close["actualrevenue"] = o["actual"]
            dv.write("POST", "WinOpportunity", {"OpportunityClose": close, "Status": OPP_WON},
                     f"win opportunity {o['name']}")
        else:
            if o["competitor"] and comp_id:
                close["competitorid@odata.bind"] = f"/competitors({comp_id})"
            dv.write("POST", "LoseOpportunity", {"OpportunityClose": close,
                                                 "Status": OPP_OUTSOLD if o["competitor"] else OPP_CANCELED},
                     f"lose opportunity {o['name']}")
    if state_file and not dv.dry_run and not state_file.exists():
        state_file.write_text(seed_day.isoformat() + "\n", encoding="utf-8")
    print(f"{'WOULD WRITE' if dv.dry_run else 'WROTE'} {len(dv.log)} rows and actions (complete set: 8 accounts, "
          f"32 contacts, 300 leads with 220 closes, 200 opportunities with 130 closes)")
    return 0


def stories(p: dict) -> dict:
    leads = [x for x in p["leads"] if x["outcome"] != "open"]

    def rate(sel):
        s = [x for x in leads if sel(x)]
        return (sum(x["outcome"] == "qualified" for x in s), len(s))
    pt = rate(lambda x: x["source"] == "Partner" and x["industry"] == "Transportation")
    other = rate(lambda x: not (x["source"] == "Partner" and x["industry"] == "Transportation"))
    lost_iberia_q3 = [o for o in p["opportunities"] if o["outcome"] == "lost" and o["territory"] == "Iberia"
                      and STORY_Q3[0] <= o["close"] <= STORY_Q3[1]]
    qs = p["current_quarter_start"]
    wins_q = {t: round(sum(o["actual"] for o in p["opportunities"] if o["outcome"] == "won" and o["territory"] == t
                           and qs <= o["close"] <= p["seed_day"]), 2) for t in ("Iberia", "DACH", "Nordics")}
    return {"partner_transport": pt, "other": other, "lost_iberia_q3": len(lost_iberia_q3),
            "lost_iberia_q3_tailwind": sum(o["competitor"] for o in lost_iberia_q3), "wins_current_quarter": wins_q}


def check(dv: Dataverse, episode: int, seed_day: dt.date) -> int:
    ok = True
    sol = dv.first("solutions", f"uniquename eq '{SOLUTION['uniquename']}'", "solutionid")
    print(f"{'OK     ' if sol else 'MISSING'} solution {SOLUTION['friendlyname']} (publisher Contoso Sales Lab, csl)")
    ok = ok and bool(sol)
    terr = sorted(r["name"] for r in marked(dv, "territories", "name"))
    print(f"{'OK     ' if len(terr) == 4 else 'MISSING'} territories: {', '.join(terr) or 'none'}")
    ok = ok and len(terr) == 4
    counts = {
        "accounts": len(marked(dv, "accounts", "accountid")),
        "contacts": len(marked(dv, "contacts", "contactid")),
    }
    leads = marked(dv, "leads", "leadid,statecode")
    opps = marked(dv, "opportunities", "opportunityid,statecode")
    counts["leads open/qualified/disqualified"] = "/".join(str(sum(r["statecode"] == s for r in leads)) for s in (0, 1, 2))
    counts["opportunities open/won/lost"] = "/".join(str(sum(r["statecode"] == s for r in opps)) for s in (0, 1, 2))
    for k, v in counts.items():
        print(f"INFO    seeded {k}: {v}")
    seeded = len(leads) >= 300 and len(opps) >= 200
    if episode >= 3:
        print(f"{'OK     ' if seeded else 'MISSING'} seed complete (needed from AB210-03 on; AB210-07 needs it a day old)")
        ok = ok and seeded
    if episode in (7, 8, 11):
        s = stories(plan(seed_day))
        q, n = s["partner_transport"]
        q2, n2 = s["other"]
        print(f"INFO    story 1: partner transportation leads qualified {q} of {n}; all others {q2} of {n2}")
        print(f"INFO    story 2: lost Iberia deals in Q3 2026: {s['lost_iberia_q3']}, with Tailwind Traders: "
              f"{s['lost_iberia_q3_tailwind']}")
        print(f"INFO    story 3: won revenue this quarter by territory (EUR): {s['wins_current_quarter']}")
        print("INFO    scoring minimum (Learn): 40 qualified + 40 disqualified leads, 40 won + 40 lost opportunities")
    return 0 if ok else 1


def teardown(dv: Dataverse) -> int:
    for entity_set, key, name in [("opportunities", "opportunityid", "name"), ("leads", "leadid", "subject"),
                                  ("contacts", "contactid", "fullname"), ("accounts", "accountid", "name"),
                                  ("competitors", "competitorid", "name"), ("territories", "territoryid", "name")]:
        for r in marked(dv, entity_set, f"{key},{name}"):
            dv.write("DELETE", f"{entity_set}({r[key]})", None, f"{entity_set[:-1]} {r[name]}")
    print(f"{len(dv.log)} deletions{' planned (dry run)' if dv.dry_run else ''}; the solution, the publisher and the "
          f"configuration you built in the episodes stay (the trial environment is deleted with the trial)")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "bootstrap", "seed", "teardown"])
    ap.add_argument("--episode", type=int, default=14)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--confirm")
    ap.add_argument("--seed-day", type=dt.date.fromisoformat, default=None,
                    help="the day the seed ran (YYYY-MM-DD); default today (UTC)")
    a = ap.parse_args(argv)
    today = dt.datetime.now(dt.timezone.utc).date()
    state = None if transport else SEED_DAY_FILE
    if a.seed_day:
        seed_day = a.seed_day
    elif a.command == "check" and state and state.exists():
        seed_day = dt.date.fromisoformat(state.read_text(encoding="utf-8").strip())
    else:
        seed_day = today
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    if a.command == "check":
        return check(dv, a.episode, seed_day)
    if a.command == "bootstrap":
        return bootstrap(dv)
    if a.command == "seed":
        return seed(dv, seed_day, state)
    if a.confirm != "AB210":
        print("teardown deletes every AB210 lab row: run it with --confirm AB210, when you have finished with the lab")
        return 2
    return teardown(dv)


if __name__ == "__main__":
    sys.exit(main())
