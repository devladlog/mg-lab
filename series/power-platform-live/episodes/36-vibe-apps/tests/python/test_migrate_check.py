"""Tests for src/tools/migrate_check.py: source checks (folder and .zip), prompt checks, and the prompt builder."""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "tools"))
import migrate_check as mc  # noqa: E402

FIX = ROOT / "tests" / "fixtures"
PROMPTS = ROOT / "src" / "prompts"


def rules(findings, level=None):
    return sorted(f.rule for f in findings if level is None or f.level == level)


def test_good_source_is_clean():
    info, f = mc.check_source(FIX / "vibe-source-good")
    assert info["app"] == "Site Inspection Tracker"
    assert rules(f) == ["VM103"]


def test_bad_source_finds_every_problem():
    _, f = mc.check_source(FIX / "vibe-source-bad")
    assert rules(f, "FAIL") == ["VM101"]
    assert rules(f, "WARN") == ["VM102", "VM102", "VM104"]


def test_zip_source_and_size_limit(tmp_path, monkeypatch):
    z = tmp_path / "Site Inspection Tracker.zip"
    with zipfile.ZipFile(z, "w") as out:
        for p in (FIX / "vibe-source-good").rglob("*"):
            if p.is_file():
                out.write(p, p.relative_to(FIX / "vibe-source-good").as_posix())
    info, f = mc.check_source(z)
    assert info["zip"] and info["app"] == "Site Inspection Tracker" and rules(f, "FAIL") == []
    monkeypatch.setattr(mc, "ATTACH_LIMIT", 100)
    _, f = mc.check_source(z)
    assert rules(f, "FAIL") == ["VM105"]


def test_not_a_vibe_download():
    _, f = mc.check_source(FIX / "prompts")
    assert rules(f, "FAIL") == ["VM106"]


def test_good_migration_prompt_is_clean():
    _, f = mc.check_prompt((PROMPTS / "migrate-site-inspection.txt").read_text(encoding="utf-8"))
    assert f == []


def test_bad_migration_prompt():
    info, f = mc.check_prompt((FIX / "prompts" / "bad-migration.txt").read_text(encoding="utf-8"))
    assert info["data"] == "dataverse"
    assert rules(f, "FAIL") == ["VM201", "VM202", "VM204", "VM206", "VM209"]
    assert rules(f, "WARN") == ["VM205", "VM208"]


def test_cowork_needs_the_app_prefix():
    text = (PROMPTS / "migrate-site-inspection.txt").read_text(encoding="utf-8")
    assert rules(mc.check_prompt(text, target="cowork")[1]) == ["VM207"]
    assert mc.check_prompt("/app " + text, target="cowork")[1] == []
    assert rules(mc.check_prompt("/app " + text, target="copilot-studio")[1], "WARN") == ["VM207"]


def test_builder_output_passes_the_checker():
    spec = {
        "app": "Demo Sign-ups", "source": "app-builder", "target": "cowork",
        "purpose": "the Contoso Facilities team book demo slots",
        "screens": ["Upcoming demos", "Sign up", "My demos"], "tasks": "book, change or cancel their own slots",
        "data": {"kind": "sharepoint", "site_url": "https://contoso.example/sites/MGLabDemo",
                 "lists": ["PPL41 Demo sign-ups"]},
    }
    text = mc.build_prompt(spec)
    assert text.startswith("/app I'm migrating my app, Demo Sign-ups, from App Builder.")
    info, f = mc.check_prompt(text, "cowork", "app-builder")
    assert info["data"] == "sharepoint" and f == []


def test_app_builder_with_dataverse_is_flagged():
    text = (PROMPTS / "migrate-site-inspection.txt").read_text(encoding="utf-8").replace("Power Apps Vibe", "App Builder")
    assert rules(mc.check_prompt(text, source="app-builder")[1], "WARN") == ["VM210"]


def test_cli_build_and_exit_codes(tmp_path, capsys):
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"app": "X Tracker", "purpose": "a team track x", "screens": ["List"],
                                "tasks": "add items", "data": {"kind": "none"}}), encoding="utf-8")
    assert mc.main(["build", str(spec)]) == 0
    assert mc.main(["prompt", str(FIX / "prompts" / "bad-migration.txt")]) == 1
    assert "5 FAIL, 2 WARN" in capsys.readouterr().out


def test_build_swaps_the_site_host_from_an_environment_variable(tmp_path, monkeypatch, capsys):
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"app": "Demo Sign-ups", "source": "app-builder", "target": "cowork",
                                "purpose": "a team book demo slots", "screens": ["Sign up"], "tasks": "book slots",
                                "data": {"kind": "sharepoint", "site_url": "https://contoso.sharepoint.com/sites/MGLabDemo",
                                         "lists": ["PPL41 Demo sign-ups"]}}), encoding="utf-8")
    monkeypatch.setenv("PPL_TEST_SP_HOST", "lab.example.sharepoint.com")
    assert mc.main(["build", str(spec), "--site-host-env", "PPL_TEST_SP_HOST", "--prompt-only"]) == 0
    out = capsys.readouterr().out
    assert "https://lab.example.sharepoint.com/sites/MGLabDemo" in out and "FAIL" not in out
    monkeypatch.delenv("PPL_TEST_SP_HOST")
    assert mc.main(["build", str(spec), "--site-host-env", "PPL_TEST_SP_HOST"]) == 2
