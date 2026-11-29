"""The shared builder and the shared tests are byte-identical in every episode folder of this family (MSL-44, 45, 46, 64,
65, 66) that exists (reads the sibling folders, never writes them). Byte-identical in MSL-44, 45, 46, 64, 65 and 66."""
from conftest import EPISODE, LIVE

FAMILY = {"44", "45", "46", "64", "65", "66"}
SHARED = ["src/lab/build_record.py", "tests/python/conftest.py", "tests/python/test_runtime.py",
          "tests/python/test_script.py", "tests/python/test_record_social.py", "tests/python/test_shared_copies.py"]


def test_shared_files_are_identical():
    assert EPISODE.name[:2] in FAMILY
    siblings = [d for d in (LIVE / "episodes").iterdir() if d.is_dir() and d.name[:2] in FAMILY and d != EPISODE]
    for rel in SHARED:
        mine = (EPISODE / rel).read_bytes()
        for d in siblings:
            other = d / rel
            if other.exists():
                assert other.read_bytes() == mine, f"{rel} differs in {d.name}"
