"""Shared paths for part 3B's Python tests. Offline: nothing signs in."""
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[2]
SERIES = EPISODE.parents[2]          # series/
SRC = EPISODE / "src"
