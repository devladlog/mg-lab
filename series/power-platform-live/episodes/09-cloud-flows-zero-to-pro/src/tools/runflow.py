#!/usr/bin/env python3
"""Runs a cloud flow definition offline, the way the run history shows it: every action with its output.

  python3 runflow.py <flow.json> <trigger input file> [action ...]

The trigger input file becomes the manual trigger's text input. Connector actions aren't called (none of the manual
flows of this episode use one). Uses the shared simulator plus flowsim09 (see that file for what's modelled).
"""
from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flowsim09  # noqa: E402


def show(v) -> str:
    if isinstance(v, dict) and set(v) == {"body"}:
        v = v["body"]
    if isinstance(v, str):
        return v
    if isinstance(v, Decimal):
        return str(int(v)) if v == v.to_integral_value() else str(v)
    return json.dumps(v, default=lambda d: (int(d) if d == d.to_integral_value() else float(d)) if isinstance(d, Decimal) else str(d),
                      ensure_ascii=False)


def main(argv: list[str]) -> int:
    flow = json.loads(Path(argv[0]).read_text(encoding="utf-8"))["properties"]["definition"]
    text = Path(argv[1]).read_text(encoding="utf-8")
    only = set(argv[2:])
    ctx, log, status = flowsim09.run_flow(flow, {"text": text})
    for name in log:
        if only and name not in only:
            continue
        out = ctx.outputs.get(name)
        line = show(out) if out is not None else "(no output)"
        print(f"{status.get(name, 'Succeeded'):<9} {name}")
        for part in line.splitlines() or [""]:
            print(f"          {part[:96]}")
    print(f"{len(log)} actions ran (each one counts as a Power Platform request)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
