#!/usr/bin/env python3
"""PPL-01 prepare and tear-down, run before the demo, in the Sales Trial environment, as the lab owner.

  python ppl01_prepare.py check      # sample data installed? catalog ready? leftovers from an earlier run?
  python ppl01_prepare.py apply      # unit group, two products, the PPL price list, two background leads
  python ppl01_prepare.py teardown   # removes every row this episode created (during the demo or here), nothing else
  add --dry-run to print the requests without sending them.

Reads DATAVERSE_URL and DATAVERSE_ACCESS_TOKEN (never printed). Idempotent: running apply twice creates nothing twice.
The demo lead (Dana Silva) is NOT created here: it is typed during the demo. The prepare only makes sure no copy is
left from an earlier run.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dvlite import Dataverse, from_environment, quote_odata  # noqa: E402

SEED = json.loads((Path(__file__).resolve().parents[1] / "seed" / "ppl01-demo-data.json").read_text(encoding="utf-8"))
TIMEFRAME = {"Immediate": 0, "This Quarter": 1, "Next Quarter": 2, "This Year": 3, "Unknown": 4}
PRODUCT_DRAFT = 2


def base_currency(dv: Dataverse) -> str:
    org = dv.get("organizations?$select=_basecurrencyid_value")["value"][0]
    return org["_basecurrencyid_value"]


def ensure_unit_group(dv: Dataverse) -> tuple[str, str]:
    ug = SEED["unitGroup"]
    row = dv.first("uomschedules", f"name eq '{quote_odata(ug['name'])}'", "uomscheduleid")
    if not row:
        row = dv.write("POST", "uomschedules", {"name": ug["name"], "baseuomname": ug["baseUnit"]}, f"unit group {ug['name']}")
        if row.get("dry_run"):
            return "UOMSCHEDULE", "UOM"
    sid = row["uomscheduleid"]
    unit = dv.first("uoms", f"_uomscheduleid_value eq {sid} and name eq '{quote_odata(ug['baseUnit'])}'", "uomid")
    return sid, unit["uomid"]


def ensure_products(dv: Dataverse, schedule: str, unit: str) -> dict[str, str]:
    ids = {}
    for p in SEED["products"]:
        row = dv.first("products", f"productnumber eq '{p['productnumber']}'", "productid,statecode")
        if not row:
            row = dv.write("POST", "products", {
                "name": p["name"], "productnumber": p["productnumber"], "quantitydecimal": 0,
                "defaultuomscheduleid@odata.bind": f"/uomschedules({schedule})",
                "defaultuomid@odata.bind": f"/uoms({unit})"}, f"product {p['productnumber']}")
            if row.get("dry_run"):
                ids[p["productnumber"]] = p["productnumber"]
                continue
        if row.get("statecode") == PRODUCT_DRAFT:
            dv.write("POST", f"products({row['productid']})/Microsoft.Dynamics.CRM.PublishProductHierarchy", {}, f"publish {p['productnumber']}")
        ids[p["productnumber"]] = row["productid"]
    return ids


def ensure_price_list(dv: Dataverse, currency: str, products: dict[str, str], unit: str) -> str:
    name = SEED["priceList"]["name"]
    row = dv.first("pricelevels", f"name eq '{quote_odata(name)}'", "pricelevelid")
    if not row:
        row = dv.write("POST", "pricelevels", {"name": name, "transactioncurrencyid@odata.bind": f"/transactioncurrencies({currency})"},
                       f"price list {name}")
        if row.get("dry_run"):
            return "PRICELEVEL"
    pl = row["pricelevelid"]
    for p in SEED["products"]:
        pid = products[p["productnumber"]]
        if not dv.first("productpricelevels", f"_pricelevelid_value eq {pl} and _productid_value eq {pid}", "productpricelevelid"):
            dv.write("POST", "productpricelevels", {
                "pricelevelid@odata.bind": f"/pricelevels({pl})", "productid@odata.bind": f"/products({pid})",
                "uomid@odata.bind": f"/uoms({unit})", "amount": p["price"]}, f"price {p['productnumber']} {p['price']:.2f}")
    return pl


def ensure_background_leads(dv: Dataverse) -> None:
    for lead in (l for l in SEED["leads"] if not l["onCamera"]):
        if dv.first("leads", f"subject eq '{quote_odata(lead['subject'])}'", "leadid"):
            continue
        body = {k: lead[k] for k in ("subject", "firstname", "lastname", "companyname", "jobtitle", "emailaddress1",
                                     "telephone1", "address1_city", "budgetamount")}
        body["purchasetimeframe"] = TIMEFRAME[lead["purchasetimeframe"]]
        body["description"] = SEED["marker"]
        dv.write("POST", "leads", body, f"lead {lead['companyname']}")


def leftovers(dv: Dataverse) -> list[tuple[str, str, str]]:
    """Rows from earlier runs: anything named after a seed lead subject (opportunities, quotes, orders and invoices
    created from a lead take its topic as their name) and the demo lead itself."""
    found = []
    for lead in SEED["leads"]:
        s = quote_odata(lead["subject"])
        for entity_set, key, col in (("invoices", "invoiceid", "name"), ("salesorders", "salesorderid", "name"),
                                     ("quotes", "quoteid", "name"), ("opportunities", "opportunityid", "name")):
            found += [(entity_set, r[key], lead["subject"]) for r in dv.all(entity_set, f"{col} eq '{s}'", key)]
        if lead["onCamera"]:
            found += [("leads", r["leadid"], lead["subject"]) for r in dv.all("leads", f"subject eq '{s}'", "leadid")]
    return found


def check(dv: Dataverse) -> int:
    accounts = dv.get("accounts?$select=name&$filter=contains(name,'(sample)')&$top=1").get("value", [])
    # The Sales Trial ships its own demo data (Fourth Coffee, Alpine Ski House, ...) without the "(sample)" suffix that
    # PPAC's "Install sample data" adds (found at recording, 24 Nov 2026). Either counts: any opportunity that this
    # episode did not create.
    seed_subjects = {lead["subject"] for lead in SEED["leads"]}
    demo = [o for o in dv.get("opportunities?$select=name&$top=50").get("value", []) if o.get("name") not in seed_subjects]
    print("sample data:", "installed" if accounts or demo else "MISSING (PPAC > environment > Settings > Sample data, owner)")
    print("catalog:", "ready" if dv.first("pricelevels", f"name eq '{quote_odata(SEED['priceList']['name'])}'", "pricelevelid") else "not prepared")
    left = leftovers(dv)
    print("leftovers from earlier runs:", len(left))
    return 0


def apply(dv: Dataverse) -> int:
    schedule, unit = ensure_unit_group(dv)
    products = ensure_products(dv, schedule, unit)
    ensure_price_list(dv, base_currency(dv), products, unit)
    ensure_background_leads(dv)
    for entity_set, rid, subject in leftovers(dv):
        if entity_set == "leads":
            dv.write("DELETE", f"leads({rid})", None, f"demo lead left from an earlier run: {subject}")
    return 0


def teardown(dv: Dataverse) -> int:
    for entity_set, rid, subject in leftovers(dv):
        dv.write("DELETE", f"{entity_set}({rid})", None, f"{entity_set[:-1]} {subject}")
    for lead in (l for l in SEED["leads"] if not l["onCamera"]):
        for r in dv.all("leads", f"subject eq '{quote_odata(lead['subject'])}'", "leadid"):
            dv.write("DELETE", f"leads({r['leadid']})", None, f"background lead {lead['companyname']}")
    pl = dv.first("pricelevels", f"name eq '{quote_odata(SEED['priceList']['name'])}'", "pricelevelid")
    if pl:
        dv.write("DELETE", f"pricelevels({pl['pricelevelid']})", None, "PPL price list")
    return 0


def main(argv=None, transport=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "apply", "teardown"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    dv = Dataverse(transport or from_environment("DATAVERSE_URL"), dry_run=a.dry_run)
    rc = {"check": check, "apply": apply, "teardown": teardown}[a.command](dv)
    for line in dv.log:
        print(line)
    return rc


if __name__ == "__main__":
    sys.exit(main())
