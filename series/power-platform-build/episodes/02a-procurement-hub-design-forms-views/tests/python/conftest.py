"""Paths and fixtures for part 2A's tests (run from the episode folder: python -m pytest tests/python). Offline."""
import json
import sys
from pathlib import Path

import pytest
import yaml

EPISODE = Path(__file__).resolve().parents[2]
SRC = EPISODE / "src"
HUB = SRC / "model-driven"
PART_1A = EPISODE.parent / "01a-plan-environments-solution"
SHARED_SCHEMA = PART_1A / "src" / "schema" / "contosoprocure.schema.json"
SHARED_BRAND = PART_1A / "src" / "brand" / "brand.yaml"
sys.path.insert(0, str(HUB))
import build_hub  # noqa: E402


@pytest.fixture(scope="session")
def spec():
    return yaml.safe_load((HUB / "procurement-hub.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def schema():
    return json.loads((SRC / "schema" / "contosoprocure.schema.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def brand():
    return yaml.safe_load((SRC / "brand" / "brand.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def model(schema):
    return build_hub.Model(schema)
