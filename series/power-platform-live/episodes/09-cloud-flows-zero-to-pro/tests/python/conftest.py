"""Paths for the PPL-09 tests. Everything is offline: no connector, no tenant."""
import sys
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[2]
SRC = EPISODE / "src"
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(SRC / "tools"))
