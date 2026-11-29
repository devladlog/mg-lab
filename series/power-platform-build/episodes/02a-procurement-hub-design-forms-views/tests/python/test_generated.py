"""The generated FetchXML views, theme web resource and logo: up to date, well formed, and as Learn documents them."""
import re
import xml.etree.ElementTree as ET

import pytest

from conftest import HUB, SRC, build_hub


def test_generated_files_are_up_to_date():
    assert build_hub.main(["--check"]) == 0, "run python src/model-driven/build_hub.py and commit the result"


VIEW_FILES = sorted((HUB / "views").glob("*.xml"))


def test_one_file_per_view(spec):
    assert [p.stem for p in VIEW_FILES] == sorted(build_hub.slug(v["name"]) for v in spec["views"])


@pytest.mark.parametrize("path", VIEW_FILES, ids=lambda p: p.stem)
def test_each_view_is_well_formed_and_its_layout_columns_are_fetched(path):
    root = ET.parse(path).getroot()
    entity = root.find("fetchxml/fetch/entity")
    fetched = {a.get("name") for a in entity.findall("attribute")}
    shown = [c.get("name") for c in root.findall("layoutxml/grid/row/cell")]
    assert set(shown) <= fetched
    assert f"{entity.get('name')}id" in fetched
    assert root.find("layoutxml/grid").get("jump") in shown
    ops = {c.get("operator") for c in entity.iter("condition")}
    assert ops <= set().union(*build_hub.OPERATORS.values())


def test_choice_filters_use_schema_values(model):
    root = ET.parse(HUB / "views" / "in-procurement.xml").getroot()
    values = [int(v.text) for v in root.iter("value")]
    opts = model.options(model.column("cpr_purchaserequest", "cpr_status"))
    assert values == [opts[x] for x in ("Approved", "Sourcing", "Ordered", "Partially received")]


def test_overdue_excludes_finished_requests_with_ne_conditions(model):
    root = ET.parse(HUB / "views" / "overdue.xml").getroot()
    conds = [(c.get("attribute"), c.get("operator"), c.get("value")) for c in root.iter("condition")]
    opts = model.options(model.column("cpr_purchaserequest", "cpr_status"))
    assert ("cpr_neededby", "olderthan-x-days", "1") in conds
    assert {int(v) for a, o, v in conds if o == "ne"} == {opts[x] for x in ("Received", "Closed", "Cancelled", "Rejected")}


# Learn, modern themes for model-driven apps: the CustomTheme attributes and the AppHeaderColors attributes.
THEME_ATTRS = {"basePaletteColor", "lockPrimary", "font", "vibrancy", "hueTorsion", "logoWebResource", "logoTooltip"}
HEADER_ATTRS = {"background", "foreground", "backgroundHover", "foregroundHover", "backgroundPressed", "foregroundPressed",
                "backgroundSelected", "foregroundSelected"}


def test_the_theme_xml_uses_only_documented_attributes(spec):
    root = ET.parse(SRC / "webresources" / "cpr_mgtheme.xml").getroot()
    assert root.tag == "CustomTheme"
    assert set(root.attrib) <= THEME_ATTRS
    header = root.find("AppHeaderColors")
    assert set(header.attrib) == HEADER_ATTRS
    assert root.get("logoWebResource") == spec["theme"]["logo"]["name"]
    for v in list(root.attrib.values()) + list(header.attrib.values()):
        if v.startswith("#"):
            assert re.fullmatch(r"#[0-9A-F]{6}", v)


def test_the_web_resource_names_carry_the_publisher_prefix(spec, schema):
    for wr in (spec["theme"]["webResource"], spec["theme"]["logo"]):
        assert wr["name"].startswith(schema["publisher"]["prefix"] + "_")


def test_the_logo_is_the_recommended_size_and_uses_brand_colours(spec, brand):
    root = ET.parse(SRC / "webresources" / "cpr_mglogo.svg").getroot()
    assert (root.get("width"), root.get("height")) == ("156", "48")   # Learn: recommended 156 x 48 pixels
    colours = {e.get("fill") for e in root.iter() if e.get("fill")}
    assert colours <= set(brand["colors"].values())
    assert root.get("aria-label") == "MG Lab"
