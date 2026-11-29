"""The seed generator: deterministic, the volumes the plan asks for, consistent rows, every edge case present."""
import csv
import json
import re
from collections import Counter

import pytest

import generate_seed as g
from conftest import DATA


@pytest.fixture(scope="module")
def seed():
    files, s = g.render()
    return files, s


def rows(name):
    with open(DATA / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_committed_files_are_exactly_what_the_generator_writes(seed):
    files, _ = seed
    for name, text in files.items():
        assert (DATA / name).read_text(encoding="utf-8") == text, name
    assert g.main(["--check"]) == 0


def test_two_runs_give_the_same_bytes():
    assert g.render()[0] == g.render()[0]


def test_volumes(seed):
    _, s = seed
    n = {k: len(v) for k, v in s.t.items()}
    assert (n["departments"], n["cost_centres"], n["catalog_items"], n["vendors"]) == (8, 24, 160, 45)
    assert 1500 <= n["requests"] <= 1520
    assert 3400 <= n["request_lines"] <= 4200
    assert n["purchase_orders"] >= 900 and n["invoices"] >= 850
    assert Counter(i["_cat"] for i in s.t["catalog_items"]).keys() == set(g.CATEGORIES)
    assert sum(1 for v in s.t["vendors"] if v["cpr_onboardingstatus"] == g.P + 2) == 6
    assert sum(1 for v in s.t["vendors"] if v["cpr_blocked"] == "true") == 2


def test_history_spans_18_months_and_has_the_right_mix(seed):
    _, s = seed
    days = [q["_day"] for q in s.t["requests"]]
    assert min(days) >= g.FIRST_DAY and max(days) <= g.SNAPSHOT
    status = Counter(q["_status"] for q in s.t["requests"])
    total = len(s.t["requests"])
    assert 0.03 <= status["Rejected"] / total <= 0.07
    assert sum(1 for q in s.t["requests"] if q["cpr_revision"] == 2) == 45            # 3 % resubmitted
    assert sum(1 for q in s.t["requests"] if q["ownerid@systemuser.alias"] == "alex") >= 36
    assert set(status) <= set(g.STATUS)


def test_lookups_resolve(seed):
    _, s = seed
    keys = {"cpr_department.cpr_code": {r["cpr_code"] for r in s.t["departments"]},
            "cpr_costcentre.cpr_code": {r["cpr_code"] for r in s.t["cost_centres"]},
            "account.cpr_taxid": {r["cpr_taxid"] for r in s.t["vendors"]},
            "cpr_catalogitem.cpr_sku": {r["cpr_sku"] for r in s.t["catalog_items"]},
            "cpr_purchaserequest.cpr_legacyref": {r["cpr_legacyref"] for r in s.t["requests"]},
            "cpr_rfq.cpr_legacyref": {r["cpr_legacyref"] for r in s.t["rfqs"]},
            "cpr_quote.cpr_legacyref": {r["cpr_legacyref"] for r in s.t["quotes"]},
            "cpr_purchaseorder.cpr_legacyref": {r["cpr_legacyref"] for r in s.t["purchase_orders"]}}
    for name, table in s.t.items():
        for row in table:
            for col, value in row.items():
                if "@" in col and not col.startswith("ownerid") and value:
                    assert value in keys[col.split("@", 1)[1]], (name, col, value)


def test_keys_are_unique(seed):
    _, s = seed
    for name, key in (("departments", "cpr_code"), ("cost_centres", "cpr_code"), ("vendors", "cpr_taxid"),
                      ("catalog_items", "cpr_sku"), ("requests", "cpr_legacyref"), ("request_lines", "cpr_legacyref"),
                      ("approval_logs", "cpr_legacyref"), ("rfqs", "cpr_legacyref"), ("quotes", "cpr_legacyref"),
                      ("purchase_orders", "cpr_legacyref"), ("invoices", "cpr_legacyref"), ("contacts", "cpr_legacyref")):
        values = [r[key] for r in s.t[name]]
        assert len(values) == len(set(values)), name
        assert all(not re.search(r"[/<>*%&:\\?+#]", v) for v in values), name   # characters that break key URLs (Learn)


def test_money_rules(seed):
    _, s = seed
    lines = {}
    for line in s.t["request_lines"]:
        lines.setdefault(line["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"], []).append(line)
    for q in s.t["requests"]:
        total = sum(float(x["cpr_quantity"]) * float(x["cpr_unitprice"]) for x in lines[q["cpr_legacyref"]])
        committing = q["_status"] in g.COMMITTING and q["_day"].year == g.BUDGET_YEAR
        assert float(q["cpr_committedamount"]) == pytest.approx(total if committing else 0, abs=0.01), q["cpr_legacyref"]
    for po in s.t["purchase_orders"]:
        assert po["cpr_QuoteId@cpr_quote.cpr_legacyref"] in {x["cpr_legacyref"] for x in s.t["quotes"] if x["cpr_selected"] == "true"}


def test_finance_approval_above_the_threshold(seed):
    _, s = seed
    logs = Counter((x["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"], x["cpr_stage"]) for x in s.t["approval_logs"]
                   if x["cpr_outcome"] == g.P)
    for q in s.t["requests"]:
        if q["_status"] in g.ORDERED and q["_total"] >= g.FINANCE_THRESHOLD:
            assert logs[(q["cpr_legacyref"], g.P + 1)] == 1, q["cpr_legacyref"]


def test_budgets_and_the_row_typed_in_1a(seed):
    _, s = seed
    over = sorted(c["cpr_code"] for c in s.t["cost_centres"] if c["_committed"] > float(c["cpr_annualbudget"]))
    assert over == sorted(s.edges["over_budget_cost_centres"])
    first = next(c for c in s.t["cost_centres"] if c["cpr_code"] == "OPS-LIS-01")
    assert (first["cpr_name"], first["cpr_annualbudget"], first["cpr_site"]) == ("Operations Lisbon", "180000.00", g.SITE["Lisbon"])
    assert next(d for d in s.t["departments"] if d["cpr_code"] == "OPS")["cpr_name"] == "Operations"


def test_edge_cases_are_in_the_data(seed):
    _, s = seed
    e = json.loads((DATA / "edge_cases.json").read_text(encoding="utf-8"))
    req = {q["cpr_legacyref"]: q for q in s.t["requests"]}
    split = [req[x] for x in e["split_requests_under_finance_threshold"]]
    assert all(q["_total"] < g.FINANCE_THRESHOLD for q in split) and sum(q["_total"] for q in split) >= g.FINANCE_THRESHOLD
    assert len({q["cpr_requestedby"] for q in split}) == 1
    a, b = (req[x] for x in e["duplicate_request_within_14_days"])
    assert a["cpr_requestedby"] == b["cpr_requestedby"] and abs((a["_day"] - b["_day"]).days) <= 14
    quiet = req[e["approver_never_answers"]]
    assert quiet["_status"] == "Manager approval"
    assert not any(x["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"] == quiet["cpr_legacyref"] for x in s.t["approval_logs"])
    assert req[e["rejected_and_resubmitted_example"]]["cpr_revision"] == 2
    blocked = e["vendor_blocked_after_rfq"]
    assert next(v for v in s.t["vendors"] if v["cpr_taxid"] == blocked["blocked_vendor"])["cpr_blocked"] == "true"
    quotes = [x for x in s.t["quotes"] if x["cpr_legacyref"].startswith("XL-QT-E")]
    assert min(quotes, key=lambda x: float(x["cpr_quotetotal"]))["cpr_legacyref"] == blocked["cheapest_quote"]
    late = next(r for r in s.t["rfqs"] if r["cpr_legacyref"] == e["quote_after_deadline_rfq"])
    assert late["cpr_deadline"] < g.SNAPSHOT.isoformat() and not any(x["cpr_RfqId@cpr_rfq.cpr_legacyref"] == late["cpr_legacyref"] for x in s.t["quotes"])
    inv = {i["cpr_legacyref"]: i for i in s.t["invoices"]}
    po = {p["cpr_legacyref"]: p for p in s.t["purchase_orders"]}
    var = inv[e["invoice_price_variance_4pct"]]
    assert float(var["cpr_amount"]) / float(po[var["cpr_PurchaseOrderId@cpr_purchaseorder.cpr_legacyref"]]["cpr_pototal"]) == pytest.approx(1.04, abs=0.001)
    d1, d2 = (inv[x] for x in e["duplicate_invoice_number"])
    assert d1["cpr_invoicenumber"] == d2["cpr_invoicenumber"] and d1["cpr_VendorId@account.cpr_taxid"] == d2["cpr_VendorId@account.cpr_taxid"]
    assert req[e["partial_receipt"]]["_status"] == "Partially received"
    cancelled = req[e["cancelled_after_approval"]]
    assert cancelled["_status"] == "Cancelled" and cancelled["cpr_committedamount"] == "0.00"


def test_nothing_real_in_the_data():
    for path in DATA.iterdir():
        text = path.read_text(encoding="utf-8")
        body = text.split("\n", 1)[1] if path.suffix == ".csv" else text      # headers hold lookup@table.key names
        for email in re.findall(r"[\w.'-]+@([\w.-]+)", body):
            assert email.endswith(".example"), (path.name, email)
        assert not re.search(r"\bPT\d{9}\b|\bPT50\d", text), path.name               # no NIF or real IBAN shapes
    vendors = rows("03_vendors.csv")
    assert all(v["cpr_taxid"].startswith("LAB-TX-") and v["cpr_iban"].startswith("XX00LAB") for v in vendors)


def test_excel_import_file_has_display_names():
    data = rows("catalog_items_excel_import.csv")
    assert list(data[0]) == ["Name", "SKU", "Category", "Unit price", "Unit", "Active"]
    assert len(data) == 160 and {r["Category"] for r in data} == set(g.CATEGORIES)
