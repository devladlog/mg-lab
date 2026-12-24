"""The PPL-12 canvas app source (pa.yaml) follows the layout rules the episode teaches, layoutcheck.py finds every kind
of violation in a broken copy, the screens show the right parts at phone, tablet and desktop widths, and the colour
pairs pass WCAG 2.1 AA."""
import copy
import re
import sys

import pytest
import yaml

from conftest import SRC

sys.path.insert(0, str(SRC / "tools"))
import layoutcheck as lc  # noqa: E402

APP = SRC / "app" / "Src"


def test_every_file_is_yaml_with_formulas_starting_with_equals():
    for p in APP.glob("*.pa.yaml"):
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        for screen in doc.get("Screens", {}).values():
            for name, ctrl, *_ in lc.walk(screen):
                for k, v in (ctrl.get("Properties") or {}).items():
                    assert str(v).startswith("="), f"{p.name} {name}.{k}"


def test_default_tablet_breakpoints_and_named_formulas():
    app, screens = lc.load_app(APP)
    assert lc.breakpoints(app) == [600, 900, 1200]          # Learn: tablet/web default
    formulas = app["Properties"]["Formulas"]
    for name in ("Brand", "HeaderHeight", "NavWidth", "OpenStatuses", "NavItems"):
        assert re.search(rf"^\s*=?{name} = ", formulas, re.M), name
    assert set(screens) == {"HomeScreen", "SitesScreen", "DetailScreen"}


def test_the_app_passes_its_own_layout_rules():
    assert lc.lint(APP) == []


def test_no_x_or_y_formulas_outside_gallery_templates_except_screen_roots():
    _, screens = lc.load_app(APP)
    for sname, screen in screens.items():
        roots = {n for n, _ in lc.children(screen)}
        for name, ctrl, parent, depth, gdepth, in_template in lc.walk(screen):
            p = lc.props(ctrl)
            if name in roots or in_template:
                continue
            assert not ({"X", "Y"} & set(p)), f"{sname}.{name}"   # containers place everything: nothing to overwrite by dragging


def broken():
    _, screens = lc.load_app(APP)
    s = copy.deepcopy(screens)
    home = s["HomeScreen"]["Children"][0]["conShell"]
    home["Properties"]["Width"] = "=1366"                                             # R2
    nav = home["Children"][0]["conNav"]
    nav["Properties"]["X"] = "=0"                                                     # R1
    btn = nav["Children"][0]["galNav"]["Children"][0]["btnNav"]
    btn["Properties"]["Width"] = "=Parent.Width"                                      # R3
    del btn["Properties"]["AccessibleLabel"]                                          # R5
    btn["Properties"]["Visible"] = "=SitesScreen.Size >= ScreenSize.Medium"           # R6
    inner = s["SitesScreen"]["Children"][0]["conSites"]["Children"][1]["galSites"]["Children"][1]["galSiteReqs"]
    inner["Properties"]["Items"] = "=FirstN(Search('Purchase requests', txt.Value, \"cpr_title\"), 5)"   # R7
    inner["Children"].append({"galThird": {"Control": "Gallery", "Variant": "Vertical", "Properties": {"Items": "=[1]"}}})  # R4
    return s


def test_layoutcheck_finds_every_rule_in_a_broken_copy(tmp_path):
    for p in APP.glob("*.pa.yaml"):
        (tmp_path / p.name).write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    for name, screen in broken().items():
        (tmp_path / f"{name}.pa.yaml").write_text(yaml.safe_dump({"Screens": {name: screen}}, sort_keys=False), encoding="utf-8")
    found = lc.lint(tmp_path)
    assert {f.split()[0] for f in found} == {"R1", "R2", "R3", "R4", "R5", "R6", "R7"}
    assert any("FirstN" in f for f in found) and any("Search" in f for f in found)
    assert lc.main(["lint", str(tmp_path)]) == 1


@pytest.mark.parametrize("width,size", [(390, 1), (820, 2), (1180, 3), (1920, 4)])
def test_screen_size_from_width(width, size):
    assert lc.size_for(width, [600, 900, 1200]) == size


def test_what_each_width_shows():
    out = "\n".join(lc.at(APP, [390, 820, 1180, 1920]))
    assert "390 px  Small      shown: btnMenu; hidden: conNav, lblCount; conColumns vertical" in out
    assert "820 px  Medium     shown: conNav; hidden: btnMenu, lblCount; conColumns vertical" in out
    assert "1180 px  Large      shown: conNav, lblCount; hidden: btnMenu; conColumns horizontal" in out


def test_paste_snippet_drops_the_version_suffix():
    text = lc.paste(APP / "HomeScreen.pa.yaml", "conHeader")
    assert "Control: ModernButton\n" in text and "@1.0.0" not in text and "- conHeader:" in text


def test_nested_gallery_done_right():
    _, screens = lc.load_app(APP)
    outer = screens["SitesScreen"]["Children"][0]["conSites"]["Children"][1]["galSites"]
    inner = outer["Children"][1]["galSiteReqs"]
    assert outer["Properties"]["Items"] == "=Choices('Purchase requests'.Site)"     # three rows, three inner queries
    items = inner["Properties"]["Items"]
    assert "Filter('Purchase requests', Site = ThisItem.Value, cpr_status in OpenStatuses)" in items
    assert inner["Variant"] == "Horizontal" and "Parent.TemplateWidth" in inner["Properties"]["Width"]


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


@pytest.mark.parametrize("fg,bg", [("#FFFFFF", "#080814"), ("#BAC0D4", "#080814"), ("#4B5563", "#FFFFFF"),
                                   ("#080814", "#F5F6FA"), ("#FFD600", "#080814")])
def test_colour_pairs_pass_wcag_aa(fg, bg):
    assert contrast(fg, bg) >= 4.5
