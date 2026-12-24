#!/usr/bin/env python3
"""skillcheck: check Copilot Studio skill files before you upload them.

  python skillcheck.py <file-or-folder> [...] [--max-description N]

Checks a Markdown skill file (YAML front matter with name and description, then Markdown instructions) or a ZIP
skill package (it must include SKILL.md) against what Microsoft Learn documents for agents powered by the Microsoft
Copilot harness (checked 23 Dec 2026):

- Create a skill (skills-create): the name uses only lowercase letters, numbers and hyphens, and doesn't start or end
  with a hyphen; the description says what the skill does and when it should be activated.
- Add and manage an uploaded skill (skills-add-existing), "Troubleshoot skills that don't load": invalid YAML front
  matter, missing name, missing description, description too long, duplicate skill name, unreadable SKILL.md
  (non-UTF-8; save as UTF-8 without a byte-order mark). A skill that fails these checks is skipped while the rest of
  the agent loads.

Learn gives no maximum length for a description; it says to shorten one that's too long to a single line. So a
multi-line description is a warning, and so is one above --max-description characters (300 by default, our own
threshold, not Microsoft's). Exit code 1 when any file fails. Reads local files only.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

NAME_RULE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", re.S)
DEFAULT_MAX_DESCRIPTION = 300
SKIP = {"readme.md"}


@dataclass
class Result:
    label: str
    name: str | None = None
    description_chars: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def check_text(raw: bytes, label: str, max_description: int) -> Result:
    r = Result(label)
    if raw.startswith(b"\xef\xbb\xbf"):
        r.errors.append("UTF-8 with a byte-order mark: save it as UTF-8 without a BOM")
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        r.errors.append("not UTF-8: Copilot Studio can't read it; save it as UTF-8")
        return r
    m = FRONT.match(text)
    if not m:
        r.errors.append("no YAML front matter: the file must start with a --- block holding name and description")
        return r
    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        first = str(e).splitlines()[0]
        r.errors.append(f"invalid YAML front matter ({first}): quote a value that contains a colon")
        return r
    if not isinstance(meta, dict):
        r.errors.append("invalid YAML front matter: it must be key: value pairs")
        return r
    name = meta.get("name")
    if name is None or not str(name).strip():
        r.errors.append("missing name")
    else:
        r.name = str(name).strip()
        if not NAME_RULE.match(r.name):
            r.errors.append(f"name '{r.name}': use only lowercase letters, numbers and hyphens, "
                            "and don't start or end with a hyphen")
    desc = meta.get("description")
    if desc is None or not str(desc).strip():
        r.errors.append("missing description: the agent decides when to use a skill from its description")
    else:
        d = str(desc).strip()
        r.description_chars = len(d)
        lines = [x for x in d.splitlines() if x.strip()]
        if len(lines) > 1:
            r.warnings.append(f"description spans {len(lines)} lines: keep it to one line")
        if len(d) > max_description:
            r.warnings.append(f"description has {len(d)} characters, over our threshold of {max_description} "
                              "(Learn gives no number, but a skill whose description is too long is skipped)")
    if not m.group(2).strip():
        r.warnings.append("no instructions after the front matter")
    return r


def check_zip(path: Path, max_description: int) -> Result:
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        r = Result(path.name)
        r.errors.append("not a valid ZIP file")
        return r
    with z:
        names = z.namelist()
        skill = [n for n in names if n.rsplit("/", 1)[-1] == "SKILL.md" and n.count("/") <= 1]
        if not skill:
            r = Result(path.name)
            r.errors.append("the package has no SKILL.md")
            return r
        r = check_text(z.read(skill[0]), f"{path.name}:{skill[0]}", max_description)
        others = [n for n in names if not n.endswith("/") and n != skill[0]]
        if others:
            r.notes.append(f"{len(others)} supporting file(s)")
        return r


def collect(paths: list[Path]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        if p.is_dir():
            out += sorted(f for f in p.iterdir() if f.is_file() and f.suffix.lower() in (".md", ".zip")
                          and f.name.lower() not in SKIP)
        elif p.is_file():
            out.append(p)
        else:
            raise SystemExit(f"not found: {p}")
    return out


def run(paths: list[Path], max_description: int = DEFAULT_MAX_DESCRIPTION, out=sys.stdout) -> int:
    files = collect(paths)
    results = []
    for f in files:
        res = check_zip(f, max_description) if f.suffix.lower() == ".zip" else \
            check_text(f.read_bytes(), f.name, max_description)
        results.append(res)
    seen: dict[str, str] = {}
    for res in results:
        if res.name:
            if res.name in seen:
                res.errors.append(f"duplicate skill name '{res.name}' (also in {seen[res.name]})")
            else:
                seen[res.name] = res.label
    failed = warned = 0
    for res in results:
        if res.errors:
            failed += 1
            print(f"FAIL  {res.label}", file=out)
        else:
            extra = f"  name {res.name}, description {res.description_chars} characters"
            print(f"{'WARN' if res.warnings else 'OK  '}  {res.label}{extra}", file=out)
        for e in res.errors:
            print(f"      error:   {e}", file=out)
        for w in res.warnings:
            print(f"      warning: {w}", file=out)
        for n in res.notes:
            print(f"      note:    {n}", file=out)
        warned += bool(res.warnings) and not res.errors
    ok = len(results) - failed - warned
    print(f"{len(results)} skill file(s): {ok} OK, {warned} with warnings, {failed} failed", file=out)
    return 1 if failed else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check Copilot Studio skill files before you upload them.")
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--max-description", type=int, default=DEFAULT_MAX_DESCRIPTION)
    a = ap.parse_args(argv)
    return run(a.paths, a.max_description)


if __name__ == "__main__":
    sys.exit(main())
