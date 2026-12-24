"""Offline tests for src/scripts/check_contracts.py and the contracts it reads (no tenant, no sign-in).

Run from the episode folder: python -m pytest tests/python -q -p no:cacheprovider
"""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "src" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_contracts as cc  # noqa: E402


def test_ten_contracts_and_only_the_agent_is_open():
    docs = dict(cc.load_all())
    assert len(docs) == 10
    results = {name: cc.check(doc) for name, doc in docs.items()}
    assert all(not bad for bad, _ in results.values())
    open_ones = {name: items for name, (_, items) in results.items() if items}
    assert open_ones == {"budget-advisor-agent": ["identity.runs_as", "telemetry.what", "telemetry.where"]}


def test_every_contract_names_the_episode_that_builds_it():
    for name, doc in cc.load_all():
        assert str(doc["built_in"]).startswith("episode"), name


def test_malformed_contract_is_reported():
    bad, open_items = cc.check({"component": "x", "kind": "y", "built_in": "episode 1", "purpose": "z",
                                "inputs": [{"name": "a"}], "outputs": [], "errors": [{"when": "w", "surface": "TBD"}],
                                "identity": {"runs_as": "u"}, "telemetry": "logs"})
    assert "inputs #1: type missing" in bad
    assert "outputs: needs at least one entry" in bad
    assert "identity: callers missing" in bad
    assert any(b.startswith("telemetry: needs") for b in bad)
    assert open_items == ["errors.surface"]


def test_exit_codes(capsys):
    assert cc.main([]) == 0
    out = capsys.readouterr().out
    assert "10 contracts: 9 complete, 1 open, 0 malformed" in out
    assert cc.main(["--strict"]) == 1


def test_contracts_are_fictional_and_have_no_ids():
    import re
    text = "".join(p.read_text(encoding="utf-8") for p in cc.CONTRACTS.glob("*.yaml"))
    assert not re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", text, re.I)
    tenant_domain = "on" + "microsoft.com"     # spelled in two parts so the repository's leak scan doesn't match itself
    assert tenant_domain not in text and "dynamics.com" not in text
