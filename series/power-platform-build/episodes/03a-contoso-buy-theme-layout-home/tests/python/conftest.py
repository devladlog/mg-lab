"""Paths and fixtures for part 3A's Python tests (run from the episode folder: python -m pytest tests/python). Offline."""
from pathlib import Path

import pytest
import yaml

EPISODE = Path(__file__).resolve().parents[2]
SRC = EPISODE / "src"
PART_1A = EPISODE.parent / "01a-plan-environments-solution"
SHARED_SCHEMA = PART_1A / "src" / "schema" / "contosoprocure.schema.json"
SHARED_BRAND = PART_1A / "src" / "brand" / "brand.yaml"


@pytest.fixture(scope="session")
def brand():
    return yaml.safe_load((SRC / "brand" / "brand.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def extras():
    return yaml.safe_load((SRC / "brand" / "app-extras.yaml").read_text(encoding="utf-8"))
