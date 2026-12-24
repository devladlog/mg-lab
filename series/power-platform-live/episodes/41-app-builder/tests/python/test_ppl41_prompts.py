"""PPL-41 checks of the episode's prompts with migrate_check.py, which lives in PPL-36 (src/tools)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "36-vibe-apps" / "src" / "tools"))
import migrate_check as mc  # noqa: E402


def rules(findings, level=None):
    return sorted(f.rule for f in findings if level is None or f.level == level)


def test_demo_signups_spec_builds_a_clean_cowork_prompt():
    spec = json.loads((ROOT / "src" / "migration" / "demo-signups.json").read_text(encoding="utf-8"))
    text = mc.build_prompt(spec)
    assert text.startswith("/app I'm migrating my app, Demo Sign-ups, from App Builder.")
    info, f = mc.check_prompt(text, "cowork", "app-builder")
    assert info["data"] == "sharepoint" and f == []


def test_cowork_describe_prompt_has_the_prefix_and_rules_out_copies():
    text = (ROOT / "src" / "prompts" / "cowork-describe.txt").read_text(encoding="utf-8")
    assert text.startswith("/app ")
    assert "Don't create new lists, and don't use sample data." in text


def test_bad_cowork_prompt_fails_every_rule():
    text = (ROOT / "tests" / "fixtures" / "prompts" / "bad-cowork.txt").read_text(encoding="utf-8")
    _, f = mc.check_prompt(text, "cowork", "app-builder")
    assert rules(f, "FAIL") == ["VM201", "VM202", "VM204", "VM206", "VM207", "VM209"]
    assert rules(f, "WARN") == ["VM205", "VM208", "VM210"]
