"""The solution shell packs and unpacks with the real Power Platform CLI (offline) and agrees with the schema."""
import shutil
import xml.etree.ElementTree as ET

import pytest

from conftest import SOLUTION, run

TYPE_CODES = {"String": "100000000", "Number": "100000001"}
pytestmark = pytest.mark.skipif(shutil.which("pac") is None, reason="pac CLI not on PATH")


def manifest(folder):
    return ET.parse(folder / "Other" / "Solution.xml").getroot().find("SolutionManifest")


def test_manifest_matches_the_schema(schema):
    m = manifest(SOLUTION)
    assert m.findtext("UniqueName") == schema["solution"]["uniqueName"]
    assert m.findtext("Version") == schema["solution"]["version"]
    assert m.findtext("Managed") == "0"
    pub = m.find("Publisher")
    assert pub.findtext("UniqueName") == schema["publisher"]["uniqueName"]
    assert pub.findtext("CustomizationPrefix") == schema["publisher"]["prefix"]
    assert pub.findtext("CustomizationOptionValuePrefix") == str(schema["publisher"]["optionValuePrefix"])
    roots = {rc.get("schemaName") for rc in m.find("RootComponents")}
    assert roots == {v["schemaName"] for v in schema["environmentVariables"] if v["part"] == "1a"}


def test_environment_variable_files_match_the_schema(schema):
    for v in (v for v in schema["environmentVariables"] if v["part"] == "1a"):
        root = ET.parse(SOLUTION / "environmentvariabledefinitions" / v["schemaName"] / "environmentvariabledefinition.xml").getroot()
        assert root.get("schemaname") == v["schemaName"]
        assert (root.findtext("defaultvalue") or "") == v["default"]
        assert root.find("displayname").get("default") == v["displayName"]
        assert root.findtext("type") == TYPE_CODES[v["type"]]


def test_pack_and_unpack_round_trip(source_copy, tmp_path):
    zipfile = tmp_path / "ContosoProcure.zip"
    packed = run("pac", "solution", "pack", "--zipfile", zipfile, "--folder", source_copy, "--packagetype", "Unmanaged")
    assert packed.code == 0 and zipfile.exists(), packed
    out = tmp_path / "unpacked"
    unpacked = run("pac", "solution", "unpack", "--zipfile", zipfile, "--folder", out, "--packagetype", "Unmanaged")
    assert unpacked.code == 0, unpacked
    assert manifest(out).find("Publisher").findtext("CustomizationPrefix") == "cpr"
    names = sorted(p.name for p in (out / "environmentvariabledefinitions").iterdir())
    assert names == sorted(p.name for p in (SOLUTION / "environmentvariabledefinitions").iterdir())
    for name in names:
        rel = f"environmentvariabledefinitions/{name}/environmentvariabledefinition.xml"
        assert ET.parse(out / rel).getroot().findtext("defaultvalue") == ET.parse(SOLUTION / rel).getroot().findtext("defaultvalue")
