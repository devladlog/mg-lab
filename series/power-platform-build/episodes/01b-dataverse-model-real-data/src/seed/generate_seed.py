"""Deterministic seed data for Contoso Procure: 18 months of a fictional facilities company's purchasing.

  python generate_seed.py            writes data/*.csv and data/edge_cases.json (same bytes on every run)
  python generate_seed.py --check    fails if the files in data/ differ from a fresh generation

Every name is fictional. E-mail domains end in .example, tax ids start with LAB-TX- and IBANs with XX00LAB, so nothing
can collide with a real company. CSV headers are Dataverse logical names; a lookup column is written as
<navigation property>@<target table>.<alternate key column>, which the import script turns into an @odata.bind.
"""
import argparse
import csv
import io
import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
SEED = 20261123
SNAPSHOT = date(2026, 11, 20)          # "today" for the data set
FIRST_DAY = date(2025, 5, 1)           # 18 months of history
BUDGET_YEAR = 2026                     # committed amounts count only for requests submitted this year
FINANCE_THRESHOLD = 10000
THREE_QUOTE_THRESHOLD = 2500
P = 726060000                          # choice values: option value prefix 72606, then a counter

STATUS = {name: P + i for i, name in enumerate([
    "Draft", "Submitted", "Manager approval", "Finance approval", "Approved", "Rejected", "Sourcing", "Ordered",
    "Partially received", "Received", "Closed", "Cancelled"])}
COMMITTING = {"Approved", "Sourcing", "Ordered", "Partially received", "Received", "Closed"}
ORDERED = {"Ordered", "Partially received", "Received", "Closed"}
CATEGORIES = ["Facilities maintenance", "Cleaning supplies", "Safety and PPE", "IT hardware", "Software and licences",
              "Office supplies", "Tools and equipment", "Vehicles and fleet", "Professional services"]
CAT = {name: P + i for i, name in enumerate(CATEGORIES)}
SITE = {"Lisbon": P, "Porto": P + 1, "Central": P + 2}

DEPARTMENTS = [("OPS", "Operations"), ("MNT", "Facilities Maintenance"), ("CLN", "Cleaning Services"),
               ("SEC", "Security Services"), ("ITS", "IT Services"), ("FIN", "Finance"), ("HRS", "People and HR"),
               ("PRC", "Procurement")]
DEPT_CATEGORIES = {
    "OPS": ["Safety and PPE", "Tools and equipment", "Facilities maintenance", "Vehicles and fleet"],
    "MNT": ["Facilities maintenance", "Tools and equipment", "Safety and PPE"],
    "CLN": ["Cleaning supplies", "Safety and PPE"],
    "SEC": ["Safety and PPE", "IT hardware", "Professional services"],
    "ITS": ["IT hardware", "Software and licences"],
    "FIN": ["Office supplies", "Software and licences", "Professional services"],
    "HRS": ["Office supplies", "Professional services"],
    "PRC": ["Office supplies", "Professional services", "Software and licences"]}
MANAGERS = {"OPS": "Sam Demo", "MNT": "Morgan Pereira", "CLN": "Inês Carvalho", "SEC": "Rui Batista",
            "ITS": "Dana Silva", "FIN": "Riley Demo", "HRS": "Teresa Gomes", "PRC": "Jordan Demo"}

# (name, unit, price low, price high) per category; 160 items in total.
ITEMS = {
    "Facilities maintenance": [("LED panel 60x60", "each", 28, 45), ("Door closer", "each", 35, 70), ("HVAC filter set", "pack", 40, 95),
        ("Emergency light", "each", 30, 60), ("Paint, white, 15 l", "each", 45, 80), ("Silicone sealant", "box", 25, 40),
        ("Ceiling tile", "box", 50, 90), ("Water pump repair kit", "each", 120, 260), ("Electrical cable 100 m", "each", 70, 140),
        ("Circuit breaker", "each", 15, 40), ("Plumbing fittings set", "pack", 30, 75), ("Fire door hinge", "pack", 20, 45),
        ("Thermostat, programmable", "each", 60, 150), ("Floor drain cover", "each", 18, 35), ("Gutter guard", "pack", 25, 55),
        ("Lock cylinder", "each", 25, 60), ("Air conditioning gas service", "each", 180, 420), ("Window seal kit", "pack", 15, 35)],
    "Cleaning supplies": [("Floor cleaner, 5 l", "each", 9, 18), ("Disinfectant, 5 l", "each", 12, 24), ("Microfibre cloths", "pack", 8, 16),
        ("Paper towels", "box", 18, 32), ("Toilet paper", "box", 20, 36), ("Trash bags 120 l", "box", 14, 26), ("Mop heads", "pack", 15, 30),
        ("Hand soap, 5 l", "each", 10, 20), ("Glass cleaner", "box", 16, 28), ("Degreaser, 5 l", "each", 14, 28),
        ("Nitrile gloves", "box", 7, 14), ("Scrubbing pads", "pack", 6, 12), ("Spray bottles", "pack", 9, 18), ("Wet floor signs", "each", 12, 25),
        ("Cleaning trolley", "each", 160, 320), ("Floor scrubber pads", "pack", 30, 60), ("Air freshener refills", "box", 20, 40),
        ("Vacuum bags", "pack", 12, 24)],
    "Safety and PPE": [("Safety helmet", "each", 14, 32), ("High-visibility vest", "each", 6, 14), ("Safety boots", "pair", 45, 95),
        ("Ear defenders", "each", 12, 28), ("Safety glasses", "each", 5, 15), ("Cut-resistant gloves", "pair", 6, 16),
        ("Fall arrest harness", "each", 90, 210), ("First aid kit", "each", 30, 75), ("Fire extinguisher, 6 kg", "each", 40, 85),
        ("Respirator mask", "box", 25, 55), ("Eyewash station", "each", 70, 160), ("Safety signage set", "pack", 25, 60),
        ("Hard hat lamp", "each", 18, 40), ("Knee pads", "pair", 12, 28), ("Rain jacket, hi-vis", "each", 25, 55),
        ("Lockout tagout kit", "each", 60, 140), ("Gas detector", "each", 280, 620), ("Spill kit", "each", 55, 130)],
    "IT hardware": [("Laptop, 14 inch", "each", 780, 1450), ("Monitor, 27 inch", "each", 190, 380), ("Docking station", "each", 140, 260),
        ("Rugged tablet", "each", 690, 1380), ("Smartphone", "each", 320, 780), ("Keyboard and mouse set", "each", 30, 70),
        ("Headset", "each", 45, 140), ("Network switch, 24 port", "each", 260, 640), ("Wireless access point", "each", 150, 380),
        ("Label printer", "each", 110, 260), ("Barcode scanner", "each", 120, 290), ("UPS, 1500 VA", "each", 220, 480),
        ("External drive, 2 TB", "each", 70, 130), ("Webcam", "each", 50, 120), ("Security camera", "each", 140, 360),
        ("Card reader", "each", 60, 150), ("Projector", "each", 450, 980), ("Thin client", "each", 280, 520)],
    "Software and licences": [("Office suite licence", "licence", 110, 260), ("CAD licence", "licence", 900, 2200),
        ("Antivirus licence", "licence", 25, 60), ("Fleet tracking subscription", "licence", 80, 190),
        ("Facilities management software", "licence", 400, 1200), ("Design software licence", "licence", 300, 700),
        ("Backup software licence", "licence", 150, 400), ("PDF editor licence", "licence", 60, 140),
        ("Project planning licence", "licence", 200, 520), ("Password manager licence", "licence", 30, 70),
        ("Remote support licence", "licence", 250, 600), ("E-signature subscription", "licence", 100, 260),
        ("Time tracking subscription", "licence", 60, 150), ("Survey tool licence", "licence", 50, 120),
        ("Mapping software licence", "licence", 180, 450), ("Accounting add-on licence", "licence", 220, 560),
        ("Ticketing system licence", "licence", 140, 360), ("Video conferencing licence", "licence", 90, 220)],
    "Office supplies": [("Printer paper A4", "box", 22, 38), ("Toner cartridge", "each", 60, 140), ("Ballpoint pens", "box", 5, 12),
        ("Notebooks", "pack", 9, 20), ("Desk organiser", "each", 12, 28), ("Whiteboard markers", "pack", 7, 15),
        ("Office chair", "each", 160, 420), ("Standing desk", "each", 380, 820), ("Filing cabinet", "each", 140, 320),
        ("Shredder", "each", 90, 240), ("Desk lamp", "each", 25, 60), ("Envelopes", "box", 10, 22), ("Sticky notes", "pack", 6, 14),
        ("Binders", "pack", 12, 26), ("Coffee machine", "each", 260, 680), ("Water dispenser", "each", 180, 420),
        ("Meeting room screen", "each", 600, 1400), ("Calculator", "each", 12, 35)],
    "Tools and equipment": [("Cordless drill", "each", 110, 260), ("Ladder, 3 m", "each", 90, 210), ("Tool kit, 120 pieces", "each", 80, 190),
        ("Angle grinder", "each", 70, 160), ("Pressure washer", "each", 220, 520), ("Multimeter", "each", 35, 110),
        ("Wet and dry vacuum", "each", 130, 290), ("Extension reel", "each", 30, 65), ("Work light, LED", "each", 35, 85),
        ("Hand truck", "each", 70, 160), ("Generator, 3 kW", "each", 520, 1150), ("Scaffold tower", "each", 650, 1500),
        ("Floor scrubber", "each", 1800, 4200), ("Leaf blower", "each", 140, 320), ("Laser level", "each", 90, 240),
        ("Welding machine", "each", 380, 950), ("Socket set", "each", 45, 110), ("Torque wrench", "each", 60, 150)],
    "Vehicles and fleet": [("Van tyre", "each", 95, 190), ("Vehicle service", "each", 220, 520), ("Fuel card top-up", "each", 300, 800),
        ("Roof rack", "each", 160, 380), ("Dash camera", "each", 80, 190), ("Vehicle battery", "each", 110, 240),
        ("Van shelving kit", "each", 420, 980), ("Brake pads set", "each", 70, 160), ("Wiper blades", "pair", 18, 40),
        ("Vehicle first aid kit", "each", 20, 45), ("Snow chains", "pair", 60, 140), ("Van rental, per day", "day", 70, 140),
        ("Electric van charger", "each", 900, 2100), ("Tow bar", "each", 260, 560), ("Vehicle wrap, branding", "each", 900, 2400),
        ("Parking sensor kit", "each", 120, 280), ("Cargo net", "each", 25, 60)],
    "Professional services": [("Electrician, per hour", "hour", 35, 60), ("Plumber, per hour", "hour", 35, 60),
        ("HVAC technician, per hour", "hour", 45, 75), ("Pest control visit", "each", 90, 220), ("Window cleaning service", "each", 180, 450),
        ("Fire safety inspection", "each", 250, 600), ("Elevator maintenance visit", "each", 300, 750), ("Training course, per person", "each", 180, 520),
        ("Translation, per page", "each", 20, 45), ("Legal review, per hour", "hour", 90, 180), ("Consulting day", "day", 650, 1100),
        ("Security guard, per day", "day", 140, 240), ("Waste collection, monthly", "each", 220, 560), ("Locksmith call-out", "each", 80, 190),
        ("Asbestos survey", "each", 600, 1600), ("Energy audit", "each", 900, 2400), ("Event setup service", "each", 400, 1100)],
}
VENDOR_BASES = ["Fabrikam", "Northwind", "Adventure Works", "Tailspin", "Wide World", "Litware", "Proseware", "Woodgrove",
                "Lamna", "Alpine", "Coho", "Fourth Coffee", "Margie's", "Trey", "Wingtip", "Lucerne", "Humongous", "Relecloud",
                "VanArsdel", "Bellows", "Blue Yonder", "Consolidated", "Southridge", "Tailwind", "Contoso Pharma"]
VENDOR_KINDS = {"Facilities maintenance": "Building Services", "Cleaning supplies": "Hygiene", "Safety and PPE": "Safety",
                "IT hardware": "Tech", "Software and licences": "Software", "Office supplies": "Office",
                "Tools and equipment": "Industrial Supply", "Vehicles and fleet": "Fleet", "Professional services": "Services"}
FIRST = ["Ana", "João", "Maria", "Pedro", "Sofia", "Tiago", "Beatriz", "Miguel", "Carla", "Nuno", "Marta", "Bruno", "Rita",
         "Hugo", "Joana", "André", "Sara", "Filipe", "Inês", "Diogo", "Clara", "Rafael", "Helena", "Vasco"]
LAST = ["Silva", "Santos", "Ferreira", "Pereira", "Oliveira", "Costa", "Rodrigues", "Martins", "Sousa", "Fernandes",
        "Gonçalves", "Gomes", "Lopes", "Marques", "Alves", "Almeida", "Ribeiro", "Pinto", "Carvalho", "Teixeira"]
SITE_BY_SUFFIX = {"LIS": "Lisbon", "POR": "Porto", "CEN": "Central"}


def money(x):
    return f"{x:.2f}"


def iso(d):
    return d.isoformat()


def stamp(d, hour, minute=0):
    return datetime(d.year, d.month, d.day, hour, minute).strftime("%Y-%m-%dT%H:%M:00Z")


def business_days_before(d, n):
    while n:
        d -= timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


class Seed:
    def __init__(self, seed=SEED):
        self.r = random.Random(seed)
        self.t = {k: [] for k in ["departments", "cost_centres", "vendors", "contacts", "catalog_items", "requests",
                                  "request_lines", "approval_logs", "rfqs", "quotes", "purchase_orders", "invoices"]}
        self.edges = {}

    # ----------------------------------------------------------------- reference data
    def reference(self):
        r = self.r
        for code, name in DEPARTMENTS:
            self.t["departments"].append({"cpr_code": code, "cpr_name": name})
        for code, name in DEPARTMENTS:
            for suffix in ("LIS", "POR", "CEN"):
                cc = f"{code}-{suffix}-01"
                self.t["cost_centres"].append({"cpr_code": cc, "cpr_name": f"{name} {SITE_BY_SUFFIX[suffix]}",
                                               "cpr_site": SITE[SITE_BY_SUFFIX[suffix]], "cpr_annualbudget": None,
                                               "cpr_DepartmentId@cpr_department.cpr_code": code})
        self.employees = []
        for code, _ in DEPARTMENTS:
            for _ in range(15):
                name = f"{r.choice(FIRST)} {r.choice(LAST)}"
                self.employees.append((name, code, r.choice(["LIS", "POR", "LIS", "CEN"])))
        # vendors: 45, every category served by four or more
        names, n = [], 0
        for cat in CATEGORIES:
            for _ in range(5):
                base = VENDOR_BASES[n % len(VENDOR_BASES)]
                names.append((f"{base} {VENDOR_KINDS[cat]}", cat))
                n += 1
        for i, (name, cat) in enumerate(names):
            extra = r.sample([c for c in CATEGORIES if c != cat], r.choice([0, 0, 1, 2]))
            cats = [cat] + extra
            self.t["vendors"].append({
                "cpr_taxid": f"LAB-TX-{i + 1:05d}", "name": name, "customertypecode": 10,
                "cpr_onboardingstatus": P + 1, "cpr_riskrating": P + r.choice([0, 0, 0, 1, 1, 2]),
                "cpr_paymenttermsdays": r.choice([30, 30, 45, 60]), "cpr_iban": f"XX00LAB{i + 1:016d}",
                "cpr_blocked": "false", "cpr_categories": ",".join(str(CAT[c]) for c in sorted(cats, key=CATEGORIES.index)),
                "emailaddress1": f"orders@{name.lower().replace(' ', '-').replace(chr(39), '')}.example", "_cats": cats})
        self.t["vendors"][0]["name"] = "Fabrikam Industrial Supply"
        self.t["vendors"][0]["emailaddress1"] = "orders@fabrikam-industrial.example"
        for i in (7, 16, 22, 29, 35, 41):                       # 6 inactive
            self.t["vendors"][i]["cpr_onboardingstatus"] = P + 2
        for i in (12, 38):                                      # 2 blocked
            self.t["vendors"][i]["cpr_blocked"] = "true"
            self.t["vendors"][i]["cpr_riskrating"] = P + 2
        for i in (44, 43):                                      # onboarding not finished
            self.t["vendors"][i]["cpr_onboardingstatus"] = P
        k = 0
        for v in self.t["vendors"]:
            for _ in range(1 if v["cpr_onboardingstatus"] != P + 1 else r.choice([1, 2])):
                k += 1
                first, last = r.choice(FIRST), r.choice(LAST)
                if k == 1:
                    first, last = "Taylor", "Demo"
                domain = v["emailaddress1"].split("@")[1]
                self.t["contacts"].append({"cpr_legacyref": f"XL-CT-{k:04d}", "firstname": first, "lastname": last,
                                           "emailaddress1": f"{first.lower()}.{last.lower()}@{domain}",
                                           "parentcustomerid_account@account.cpr_taxid": v["cpr_taxid"]})
        # catalog: 160 items
        prefixes = {"Facilities maintenance": "FAC", "Cleaning supplies": "CLN", "Safety and PPE": "SAF", "IT hardware": "ITH",
                    "Software and licences": "SWL", "Office supplies": "OFF", "Tools and equipment": "TLS",
                    "Vehicles and fleet": "VEH", "Professional services": "SRV"}
        for cat in CATEGORIES:
            servers = [v for v in self.active_vendors() if cat in v["_cats"]]
            for j, (name, unit, lo, hi) in enumerate(ITEMS[cat], 1):
                self.t["catalog_items"].append({
                    "cpr_sku": f"{prefixes[cat]}-{j:04d}", "cpr_name": name, "cpr_category": CAT[cat],
                    "cpr_unitprice": money(round(r.uniform(lo, hi), 2)), "cpr_unit": unit, "cpr_active": "true",
                    "cpr_PreferredVendorId@account.cpr_taxid": r.choice(servers)["cpr_taxid"], "_cat": cat})
        for item in r.sample(self.t["catalog_items"], 6):
            item["cpr_active"] = "false"

    def active_vendors(self, include_blocked=False):
        return [v for v in self.t["vendors"] if v["cpr_onboardingstatus"] == P + 1 and (include_blocked or v["cpr_blocked"] == "false")]

    # ----------------------------------------------------------------- requests
    def status_for(self, age):
        r = self.r.random()
        if age > 60:
            table = [("Closed", .80), ("Received", .08), ("Rejected", .05), ("Cancelled", .03), ("Partially received", .02), ("Ordered", .02)]
        elif age > 14:
            table = [("Received", .30), ("Ordered", .25), ("Partially received", .12), ("Sourcing", .13), ("Closed", .10),
                     ("Rejected", .06), ("Cancelled", .04)]
        else:
            table = [("Draft", .12), ("Submitted", .14), ("Manager approval", .24), ("Finance approval", .06), ("Approved", .14),
                     ("Sourcing", .20), ("Rejected", .06), ("Ordered", .04)]
        acc = 0
        for name, p in table:
            acc += p
            if r < acc:
                return name
        return table[0][0]

    def add_request(self, n, day, requester, dept, site, status, items, owner="lab-owner", revision=1, title=None):
        r = self.r
        ref = f"XL-{day.year}-{n:05d}"
        cc = f"{dept}-{site}-01"
        lines, total = [], 0.0
        for k, (item, qty, price) in enumerate(items, 1):
            line = {"cpr_legacyref": f"{ref}-L{k}", "cpr_name": item["cpr_name"] if item else price[1],
                    "cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref": ref,
                    "cpr_CatalogItemId@cpr_catalogitem.cpr_sku": item["cpr_sku"] if item else "",
                    "cpr_quantity": money(qty), "cpr_unitprice": money(price[0] if not item else price),
                    "cpr_receivedquantity": money(0), "cpr_lineno": k}
            total += float(line["cpr_quantity"]) * float(line["cpr_unitprice"])
            lines.append(line)
        cat = items[0][0]["_cat"] if items[0][0] else r.choice(DEPT_CATEGORIES[dept])
        main = lines[0]["cpr_name"]
        req = {"cpr_legacyref": ref, "cpr_title": title or f"{main} for {SITE_BY_SUFFIX[site]}" + ("" if len(lines) == 1 else f" and {len(lines) - 1} more"),
               "cpr_status": STATUS[status], "cpr_category": CAT[cat], "cpr_priority": P + r.choice([0, 1, 1, 1, 2, 3]),
               "cpr_neededby": iso(day + timedelta(days=r.randint(7, 45))), "cpr_requestedby": requester,
               "cpr_justification": f"Needed for {r.choice(['planned maintenance', 'a client site', 'the new contract', 'replacing worn equipment', 'the quarterly plan', 'a safety audit finding'])} at {SITE_BY_SUFFIX[site]}.",
               "cpr_site": SITE[SITE_BY_SUFFIX[site]], "cpr_revision": revision, "cpr_solesource": "false",
               "cpr_submittedon": "" if status == "Draft" else stamp(day, r.randint(8, 17), r.choice([0, 15, 30, 45])),
               "cpr_committedamount": money(0),
               "cpr_CostCentreId@cpr_costcentre.cpr_code": cc, "cpr_DepartmentId@cpr_department.cpr_code": dept,
               "ownerid@systemuser.alias": owner, "_total": round(total, 2), "_day": day, "_status": status, "_dept": dept, "_cat": cat}
        if status in COMMITTING and day.year == BUDGET_YEAR:
            req["cpr_committedamount"] = money(total)
        self.t["requests"].append(req)
        self.t["request_lines"].extend(lines)
        if status in ("Partially received", "Received", "Closed"):
            for i, line in enumerate(lines):
                q = float(line["cpr_quantity"])
                part = status != "Partially received" or i > 0
                line["cpr_receivedquantity"] = money(q if part else max(0, int(q // 2)))
        return req, lines

    def pick_items(self, dept):
        r = self.r
        cat = r.choice(DEPT_CATEGORIES[dept])
        pool = [i for i in self.t["catalog_items"] if i["_cat"] == cat and i["cpr_active"] == "true"]
        out = []
        for _ in range(r.choice([1, 1, 2, 2, 2, 3, 3, 4, 5])):
            if r.random() < 0.08:
                out.append((None, r.randint(1, 4), (round(r.uniform(40, 900), 2), f"Non-catalog: {r.choice(['adapter', 'spare part', 'custom bracket', 'special order'])}")))
            else:
                item = r.choice(pool)
                unit = item["cpr_unit"]
                qty = r.randint(1, 3) if float(item["cpr_unitprice"]) > 300 else r.randint(1, 12) if unit != "hour" else r.randint(4, 40)
                price = round(float(item["cpr_unitprice"]) * r.uniform(0.97, 1.03), 2)
                out.append((item, qty, price))
        return out

    def requests(self):
        r = self.r
        days = (SNAPSHOT - FIRST_DAY).days
        dates = sorted(FIRST_DAY + timedelta(days=int(days * r.random() ** 0.85)) for _ in range(1500))
        alex_slots = set(r.sample(range(len(dates)), 36))
        for n, day in enumerate(dates, 1):
            if n - 1 in alex_slots:
                requester, dept, site, owner = "Alex Demo", "OPS", r.choice(["LIS", "POR"]), "alex"
            else:
                requester, dept, site = r.choice(self.employees)
                owner = "lab-owner"
            status = self.status_for((SNAPSHOT - day).days)
            self.add_request(n, day, requester, dept, site, status, self.pick_items(dept), owner)
        # 3 % resubmitted: revision 2 after a rejection, then approved
        later = [q for q in self.t["requests"] if q["_status"] in COMMITTING | ORDERED and q["_day"] < SNAPSHOT - timedelta(days=20)]
        for q in r.sample(later, 45):
            q["cpr_revision"] = 2
            q["_resubmitted"] = True

    # ----------------------------------------------------------------- approvals, sourcing, orders, invoices
    def log(self, req, stage, outcome, approver, when, comments="", escalated=False):
        k = sum(1 for x in self.t["approval_logs"] if x["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"] == req["cpr_legacyref"]) + 1
        self.t["approval_logs"].append({
            "cpr_legacyref": f"{req['cpr_legacyref']}-A{k}", "cpr_name": f"{stage} {outcome.lower()}",
            "cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref": req["cpr_legacyref"],
            "cpr_stage": {"Manager": P, "Finance": P + 1, "IT review": P + 2}[stage],
            "cpr_outcome": {"Approved": P, "Rejected": P + 1, "Escalated": P + 2}[outcome],
            "cpr_approvername": approver, "cpr_comments": comments, "cpr_decidedon": stamp(when, 9 + k, 10),
            "cpr_escalated": "true" if escalated else "false"})

    def approvals(self):
        for q in self.t["requests"]:
            s, day = q["_status"], q["_day"]
            if s in ("Draft", "Submitted", "Manager approval"):
                continue
            mgr = MANAGERS[q["_dept"]] if q["cpr_requestedby"] != MANAGERS[q["_dept"]] else "Riley Demo"
            if q.get("_resubmitted"):
                self.log(q, "Manager", "Rejected", mgr, day + timedelta(days=1), "Please add a second quote and a clearer justification.")
            if s == "Rejected":
                self.log(q, "Manager", "Rejected", mgr, day + timedelta(days=1), self.r.choice([
                    "Not in this quarter's budget.", "Use the existing stock in the Porto store.", "Please split by site.",
                    "Duplicate of an open request."]))
                continue
            self.log(q, "Manager", "Approved", mgr, day + timedelta(days=2 if q.get("_resubmitted") else 1))
            if s == "Finance approval":
                continue
            if q["_total"] >= FINANCE_THRESHOLD:
                self.log(q, "Finance", "Approved", "Riley Demo", day + timedelta(days=3))
            if q["_cat"] in ("IT hardware", "Software and licences"):
                self.log(q, "IT review", "Approved", "Dana Silva", day + timedelta(days=3))
        for q in self.t["requests"]:   # requests waiting for finance passed the manager already
            if q["_status"] == "Finance approval" and q["_total"] < FINANCE_THRESHOLD:
                q["_status"] = "Manager approval"
                q["cpr_status"] = STATUS["Manager approval"]
                self.t["approval_logs"] = [x for x in self.t["approval_logs"]
                                           if x["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"] != q["cpr_legacyref"]]

    def sourcing(self):
        r = self.r
        rfq_n = po_n = inv_n = 0
        for q in self.t["requests"]:
            s = q["_status"]
            if s not in ORDERED | {"Sourcing"} and not (s == "Cancelled" and r.random() < 0.3):
                continue
            servers = [v for v in self.active_vendors() if q["_cat"] in v["_cats"]]
            n = 1 if q["_total"] <= THREE_QUOTE_THRESHOLD else 3
            if n == 3 and r.random() < 0.1:
                q["cpr_solesource"] = "true"
                n = 1
            sent = q["_day"] + timedelta(days=4)
            quotes = []
            for v in r.sample(servers, min(n, len(servers))):
                rfq_n += 1
                rfq = {"cpr_legacyref": f"XL-RFQ-{rfq_n:05d}", "cpr_name": f"RFQ {q['cpr_legacyref']} {v['name']}",
                       "cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref": q["cpr_legacyref"],
                       "cpr_VendorId@account.cpr_taxid": v["cpr_taxid"], "cpr_deadline": stamp(sent + timedelta(days=7), 17),
                       "cpr_rfqstatus": P + 2}
                self.t["rfqs"].append(rfq)
                if quotes and r.random() < 0.1:
                    continue                                    # this vendor never answered
                total = round(q["_total"] * r.uniform(0.92, 1.08), 2)
                quote = {"cpr_legacyref": rfq["cpr_legacyref"].replace("RFQ", "QT"), "cpr_name": f"Quote {v['name']}",
                         "cpr_RfqId@cpr_rfq.cpr_legacyref": rfq["cpr_legacyref"], "cpr_VendorId@account.cpr_taxid": v["cpr_taxid"],
                         "cpr_quotetotal": money(total), "cpr_leadtimedays": r.randint(2, 30),
                         "cpr_validuntil": iso(sent + timedelta(days=37)), "cpr_selected": "false", "_total": total}
                quotes.append(quote)
                self.t["quotes"].append(quote)
                rfq["cpr_rfqstatus"] = P + 1 if s == "Sourcing" else P + 2
            if s not in ORDERED or not quotes:
                if s == "Sourcing":
                    for rfq in self.t["rfqs"][-n:]:
                        if rfq["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"] == q["cpr_legacyref"] and rfq["cpr_rfqstatus"] == P + 2:
                            rfq["cpr_rfqstatus"] = P
                continue
            best = min(quotes, key=lambda x: x["_total"])
            best["cpr_selected"] = "true"
            po_n += 1
            ordered = sent + timedelta(days=9)
            po = {"cpr_legacyref": f"XL-PO-{po_n:05d}", "cpr_name": f"PO {q['cpr_legacyref']}",
                  "cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref": q["cpr_legacyref"],
                  "cpr_VendorId@account.cpr_taxid": best["cpr_VendorId@account.cpr_taxid"],
                  "cpr_QuoteId@cpr_quote.cpr_legacyref": best["cpr_legacyref"], "cpr_pototal": best["cpr_quotetotal"],
                  "cpr_acknowledgedon": stamp(ordered + timedelta(days=1), 11) if r.random() < 0.93 else "", "_total": best["_total"],
                  "_day": ordered}
            self.t["purchase_orders"].append(po)
            if s in ("Received", "Closed") or (s == "Partially received" and r.random() < 0.4):
                inv_n += 1
                amount = po["_total"] if r.random() > 0.03 else round(po["_total"] * r.uniform(1.001, 1.019), 2)
                self.t["invoices"].append({
                    "cpr_legacyref": f"XL-INV-{inv_n:05d}", "cpr_name": f"Invoice {po['cpr_legacyref']}",
                    "cpr_invoicenumber": f"INV-{r.randint(1000, 9999)}-{inv_n:04d}", "cpr_amount": money(amount),
                    "cpr_invoicedate": iso(ordered + timedelta(days=r.randint(5, 25))),
                    "cpr_PurchaseOrderId@cpr_purchaseorder.cpr_legacyref": po["cpr_legacyref"],
                    "cpr_VendorId@account.cpr_taxid": po["cpr_VendorId@account.cpr_taxid"],
                    "cpr_matchstatus": P + 1 if s == "Closed" else P})

    # ----------------------------------------------------------------- edge cases for later parts
    def edge_cases(self):
        r = self.r
        emp = [e for e in self.employees if e[1] == "MNT"][0]
        tools = [i for i in self.t["catalog_items"] if i["_cat"] == "Tools and equipment" and i["cpr_active"] == "true"]
        floor = next(i for i in tools if i["cpr_name"] == "Floor scrubber")
        base = len(self.t["requests"])
        split = []
        for k in range(3):                                      # three requests, each under 10,000, together over it
            req, _ = self.add_request(base + 1 + k, SNAPSHOT - timedelta(days=9 - k // 2), emp[0], "MNT", emp[2], "Approved",
                                      [(floor, 1, round(3900 + 150 * k, 2))], title=f"Floor scrubber for {SITE_BY_SUFFIX[emp[2]]} ({k + 1} of 3)")
            split.append(req["cpr_legacyref"])
        helmet = next(i for i in self.t["catalog_items"] if i["cpr_name"] == "Safety helmet")
        dup = []
        for k, back in enumerate((12, 6)):                      # same person, same item, six days apart
            req, _ = self.add_request(base + 4 + k, SNAPSHOT - timedelta(days=back), "Alex Demo", "OPS", "POR",
                                      "Submitted" if k else "Approved", [(helmet, 5, float(helmet["cpr_unitprice"]))],
                                      owner="alex", title="Safety helmets for the Porto site")
            dup.append(req["cpr_legacyref"])
        quiet, _ = self.add_request(base + 6, business_days_before(SNAPSHOT, 6), "Carla Ribeiro", "OPS", "LIS", "Manager approval",
                                    self.pick_items("OPS"), title="Work lights for the Lisbon night shift")
        cancelled, _ = self.add_request(base + 7, SNAPSHOT - timedelta(days=30), "Hugo Marques", "CLN", "POR", "Cancelled",
                                        [(next(i for i in self.t["catalog_items"] if i["cpr_name"] == "Cleaning trolley"), 4, 210.0)],
                                        title="Cleaning trolleys for Porto (contract lost)")
        self.log(cancelled, "Manager", "Approved", MANAGERS["CLN"], SNAPSHOT - timedelta(days=29))
        multi = {line["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"] for line in self.t["request_lines"]
                 if float(line["cpr_quantity"]) >= 2 and float(line["cpr_receivedquantity"]) < float(line["cpr_quantity"])}
        partial = next(q for q in reversed(self.t["requests"]) if q["_status"] == "Partially received" and q["cpr_legacyref"] in multi)
        # vendor blocked after the RFQ: a sourcing request whose cheapest quote is from a blocked vendor
        blocked = [v for v in self.t["vendors"] if v["cpr_blocked"] == "true"][0]
        bq, _ = self.add_request(base + 8, SNAPSHOT - timedelta(days=10), "Rita Alves", "SEC", "LIS", "Sourcing",
                                 [(next(i for i in self.t["catalog_items"] if i["cpr_name"] == "Security camera"), 12, 249.0)],
                                 title="Security cameras for the Lisbon car park")
        self.log(bq, "Manager", "Approved", MANAGERS["SEC"], SNAPSHOT - timedelta(days=9))
        for k, v in enumerate([blocked] + [x for x in self.active_vendors() if "Safety and PPE" in x["_cats"]][:2]):
            ref = f"XL-RFQ-E{k + 1:04d}"
            self.t["rfqs"].append({"cpr_legacyref": ref, "cpr_name": f"RFQ {bq['cpr_legacyref']} {v['name']}",
                                   "cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref": bq["cpr_legacyref"],
                                   "cpr_VendorId@account.cpr_taxid": v["cpr_taxid"], "cpr_deadline": stamp(SNAPSHOT - timedelta(days=2), 17),
                                   "cpr_rfqstatus": P + 1 if k < 2 else P})
            if k < 2:
                self.t["quotes"].append({"cpr_legacyref": ref.replace("RFQ", "QT"), "cpr_name": f"Quote {v['name']}",
                                         "cpr_RfqId@cpr_rfq.cpr_legacyref": ref, "cpr_VendorId@account.cpr_taxid": v["cpr_taxid"],
                                         "cpr_quotetotal": money(2790.0 if k == 0 else 3105.5), "cpr_leadtimedays": 6 + 4 * k,
                                         "cpr_validuntil": iso(SNAPSHOT + timedelta(days=25)), "cpr_selected": "false", "_total": 0})
        late_rfq = "XL-RFQ-E0003"                               # deadline passed, no quote: the portal must refuse a late one
        po_var = next(p for p in self.t["purchase_orders"] if p["_day"] > SNAPSHOT - timedelta(days=40) and
                      not any(i["cpr_PurchaseOrderId@cpr_purchaseorder.cpr_legacyref"] == p["cpr_legacyref"] for i in self.t["invoices"]))
        n = len(self.t["invoices"])
        self.t["invoices"].append({"cpr_legacyref": f"XL-INV-{n + 1:05d}", "cpr_name": f"Invoice {po_var['cpr_legacyref']}",
                                   "cpr_invoicenumber": "INV-7731", "cpr_amount": money(round(po_var["_total"] * 1.04, 2)),
                                   "cpr_invoicedate": iso(SNAPSHOT - timedelta(days=3)),
                                   "cpr_PurchaseOrderId@cpr_purchaseorder.cpr_legacyref": po_var["cpr_legacyref"],
                                   "cpr_VendorId@account.cpr_taxid": po_var["cpr_VendorId@account.cpr_taxid"], "cpr_matchstatus": P})
        first = next(i for i in self.t["invoices"] if i["cpr_matchstatus"] == P + 1)
        self.t["invoices"].append({**first, "cpr_legacyref": f"XL-INV-{n + 2:05d}", "cpr_matchstatus": P,
                                   "cpr_invoicedate": iso(SNAPSHOT - timedelta(days=1))})
        resub = next(q for q in self.t["requests"] if q.get("_resubmitted"))
        self.edges = {
            "snapshot": iso(SNAPSHOT),
            "split_requests_under_finance_threshold": split,
            "duplicate_request_within_14_days": dup,
            "approver_never_answers": quiet["cpr_legacyref"],
            "rejected_and_resubmitted_example": resub["cpr_legacyref"],
            "vendor_blocked_after_rfq": {"request": bq["cpr_legacyref"], "blocked_vendor": blocked["cpr_taxid"], "cheapest_quote": "XL-QT-E0001"},
            "quote_after_deadline_rfq": late_rfq,
            "invoice_price_variance_4pct": f"XL-INV-{n + 1:05d}",
            "duplicate_invoice_number": [first["cpr_legacyref"], f"XL-INV-{n + 2:05d}"],
            "partial_receipt": partial["cpr_legacyref"],
            "cancelled_after_approval": cancelled["cpr_legacyref"],
            "over_budget_cost_centres": ["SEC-POR-01", "MNT-CEN-01"],
        }

    def budgets(self):
        r = self.r
        committed = {}
        for q in self.t["requests"]:
            committed[q["cpr_CostCentreId@cpr_costcentre.cpr_code"]] = committed.get(q["cpr_CostCentreId@cpr_costcentre.cpr_code"], 0) + float(q["cpr_committedamount"])
        for cc in self.t["cost_centres"]:
            used = committed.get(cc["cpr_code"], 0.0)
            if cc["cpr_code"] in self.edges["over_budget_cost_centres"]:
                budget = int(used * 0.95 // 1000) * 1000
            elif cc["cpr_code"] == "OPS-LIS-01":
                budget = 180000                                 # the row typed by hand in part 1A
            else:
                budget = int((used * r.uniform(1.3, 2.1) + 20000) // 5000) * 5000
            cc["cpr_annualbudget"] = money(budget)
            cc["_committed"] = round(used, 2)

    def build(self):
        self.reference()
        self.requests()
        self.approvals()
        self.sourcing()
        self.edge_cases()
        self.budgets()
        return self


ORDER = ["departments", "cost_centres", "vendors", "contacts", "catalog_items", "requests", "request_lines",
         "approval_logs", "rfqs", "quotes", "purchase_orders", "invoices"]


def to_csv(rows):
    cols = [c for c in rows[0] if not c.startswith("_")]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for row in rows:
        w.writerow({k: ("" if row.get(k) is None else row[k]) for k in cols})
    return buf.getvalue()


def catalog_for_excel_import(items):
    """The 160 catalog rows with display-name headers, for Import > Import data from Excel in the walkthrough."""
    names = {v: k for k, v in CAT.items()}
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["Name", "SKU", "Category", "Unit price", "Unit", "Active"])
    for i in items:
        w.writerow([i["cpr_name"], i["cpr_sku"], names[i["cpr_category"]], i["cpr_unitprice"], i["cpr_unit"],
                    "Yes" if i["cpr_active"] == "true" else "No"])
    return buf.getvalue()


def render(seed=SEED):
    s = Seed(seed).build()
    files = {f"{i + 1:02d}_{name}.csv": to_csv(s.t[name]) for i, name in enumerate(ORDER)}
    files["catalog_items_excel_import.csv"] = catalog_for_excel_import(s.t["catalog_items"])
    files["edge_cases.json"] = json.dumps(s.edges, indent=2, ensure_ascii=False) + "\n"
    return files, s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if data/ differs from a fresh generation")
    a = ap.parse_args(argv)
    files, s = render()
    if a.check:
        bad = [n for n, text in files.items() if not (DATA / n).exists() or (DATA / n).read_text(encoding="utf-8") != text]
        print("seed data is up to date" if not bad else f"out of date: {', '.join(bad)}")
        return 1 if bad else 0
    DATA.mkdir(exist_ok=True)
    for name, text in files.items():
        (DATA / name).write_text(text, encoding="utf-8", newline="\n")
    for name in ORDER:
        print(f"{name:<16} {len(s.t[name]):>5}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
