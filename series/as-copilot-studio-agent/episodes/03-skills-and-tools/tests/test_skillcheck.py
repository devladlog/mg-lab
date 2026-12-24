"""Tests for skillcheck (src/skillcheck/skillcheck.py) and the episode's skill files. Run: python -m pytest -q tests"""
from __future__ import annotations

import importlib.util
import io
import sys
import zipfile
from pathlib import Path

import pytest

EP = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("skillcheck", EP / "src" / "skillcheck" / "skillcheck.py")
sc = importlib.util.module_from_spec(spec)
sys.modules["skillcheck"] = sc   # dataclasses need the module registered
spec.loader.exec_module(sc)

GOOD = b"---\nname: vendor-request-intake\ndescription: Use when someone wants a new vendor.\n---\n\n# Steps\n1. Ask.\n"


def check(raw: bytes, max_description: int = 300):
    return sc.check_text(raw, "t.md", max_description)


def report(paths) -> tuple[int, str]:
    buf = io.StringIO()
    code = sc.run([Path(p) for p in paths], out=buf)
    return code, buf.getvalue()


@pytest.mark.parametrize("name", ["a", "vendor-request-intake", "skill2", "a--b"])
def test_names_that_follow_learns_rule(name):
    r = check(GOOD.replace(b"vendor-request-intake", name.encode()))
    assert not r.errors, r.errors


@pytest.mark.parametrize("name", ["Vendor-Request", "-vendor", "vendor-", "vendor_request", "vendor request"])
def test_names_that_break_learns_rule(name):
    r = check(GOOD.replace(b"vendor-request-intake", f'"{name}"'.encode()))
    assert any("lowercase letters" in e for e in r.errors)


def test_good_file_passes():
    r = check(GOOD)
    assert not r.errors and not r.warnings and r.name == "vendor-request-intake"


def test_missing_name_and_description():
    r = check(b"---\ntitle: x\n---\nbody\n")
    assert "missing name" in r.errors and any(e.startswith("missing description") for e in r.errors)


def test_unquoted_colon_is_invalid_yaml():
    r = check(b"---\nname: trip-request-checklist\ndescription: Use when: an employee plans a trip\n---\nbody\n")
    assert len(r.errors) == 1 and r.errors[0].startswith("invalid YAML front matter")


def test_byte_order_mark_and_non_utf8():
    assert any("byte-order mark" in e for e in check(b"\xef\xbb\xbf" + GOOD).errors)
    assert any("not UTF-8" in e for e in check(GOOD.replace(b"Steps", b"\xe9tapes")).errors)


def test_no_front_matter():
    assert any("no YAML front matter" in e for e in check(b"# Just a heading\n").errors)


def test_front_matter_that_is_not_a_mapping():
    assert any("key: value" in e for e in check(b"---\n- a\n- b\n---\nbody\n").errors)


def test_warnings_for_long_or_multiline_description_and_empty_body():
    long_desc = b"---\nname: x\ndescription: " + b"word " * 80 + b"\n---\nbody\n"
    assert any("our threshold of 300" in w for w in check(long_desc).warnings)
    multi = b"---\nname: x\ndescription: |\n  line one\n  line two\n---\nbody\n"
    assert any("spans 2 lines" in w for w in check(multi).warnings)
    assert any("no instructions" in w for w in check(b"---\nname: x\ndescription: y\n---\n").warnings)


def test_duplicate_names_fail(tmp_path):
    (tmp_path / "a.md").write_bytes(GOOD)
    (tmp_path / "b.md").write_bytes(GOOD)
    code, out = report([tmp_path])
    assert code == 1 and "duplicate skill name 'vendor-request-intake' (also in a.md)" in out


def test_zip_packages(tmp_path):
    good = tmp_path / "good.zip"
    with zipfile.ZipFile(good, "w") as z:
        z.writestr("vendor-request-intake/SKILL.md", GOOD)
        z.writestr("vendor-request-intake/templates/request.md", "template")
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as z:
        z.writestr("notes.md", "no skill here")
    code, out = report([good, bad])
    assert code == 1
    assert "OK    good.zip:vendor-request-intake/SKILL.md" in out and "1 supporting file(s)" in out
    assert "FAIL  bad.zip" in out and "no SKILL.md" in out


def test_readme_is_not_a_skill(tmp_path):
    (tmp_path / "README.md").write_text("# notes")
    (tmp_path / "a.md").write_bytes(GOOD)
    code, out = report([tmp_path])
    assert code == 0 and "README" not in out


def test_episode_files_incoming_fails_for_two_reasons():
    code, out = report([EP / "src" / "skills" / "incoming"])
    assert code == 1
    assert "name 'Vendor-Risk-Summary'" in out and "missing description" in out
    assert "1 skill file(s): 0 OK, 0 with warnings, 1 failed" in out


def test_episode_files_to_upload_pass():
    code, out = report([EP / "src" / "skills"])
    assert code == 0 and "2 skill file(s): 2 OK, 0 with warnings, 0 failed" in out


def test_fixed_copy_keeps_the_colleagues_instructions():
    def body(p):
        return p.read_text(encoding="utf-8").split("\n---\n", 1)[1]
    assert body(EP / "src/skills/vendor-risk-summary.md") == body(EP / "src/skills/incoming/vendor-risk-summary.md")


def test_practice_run_skill_files_of_episode_6():
    pack = EP.parent / "06-timed-practice-run" / "src" / "practice"
    if not pack.exists():
        pytest.skip("episode 6 pack not next to this episode")
    code, out = report([pack / "skills"])
    assert code == 1 and "invalid YAML front matter" in out and "OK    trip-faq-draft.md" in out
    code, _ = report([pack / "answers" / "trip-request-checklist.fixed.md"])
    assert code == 0
