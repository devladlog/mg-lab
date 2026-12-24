"""Paths for this episode's test (run from the episode folder: python -m pytest tests/python). It builds and tests a
copy of src/ in a temporary folder, so bin/ and obj/ stay out of the repo."""
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[2]
SRC = EPISODE / "src"
