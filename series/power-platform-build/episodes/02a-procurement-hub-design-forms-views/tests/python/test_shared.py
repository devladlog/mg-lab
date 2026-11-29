"""Byte-identical copies of the shared schema and brand, like every part of the series."""
import pytest

from conftest import EPISODE, SHARED_BRAND, SHARED_SCHEMA, SRC


@pytest.mark.parametrize("copy,shared", [(SRC / "schema" / "contosoprocure.schema.json", SHARED_SCHEMA),
                                         (SRC / "brand" / "brand.yaml", SHARED_BRAND)])
def test_copies_are_byte_identical_to_the_shared_files(copy, shared):
    assert shared.exists(), shared
    assert copy.read_bytes() == shared.read_bytes(), (
        f"{copy.relative_to(EPISODE)} differs from series/power-platform-build/solution/{shared.parent.name}/{shared.name}: "
        "copy the shared file over it, run src/model-driven/build_hub.py, then fix what the tests report.")
