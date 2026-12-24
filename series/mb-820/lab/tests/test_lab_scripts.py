"""Tests for the MB-820 lab scripts: the workspace builder and the app id script. They run the scripts with
PowerShell 7 (pwsh) on temporary folders. Run from the lab folder: python -m pytest -q tests"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parents[1]
ZERO = "00000000-0000-0000-0000-000000000000"
APPS = {"Contoso Rental Library": "ContosoRentalLibrary", "Contoso Equipment Rental": "ContosoEquipmentRental",
        "Contoso Equipment Rental Tests": "ContosoEquipmentRentalTests"}
pytestmark = pytest.mark.skipif(shutil.which("pwsh") is None, reason="PowerShell 7 (pwsh) isn't installed")


def pwsh(script: str, *args: str) -> str:
    out = subprocess.run(["pwsh", "-NoProfile", "-File", str(LAB / script), *args], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout


def manifest(ws: Path, name: str) -> dict:
    return json.loads((ws / APPS[name] / "app.json").read_text(encoding="utf-8"))


def test_workspace_for_episode_3_has_three_projects_and_no_episode_2_sketch(tmp_path):
    ws = tmp_path / "ws"
    pwsh("Build-Mb820Workspace.ps1", "-UpTo", "3", "-Target", str(ws))
    assert sorted(p.name for p in ws.iterdir() if p.is_dir()) == sorted(APPS.values())
    assert (ws / "ContosoRental.code-workspace").exists() and (ws / "contoso.ruleset.json").exists()
    assert not (ws / "ContosoEquipmentRental" / "AppSourceCop.json").exists()
    assert not (ws / "ContosoEquipmentRental" / "src" / "Equipment.Table.al").exists()
    for name in APPS:
        assert manifest(ws, name)["id"] == ZERO          # the repository holds placeholders only


def test_app_ids_are_distinct_consistent_and_stable(tmp_path):
    ws = tmp_path / "ws"
    pwsh("Build-Mb820Workspace.ps1", "-UpTo", "3", "-Target", str(ws))
    before = (ws / "ContosoEquipmentRental" / "app.json").read_text(encoding="utf-8")
    pwsh("Set-ContosoAppIds.ps1", "-Workspace", str(ws))
    ids_file = tmp_path / "ws.app-ids.json"
    ids = json.loads(ids_file.read_text(encoding="utf-8"))
    assert set(ids) == set(APPS) and len(set(ids.values())) == 3 and ZERO not in ids.values()

    lib, main, tests = (ids[n] for n in APPS)
    m = manifest(ws, "Contoso Equipment Rental")
    t = manifest(ws, "Contoso Equipment Rental Tests")
    assert manifest(ws, "Contoso Rental Library")["id"] == lib and m["id"] == main and t["id"] == tests
    assert m["dependencies"][0]["id"] == lib and m["internalsVisibleTo"][0]["id"] == tests
    assert [d["id"] for d in t["dependencies"]] == [lib, main]

    after = (ws / "ContosoEquipmentRental" / "app.json").read_text(encoding="utf-8")
    assert after.replace(main, ZERO).replace(lib, ZERO).replace(tests, ZERO) == before   # layout unchanged
    assert not (ws / "ContosoEquipmentRental" / "app.json").read_bytes().startswith(b"\xef\xbb\xbf")

    # A clean rebuild brings the placeholders back; the stored ids come back with the next run.
    pwsh("Build-Mb820Workspace.ps1", "-UpTo", "3", "-Target", str(ws), "-Clean")
    assert manifest(ws, "Contoso Equipment Rental")["id"] == ZERO and ids_file.exists()
    pwsh("Set-ContosoAppIds.ps1", "-Workspace", str(ws))
    assert json.loads(ids_file.read_text(encoding="utf-8")) == ids
    assert manifest(ws, "Contoso Equipment Rental")["id"] == main
