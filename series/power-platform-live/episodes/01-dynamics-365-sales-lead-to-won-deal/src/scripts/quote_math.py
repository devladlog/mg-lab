"""The numbers the episode quotes, computed the way Dynamics 365 Sales computes a quote without tax:
line amount = quantity x price per unit (minus a line discount), detail amount = sum of the lines,
total amount = detail amount minus the quote's manual discount, plus freight. Tax is entered per line by the
seller (Learn: Sales doesn't calculate tax per product); the demo enters none.

Run: python quote_math.py   (prints the deal from src/seed/ppl01-demo-data.json)
"""
from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / "seed" / "ppl01-demo-data.json"
CENT = Decimal("0.01")


def money(v) -> Decimal:
    return Decimal(str(v)).quantize(CENT, rounding=ROUND_HALF_UP)


def line_amount(quantity, price, line_discount=0) -> Decimal:
    return money(Decimal(str(quantity)) * money(price) - money(line_discount))


def quote_totals(lines: list[dict], manual_discount=0, freight=0) -> dict:
    detail = sum((line_amount(l["quantity"], l["price"], l.get("discount", 0)) for l in lines), Decimal("0"))
    pre_freight = money(detail - money(manual_discount))
    return {"detail": money(detail), "discount": money(manual_discount), "total": money(pre_freight + money(freight))}


def deal_from_seed(seed: dict) -> dict:
    prices = {p["productnumber"]: p["price"] for p in seed["products"]}
    lines = [{"quantity": l["quantity"], "price": prices[l["product"]]} for l in seed["deal"]["lines"]]
    return quote_totals(lines, seed["deal"]["quoteManualDiscount"])


if __name__ == "__main__":
    print(deal_from_seed(json.loads(SEED.read_text(encoding="utf-8"))))
