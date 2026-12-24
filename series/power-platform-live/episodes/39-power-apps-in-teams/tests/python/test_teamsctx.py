import importlib.util
import pathlib

import pytest

EP = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("teamsctx", EP / "src/tools/teamsctx.py")
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)
APP = EP / "src/app/Src"


def test_app_source_has_no_findings():
    assert tc.findings(APP) == []


def test_app_uses_only_learn_keys():
    keys = set()
    for f in tc.files(APP):
        keys |= set(tc.param_keys(f.read_text(encoding="utf-8")))
    assert keys == {"teamId", "theme", "hostClientType", "teamType", "userTeamRole", "locale"}


@pytest.mark.parametrize("formula,rule", [
    ('=Param("channelName")', "R1"),
    ('=Param("groupId")', "R2"),
    ('=Teams.ThisChannel.DisplayName', "R3"),
    ('=Switch(Teams.Theme.Name, TeamsTheme.Dark, 1, 0)', "R3"),
    ('=Param("theme")', "R4"),
])
def test_rules_fire(tmp_path, formula, rule):
    (tmp_path / "X.pa.yaml").write_text(f"App:\n  Properties:\n    Formulas: {formula}\n", encoding="utf-8")
    assert any(rule in f for f in tc.findings(tmp_path))


def test_theme_with_fallback_passes(tmp_path):
    (tmp_path / "X.pa.yaml").write_text('A: =Coalesce(Param("theme"), "default")\n', encoding="utf-8")
    assert tc.findings(tmp_path) == []
