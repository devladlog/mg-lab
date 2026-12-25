"""Tests for src/tools/card_check.py against the episode's cards and a fixture with every problem."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "tools"))
import card_check  # noqa: E402

CARDS = ROOT / "src" / "cards"
BAD = ROOT / "tests" / "fixtures" / "cards" / "bad-card.json"


def rules(path, mode="wait", level=None):
    _, found = card_check.check_file(path, mode)
    return sorted(f.rule for f in found if level is None or f.level == level)


def test_work_order_card_is_clean_for_the_wait_action():
    info, found = card_check.check_file(CARDS / "ppl42-work-order.json", "wait")
    assert info["version"] == "1.5" and info["inputs"] == 2 and info["actions"] == 1
    assert [f.level for f in found] == ["INFO"]
    assert "WO_TITLE" in found[0].message and "WO_REQUESTER" in found[0].message


def test_work_order_card_fails_as_a_plain_post():
    # The gotcha: Action.Submit only works on a card posted by a "wait for a response" action.
    assert rules(CARDS / "ppl42-work-order.json", "post", "FAIL") == ["AC006"]


def test_notice_card_is_fine_as_a_plain_post_but_not_for_waiting():
    assert rules(CARDS / "ppl42-notice.json", "post", "FAIL") == []
    assert rules(CARDS / "ppl42-notice.json", "wait", "FAIL") == ["AC007"]


def test_bad_card_finds_every_problem():
    assert rules(BAD, "wait", "FAIL") == ["AC002", "AC005", "AC008"]
    assert rules(BAD, "wait", "WARN") == ["AC004", "AC009", "AC009", "AC010", "AC010", "AC010", "AC011"]


def test_curly_quotes_are_explained():
    _, found = card_check.check_text('{\u201ctype\u201d: \u201cAdaptiveCard\u201d}')
    assert found[0].rule == "AC001" and "curly quotes" in found[0].message


def test_size_limit():
    card = json.loads((CARDS / "ppl42-notice.json").read_text(encoding="utf-8"))
    card["body"].append({"type": "TextBlock", "text": "x" * 30_000, "wrap": True})
    _, found = card_check.check_text(json.dumps(card), "post")
    assert [f.level for f in found if f.rule == "AC003"] == ["FAIL"]


def test_cli_exit_codes(capsys):
    assert card_check.main([str(CARDS / "ppl42-work-order.json")]) == 0
    assert card_check.main([str(BAD)]) == 1
    out = capsys.readouterr().out
    assert "3 FAIL, 7 WARN" in out
