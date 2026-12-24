"""PPL-37: python -m pytest tests/python -q"""
import importlib.util
import shutil
from pathlib import Path

EP = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("pagecheck", EP / "src/tools/pagecheck.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)
SCRIPT = (EP / "src/webresources/cpr_ppl37_commands.js").read_text(encoding="utf-8")
FIX = Path(__file__).parent / "fixtures/SampleSolution"


def test_names_from_script():
    assert pc.page_names(SCRIPT) == {"quickApprove": "cpr_ppl37quickapprove_xxxxx",
                                     "budgetPane": "cpr_ppl37budgetpane_xxxxx"}


def test_types_are_read():
    apps = pc.canvas_apps(FIX)
    assert apps["cpr_ppl37quickapprove_xxxxx"]["label"] == "custom page"
    assert apps["cpr_ppl12requestexplorer_xxxxx"]["label"] == "classic canvas app"


def test_clean_solution_passes():
    assert pc.check(FIX, SCRIPT) == []


def test_missing_page_fails(tmp_path):
    shutil.copytree(FIX, tmp_path / "s")
    (tmp_path / "s/CanvasApps/cpr_ppl37budgetpane_xxxxx.meta.xml").unlink()
    assert pc.check(tmp_path / "s", SCRIPT) == ["budgetPane: cpr_ppl37budgetpane_xxxxx is not in the solution"]


def test_standalone_app_is_not_a_page():
    script = SCRIPT.replace("cpr_ppl37budgetpane_xxxxx", "cpr_ppl12requestexplorer_xxxxx")
    assert pc.check(FIX, script) == ["budgetPane: cpr_ppl12requestexplorer_xxxxx is a classic canvas app, not a custom page"]


def test_cli_exit_codes(capsys):
    assert pc.main(["check", str(FIX), str(EP / "src/webresources/cpr_ppl37_commands.js")]) == 0
    assert "2 page names in the script, 0 problems" in capsys.readouterr().out
