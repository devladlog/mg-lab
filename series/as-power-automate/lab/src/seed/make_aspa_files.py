#!/usr/bin/env python3
"""Builds the fictional Contoso files of the AS-PA series (Applied Skills: Power Automate), deterministic, no tenant.

  python make_aspa_files.py <out folder> [--today YYYY-MM-DD]

  ASPA-Stock.xlsx       sheet Stock: table tblStock, 600 items (more than the 256 rows that List rows present in a
                        table returns without pagination); sheet Suppliers: a plain range, NOT a table (episode 2
                        formats it as a table)
  ASPA-Assets.xlsx      sheet Assets: table tblAssets, 40 assets with a NextService date relative to --today
                        (practice run, episode 6)
  ASPA-Quote-Q0417.pdf  a one-page fictional supplier quote, the attachment for the Outlook trigger (episode 2)

The counts the episodes use are printed at the end, so your run can be checked against them.
"""
from __future__ import annotations

import argparse
import random
import sys
from datetime import date, timedelta
from pathlib import Path

STOCK_ROWS, STOCK_SEED, DEFAULT_PAGE = 600, 7002, 256
CATEGORIES = {"Safety and PPE": ["Helmet", "Hi-vis vest", "Ear defenders", "Safety glasses", "Gloves"],
              "Tools": ["Cordless drill", "Torque wrench", "Ladder", "Socket set", "Multimeter"],
              "IT hardware": ["Laptop dock", "Label printer", "Barcode scanner", "Monitor", "Headset"],
              "Facilities": ["LED panel", "Door closer", "Air filter", "Fire blanket", "Signage kit"]}
SITES = ["Lisbon", "Porto"]
STOCK_HEADERS = ["SKU", "Item", "Category", "Site", "OnHand", "ReorderLevel"]
SUPPLIERS = [["Supplier", "Category", "Contact", "LeadTimeDays"],
             ["Fabrikam Safety", "Safety and PPE", "Order desk", 5],
             ["Northwind Tools", "Tools", "Sales team", 7],
             ["Proseware IT", "IT hardware", "Quotes team", 10],
             ["Litware Facilities", "Facilities", "Service desk", 4],
             ["Tailspin Fixings", "Facilities", "Order desk", 3],
             ["Woodgrove Workwear", "Safety and PPE", "Account manager", 6]]
ASSET_ROWS, ASSET_SEED = 40, 7206
ASSET_TYPES = ["Chiller", "Air handling unit", "Fire pump", "Lift", "Generator", "Boiler", "Door access panel"]
ASSET_HEADERS = ["AssetId", "Asset", "Site", "Category", "NextService"]
DUE_OFFSETS = [1, 2, 3, 5, 6, 7]          # six assets fall inside "the next 7 days" (today + 1 ... today + 7)


def stock_rows() -> list[list]:
    rnd = random.Random(STOCK_SEED)
    rows = []
    for n in range(1, STOCK_ROWS + 1):
        cat = rnd.choice(sorted(CATEGORIES))
        reorder = rnd.choice([5, 10, 15, 20])
        on_hand = max(0, int(rnd.gauss(reorder * 2, reorder)))
        item = f"{rnd.choice(CATEGORIES[cat])} {rnd.choice('ABCDEFGH')}{rnd.randint(1, 9)}"
        rows.append([f"CFG-{n:04d}", item, cat, rnd.choice(SITES), on_hand, reorder])
    return rows


def low_stock(rows: list[list]) -> list[list]:
    """Episode 2's Filter array rule: on hand below the reorder level."""
    return [r for r in rows if r[4] < r[5]]


def asset_rows(today: date) -> list[list]:
    rnd = random.Random(ASSET_SEED)
    offsets = list(DUE_OFFSETS)
    while len(offsets) < ASSET_ROWS:                 # everything else is overdue or later than the window
        o = rnd.choice(list(range(-20, 0)) + list(range(9, 120)))
        offsets.append(o)
    rnd.shuffle(offsets)
    rows = []
    for n, off in enumerate(offsets, start=1):
        kind = rnd.choice(ASSET_TYPES)
        rows.append([f"AST-{n:03d}", f"{kind} {rnd.choice(SITES)[:3].upper()}-{rnd.randint(1, 4)}",
                     rnd.choice(SITES), "HVAC" if kind in ("Chiller", "Air handling unit", "Boiler") else "Building",
                     today + timedelta(days=off)])
    return rows


def due_next_7_days(rows: list[list], today: date) -> list[list]:
    """Practice task 9: NextService after today and no later than today + 7 days."""
    return [r for r in rows if today < r[4] <= today + timedelta(days=7)]


def _table(ws, name: str, cols: int, rows: int):
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo
    t = Table(displayName=name, ref=f"A1:{get_column_letter(cols)}{rows + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)


def build_stock(path: Path) -> Path:
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Stock"
    ws.append(STOCK_HEADERS)
    for r in stock_rows():
        ws.append(r)
    _table(ws, "tblStock", len(STOCK_HEADERS), STOCK_ROWS)
    sup = wb.create_sheet("Suppliers")                # a plain range on purpose: no table yet
    for r in SUPPLIERS:
        sup.append(r)
    wb.save(path)
    return path


def build_assets(path: Path, today: date) -> Path:
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Assets"
    ws.append(ASSET_HEADERS)
    for r in asset_rows(today):
        ws.append(r)
        ws.cell(row=ws.max_row, column=5).number_format = "yyyy-mm-dd"
    _table(ws, "tblAssets", len(ASSET_HEADERS), ASSET_ROWS)
    wb.save(path)
    return path


def build_quote_pdf(path: Path) -> Path:
    """A minimal one-page PDF (no dependency), text only."""
    lines = ["Contoso Facilities Group - supplier quote (fictional)", "Quote Q-0417, Fabrikam Safety",
             "20 x Hi-vis vest, size L, 6.40 EUR each", "Total 128.00 EUR, valid 30 days"]
    text = "BT /F1 14 Tf 72 760 Td " + " ".join(f"({s}) Tj 0 -24 Td" for s in lines) + " ET"
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            f"<< /Length {len(text)} >>\nstream\n{text}\nendstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, offsets = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += "".join(f"{o:010d} 00000 n \n" for o in offsets).encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(out)
    return path


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--today", type=date.fromisoformat, default=date.today())
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    build_stock(a.out / "ASPA-Stock.xlsx")
    build_assets(a.out / "ASPA-Assets.xlsx", a.today)
    build_quote_pdf(a.out / "ASPA-Quote-Q0417.pdf")
    rows = stock_rows()
    print(f"ASPA-Stock.xlsx: tblStock {len(rows)} rows; Suppliers is a plain range ({len(SUPPLIERS) - 1} rows, no table)")
    print(f"  below reorder level: {len(low_stock(rows[:DEFAULT_PAGE]))} in the first {DEFAULT_PAGE} rows, "
          f"{len(low_stock(rows))} in all {len(rows)}")
    print(f"ASPA-Assets.xlsx: tblAssets {ASSET_ROWS} rows; due in the 7 days after {a.today}: "
          f"{len(due_next_7_days(asset_rows(a.today), a.today))}")
    print("ASPA-Quote-Q0417.pdf: 1 page")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
