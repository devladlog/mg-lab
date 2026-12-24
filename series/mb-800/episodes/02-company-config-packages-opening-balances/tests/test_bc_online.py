"""Offline tests for src/bc_online.py (no network, fictional data): python -m pytest -q tests"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EP / "src"))

import bc_online  # noqa: E402

CUSTOMERS = [{"id": f"id-{n}", "number": f"C10{n}0", "displayName": f"Contoso customer {n}"} for n in range(1, 9)]


class FakeResponse:
    def __init__(self, status, payload=None, headers=None):
        self.status_code, self._payload, self.headers = status, payload or {}, headers or {}

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self):
        self.calls = []

    def request(self, method, url, headers=None, timeout=None):
        self.calls.append(url)
        if url.endswith("/companies"):
            return FakeResponse(200, {"value": [{"id": "c-1", "name": "Contoso Office Supply"}, {"id": "c-2", "name": "CRONUS International Ltd."}]})
        return FakeResponse(200, {"value": CUSTOMERS})


def test_customers_cli_prints_numbers_and_names_only(capsys):
    api = bc_online.BcOnline("t0ken", session=FakeSession())
    assert bc_online.main(["customers", "--company", "Contoso Office Supply", "--top", "10"], api=api) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0] == "8 customer(s) in Contoso Office Supply"
    assert "C1010" in out and "C1080" in out
    assert "http" not in out and "id-1" not in out and "t0ken" not in out


def test_unknown_company_is_a_clean_error(capsys):
    api = bc_online.BcOnline("t0ken", session=FakeSession())
    assert bc_online.main(["customers", "--company", "Nope"], api=api) == 2
    assert "not found" in capsys.readouterr().err


def test_url_has_select_order_and_top():
    api = bc_online.BcOnline("x", "Production")
    assert api.url("c-1", "customers", select=["number", "displayName"], orderby="number", top=10) == (
        "https://api.businesscentral.dynamics.com/v2.0/Production/api/v2.0/companies(c-1)/customers"
        "?$select=number,displayName&$orderby=number&$top=10")


def test_401_explains_the_token(capsys):
    class S401(FakeSession):
        def request(self, *a, **k):
            return FakeResponse(401)
    api = bc_online.BcOnline("old", session=S401())
    assert bc_online.main(["companies"], api=api) == 2
    assert "token" in capsys.readouterr().err
