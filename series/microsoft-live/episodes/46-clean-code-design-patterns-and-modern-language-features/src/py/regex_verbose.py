"""Order references with re.VERBOSE and named groups; then the catastrophic pattern and the atomic-group fix."""
from __future__ import annotations

import re
import sys
import time

ORDER_REF = re.compile(
    r"""
    ^(?P<prefix>CNT|FAB)    # company code
    -(?P<year>20\d{2})      # four-digit year
    -(?P<number>\d{6})$     # six-digit number
    """,
    re.VERBOSE,
)

EVIL = r"^(\w+\s?)*$"
ATOMIC = r"^(?>\w+\s?)*$"          # Python 3.11 and later: an atomic group never gives characters back


def parse(text: str) -> dict[str, str] | None:
    m = ORDER_REF.match(text)
    return m.groupdict() if m else None


def timed(pattern: str, length: int) -> str:
    text = "7" * length + "!"
    start = time.perf_counter()
    found = re.match(pattern, text) is not None
    return f"{pattern:<15} {length} chars: match={found} in {(time.perf_counter() - start) * 1000:.0f} ms"


if __name__ == "__main__":
    if sys.argv[1:] == ["redos"]:
        for n in (18, 20, 22):
            print(timed(EVIL, n))
        print(timed(ATOMIC, 10_000))
    else:
        for t in ("CNT-2026-000123", "FAB-2025-004711", "CNT-26-000123"):
            print(f"{t:<16} {parse(t)}")
