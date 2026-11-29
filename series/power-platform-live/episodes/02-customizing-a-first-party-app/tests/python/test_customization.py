"""The customization specification follows the rules the episode teaches, the view file is generated from it, and the
state check reads the right things (against an in-memory Web API)."""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest
import yaml

import ppl02_state as state
from conftest import EPISODE, SRC
from fakedv import FakeDataverse

SPEC = yaml.safe_load((SRC / "customization" / "contososaleslab.yaml").read_text(encoding="utf-8"))


def all_new_logical_names():
    names = [c["logicalName"] for cols in SPEC["newColumns"].values() for c in cols]
    for t in SPEC["newTables"]:
        names += [t["logicalName"], t["primaryColumn"]["logicalName"]] + [c["logicalName"] for c in t["columns"]]
    return names


def test_every_new_schema_name_uses_the_publisher_prefix_in_lower_case():
    prefix = SPEC["publisher"]["prefix"]
    assert re.fullmatch(r"[a-z]{2,8}", prefix) and not prefix.startswith("mscrm")
    for n in all_new_logical_names():
        assert n.startswith(prefix + "_") and n == n.lower(), n


def test_generated_names_are_not_hard_coded():
    assert SPEC["publisher"]["choiceValuePrefix"] == "generated"
    lookups = [c for t in SPEC["newTables"] for c in t["columns"] if c["type"] == "lookup"]
    assert lookups and all(c["relationship"] == "generated" for c in lookups)
    text = (SRC / "customization" / "contososaleslab.yaml").read_text(encoding="utf-8")
    assert not re.search(r"\b\d{9}\b", text), "no option values: they come from the generated choice value prefix"


def test_microsoft_tables_are_added_segmented():
    assert SPEC["existingTables"] == [{"logicalName": "opportunity", "addedWith": "no objects"}]


def test_new_form_elements_live_in_a_new_tab():
    tab = SPEC["form"]["newTab"]
    assert tab["label"] == "Delivery" and len(tab["sections"]) == 3
    cols = [c["logicalName"] for c in SPEC["newColumns"]["opportunity"]]
    assert tab["sections"][0]["columns"] == cols


def test_choices_have_unique_labels():
    for c in [c for cols in SPEC["newColumns"].values() for c in cols] + [c for t in SPEC["newTables"] for c in t["columns"]]:
        if c["type"] == "choice":
            assert len(set(c["options"])) == len(c["options"]) >= 3


def test_view_file_is_generated_from_the_spec():
    r = subprocess.run([sys.executable, str(SRC / "customization" / "build_view.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_view_fetchxml_is_well_formed_and_matches_the_spec():
    text = (SRC / "customization" / "views" / SPEC["view"]["fileName"]).read_text(encoding="utf-8")
    fetch, layout = text.split("<!-- layoutxml -->")
    root = ET.fromstring(fetch.split("-->", 1)[1])
    ent = root.find("entity")
    assert ent.get("name") == "opportunity"
    attrs = [a.get("name") for a in ent.findall("attribute")]
    assert attrs[:-1] == SPEC["view"]["columns"] and attrs[-1] == "opportunityid"
    cond = ent.find("filter/condition")
    assert (cond.get("attribute"), cond.get("operator"), cond.get("value")) == ("statecode", "eq", "0")
    grid = ET.fromstring(layout.strip())
    assert [c.get("name") for c in grid.iter("cell")] == SPEC["view"]["columns"]


class MetadataFake(FakeDataverse):
    """FakeDataverse plus entity/attribute metadata: GET EntityDefinitions(...)/Attributes(...) answers 200 or 404."""

    def __init__(self, tables=None, attributes=()):
        super().__init__(tables)
        self.attributes = set(attributes)

    def __call__(self, method, path, body):
        m = re.match(r"EntityDefinitions\(LogicalName='(\w+)'\)(?:/Attributes\(LogicalName='(\w+)'\))?", path)
        if m:
            self.requests.append((method, path.split("?")[0]))
            key = m.group(1) if not m.group(2) else f"{m.group(1)}.{m.group(2)}"
            return (200, {"LogicalName": key}) if key in self.attributes else (404, None)
        return super().__call__(method, path, body)


EMPTY = {"savedqueries": [], "savedqueryvisualizations": []}


def built_environment():
    tables = {"publishers": [{"publisherid": "p", "uniquename": "contososaleslab", "customizationprefix": "csl"}],
              "solutions": [{"solutionid": "s", "uniquename": "ContosoSalesLab"}],
              "savedqueries": [{"savedqueryid": "v", "name": SPEC["view"]["name"], "returnedtypecode": "opportunity"}],
              "savedqueryvisualizations": [{"savedqueryvisualizationid": "c", "name": SPEC["chart"]["name"]}]}
    attrs = [f"opportunity.{c['logicalName']}" for c in SPEC["newColumns"]["opportunity"]]
    attrs += ["csl_sitevisit"] + [f"csl_sitevisit.{c['logicalName']}" for c in SPEC["newTables"][0]["columns"]]
    return MetadataFake(tables, attrs)


@pytest.fixture(autouse=True)
def _extra_tables(monkeypatch):
    import fakedv
    monkeypatch.setitem(fakedv.KEYS, "savedqueries", "savedqueryid")
    monkeypatch.setitem(fakedv.KEYS, "savedqueryvisualizations", "savedqueryvisualizationid")


def test_state_on_an_empty_environment_reports_everything_missing(capsys):
    assert state.main(["show"], transport=MetadataFake(EMPTY)) == 1
    out = capsys.readouterr().out
    assert "OK " not in out and out.count("MISSING") == 2 + 3 + 1 + 4 + 1 + 1


def test_state_after_the_episode_reports_everything_ok(capsys):
    assert state.main(["show"], transport=built_environment()) == 0
    assert "0 missing up to part chart" in capsys.readouterr().out


def test_state_up_to_a_part_ignores_later_parts(capsys):
    env = built_environment()
    env.tables["savedqueryvisualizations"].clear()
    assert state.main(["show", "--part", "view"], transport=env) == 0
    assert state.main(["show"], transport=env) == 1


def test_state_only_reads():
    env = built_environment()
    state.main(["show"], transport=env)
    assert {m for m, _ in env.requests} == {"GET"}


def test_dvlite_copy_is_byte_identical_to_the_shared_file():
    assert (SRC / "scripts" / "dvlite.py").read_bytes() == (EPISODE.parents[1] / "shared" / "dvlite.py").read_bytes()
