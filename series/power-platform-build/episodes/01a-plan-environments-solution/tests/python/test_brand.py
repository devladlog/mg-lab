"""MG brand file: every text/background pair passes WCAG 2.1 AA (4.5:1)."""
import yaml

from conftest import BRAND_PATH


def luminance(hex_colour):
    rgb = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def brand():
    return yaml.safe_load(BRAND_PATH.read_text(encoding="utf-8"))


def test_status_chips_and_pairs_pass_aa():
    b = brand()
    for name, pair in {**b["status"], **b["pairs"]}.items():
        assert contrast(pair["bg"], pair["fg"]) >= 4.5, (name, round(contrast(pair["bg"], pair["fg"]), 2))


def test_every_request_status_has_a_chip():
    import json
    schema = json.loads((BRAND_PATH.parents[1] / "schema" / "contosoprocure.schema.json").read_text(encoding="utf-8"))
    pr = next(t for t in schema["tables"] if t["logicalName"] == "cpr_purchaserequest")
    status = next(c for c in pr["columns"] if c["logicalName"] == "cpr_status")
    assert [label for label, _ in status["options"]] == list(brand()["status"])


def test_yellow_is_never_text_on_white():
    assert contrast("#FFD600", "#FFFFFF") < 4.5
    for pair in {**brand()["status"], **brand()["pairs"]}.values():
        assert not (pair["fg"] == "#FFD600" and pair["bg"] == "#FFFFFF")
