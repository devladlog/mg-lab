"""Paths for this episode's tests (run from the episode folder: python -m pytest tests/python). Offline: the scripts
get an in-memory fake of the Web API, never a token."""
import sys
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[2]
SRC = EPISODE / "src"
sys.path.insert(0, str(SRC / "scripts"))
