"""Offline tests for episode 4: the teaching files, the conflict repository and the merge check.

Run from the episode folder: python3 -m pytest -q tests
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

EP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EP / "src" / "scripts"))
import check_table_fields as chk  # noqa: E402
import make_conflict_repo as mk  # noqa: E402

GIT = EP / "src" / "git"
needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="Git isn't installed")


def fields_of(path: Path) -> list[str]:
    root = ET.parse(path).getroot()
    return [f.findtext("Name") for f in root.findall("./Fields/AxTableField")]


def run(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@contoso.example",
                           "-c", "merge.conflictStyle=merge", "-c", "commit.gpgsign=false", "-C", str(repo), *args],
                          capture_output=True, text=True)


def test_teaching_files_are_well_formed_and_differ_only_in_fields():
    base = GIT / "teaching-repo" / mk.TABLE
    assert fields_of(base) == ["SiteId", "Name", "Active"]
    assert fields_of(GIT / "variants" / "CprFacilitySite.city.xml") == ["SiteId", "Name", "Active", "City"]
    assert fields_of(GIT / "variants" / "CprFacilitySite.manager.xml") == ["SiteId", "Name", "Active", "SiteManager"]
    assert fields_of(GIT / "variants" / "CprFacilitySite.resolved.xml") == ["SiteId", "Name", "Active", "City",
                                                                             "SiteManager"]
    for f in (GIT / "teaching-repo" / "BuildPipeline" / "packages.config",
              GIT / "teaching-repo" / "BuildPipeline" / "nuget.config",
              GIT / "teaching-repo" / "Metadata" / "ContosoFacilities" / "Descriptor" / "ContosoFacilities.xml"):
        ET.parse(f)
    ids = [p.get("id") for p in ET.parse(GIT / "teaching-repo" / "BuildPipeline" / "packages.config").getroot()]
    assert len(ids) == 5 and len(set(ids)) == 5


def test_check_accepts_the_reviewed_resolution(capsys):
    assert chk.check(GIT / "variants" / "CprFacilitySite.resolved.xml") == 0
    assert "OK 5 field(s)" in capsys.readouterr().out


@needs_git
def test_conflict_accept_both_and_the_careful_resolution(tmp_path):
    repo = mk.build(tmp_path / "repo")
    assert run(repo, "branch", "--show-current").stdout.strip() == "main"
    assert run(repo, "merge", "feature/site-city").returncode == 0          # fast-forward
    second = run(repo, "merge", "feature/site-manager")
    assert second.returncode != 0 and "CONFLICT" in second.stdout
    table = repo / mk.TABLE
    lines = []
    assert chk.check(table, out=lines.append) == 1 and "conflict markers" in lines[-1]

    # "Accept both changes": the markers go, the XML is well formed, and the table is wrong.
    text = table.read_text(encoding="utf-8").splitlines(keepends=True)
    table.write_text("".join(l for l in text if not l.startswith(chk.MARKERS)), encoding="utf-8")
    lines = []
    assert chk.check(table, out=lines.append) == 1
    assert len(fields_of(table)) == 4 and "field 4 has 2 names" in lines[-1]

    # The reviewed resolution: two complete field elements.
    shutil.copyfile(GIT / "variants" / "CprFacilitySite.resolved.xml", table)
    assert chk.check(table, out=lambda s: None) == 0
    assert run(repo, "add", str(mk.TABLE)).returncode == 0
    assert run(repo, "commit", "-q", "--no-edit").returncode == 0
    parents = run(repo, "log", "-1", "--format=%P").stdout.split()
    assert len(parents) == 2


def test_build_refuses_a_folder_that_isnt_empty(tmp_path):
    (tmp_path / "x.txt").write_text("keep me", encoding="utf-8")
    with pytest.raises(SystemExit):
        mk.build(tmp_path)
