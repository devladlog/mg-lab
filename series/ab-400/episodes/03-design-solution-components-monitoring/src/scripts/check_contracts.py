#!/usr/bin/env python3
"""Checks the Contoso Budget Guard component contracts (AB-400 Exam Prep #3, fictional design documents).

Every component states its inputs, outputs, errors, identity and telemetry before anyone writes code: the
prerequisite of Microsoft Learn's module "Design extensible Microsoft Power Platform solution components".

  python src/scripts/check_contracts.py            # table of every contract; open items are listed, exit 0
  python src/scripts/check_contracts.py --strict   # exit 1 while any contract still has an open (TBD) item

Exit 2 if a contract is malformed (a section missing, or an entry without its required keys). No network, no sign-in.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CONTRACTS = HERE.parent / "design" / "contracts"
SECTIONS = ("inputs", "outputs", "errors", "identity", "telemetry")
LIST_KEYS = {"inputs": ("name", "type"), "outputs": ("name", "type"), "errors": ("when", "surface")}
MAP_KEYS = {"identity": ("runs_as", "callers"), "telemetry": ("what", "where")}
HEADER = ("component", "kind", "built_in", "purpose")


def is_open(value) -> bool:
    return isinstance(value, str) and value.strip().upper().startswith("TBD")


def check(doc: dict) -> tuple[list[str], list[str]]:
    """Returns (malformed problems, open items) for one contract."""
    bad, open_items = [], []
    for key in HEADER:
        if not str(doc.get(key, "")).strip():
            bad.append(f"{key} missing")
    for section, keys in LIST_KEYS.items():
        entries = doc.get(section)
        if not isinstance(entries, list) or not entries:
            bad.append(f"{section}: needs at least one entry")
            continue
        for i, entry in enumerate(entries, start=1):
            if not isinstance(entry, dict):
                bad.append(f"{section} #{i}: not a mapping")
                continue
            for k in keys:
                if k not in entry or entry[k] in (None, ""):
                    bad.append(f"{section} #{i}: {k} missing")
                elif is_open(entry[k]):
                    open_items.append(f"{section}.{k}")
    for section, keys in MAP_KEYS.items():
        value = doc.get(section)
        if not isinstance(value, dict):
            bad.append(f"{section}: needs {', '.join(keys)}")
            continue
        for k in keys:
            if k not in value or value[k] in (None, ""):
                bad.append(f"{section}: {k} missing")
            elif is_open(value[k]):
                open_items.append(f"{section}.{k}")
    return bad, open_items


def load_all(folder: Path = CONTRACTS) -> list[tuple[str, dict]]:
    docs = []
    for path in sorted(folder.glob("*.yaml")):
        docs.append((path.stem, yaml.safe_load(path.read_text(encoding="utf-8")) or {}))
    return docs


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    docs = load_all()
    print(f"{'contract':<26} {'kind':<44} {'built in':<19} status")
    malformed = opened = 0
    for name, doc in docs:
        bad, open_items = check(doc)
        status = "OK"
        if bad:
            status = "MALFORMED: " + "; ".join(bad)
            malformed += 1
        elif open_items:
            status = "OPEN: " + ", ".join(open_items)
            opened += 1
        print(f"{name:<26} {str(doc.get('kind', ''))[:43]:<44} {str(doc.get('built_in', '')):<19} {status}")
    complete = len(docs) - malformed - opened
    print(f"{len(docs)} contracts: {complete} complete, {opened} open, {malformed} malformed")
    if malformed:
        return 2
    return 1 if strict and opened else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
