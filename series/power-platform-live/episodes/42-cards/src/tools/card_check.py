"""PPL-42 card_check: an offline check of an Adaptive Card JSON file before it goes into a Power Automate flow.

Cards for Power Apps are retired (29 Aug 2025); the replacement in this episode is an Adaptive Card that a cloud flow
posts to Microsoft Teams with the Teams connector. This checker reads the card's JSON file and reports what Microsoft
Learn documents as breaking or risky for that path:

  AC001 FAIL  the file isn't valid JSON (curly quotes are the usual cause) or isn't an AdaptiveCard
  AC002 FAIL  templating syntax "${...}": Power Automate doesn't support Adaptive Card templating
  AC003 FAIL  the card is over the Teams connector's message size limit (about 28 KB); WARN from 20 KB
  AC004 FAIL  schema version above 1.6; WARN for 1.6 (Learn lists 1.5 for Teams on most pages: target 1.5)
  AC005 FAIL  two inputs with the same id, or an input without an id (the flow reads responses by input id)
  AC006 FAIL  --mode post (Post card in a chat or channel): Action.Submit or Action.Execute buttons fail there; only
              Action.OpenUrl works on a card that doesn't wait for a response
  AC007 FAIL  --mode wait (Post adaptive card and wait for a response): no Action.Submit to send the response
  AC008 FAIL  an image that isn't an https URL (inline image data isn't supported; use a URL)
  AC009 WARN  an input without a label, or isRequired without an errorMessage
  AC010 WARN  Teams platform limits: isEnabled on Action.Submit, positive/destructive action styles, more than six
              actions, a ColumnSet with more than three columns
  AC011 WARN  Action.Execute in --mode wait: the wait actions are documented with Action.Submit (Universal Actions
              need a bot that handles them)
  AC012 INFO  placeholders (UPPER_CASE_WITH_UNDERSCORES values) to replace with dynamic content in the flow

It never connects to anything. Exit code: 1 if any FAIL, else 0.

Usage:
  python card_check.py <card.json> [--mode wait|post] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SIZE_FAIL = 28_000          # Teams connector: message size limit is approximately 28 KB
SIZE_WARN = 20_000
TARGET_VERSION = (1, 5)
MAX_VERSION = (1, 6)
PLACEHOLDER = re.compile(r"\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b")
CURLY = "\u201c\u201d\u2018\u2019"
ACTION_TYPES = {"Action.Submit", "Action.OpenUrl", "Action.ShowCard", "Action.ToggleVisibility", "Action.Execute"}


@dataclass
class Finding:
    rule: str
    level: str
    where: str
    message: str


def _version(v) -> tuple[int, int] | None:
    m = re.fullmatch(r"\s*(\d+)\.(\d+)\s*", str(v or ""))
    return (int(m.group(1)), int(m.group(2))) if m else None


def walk(node, path="body"):
    """Yield (path, element) for every element and action in a card body, nested containers included."""
    if isinstance(node, list):
        for i, item in enumerate(node):
            yield from walk(item, f"{path}[{i}]")
        return
    if not isinstance(node, dict):
        return
    if "type" in node:
        yield path, node
    for key in ("items", "columns", "actions", "facts", "images"):
        if isinstance(node.get(key), list):
            yield from walk(node[key], f"{path}.{key}")
    if isinstance(node.get("card"), dict):  # Action.ShowCard
        yield from walk(node["card"].get("body", []), f"{path}.card.body")
        yield from walk(node["card"].get("actions", []), f"{path}.card.actions")
    if isinstance(node.get("selectAction"), dict):
        yield from walk([node["selectAction"]], f"{path}.selectAction")


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for x in node:
            yield from strings(x)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k not in ("type", "id", "$schema", "version", "style", "size", "weight", "spacing"):
                yield from strings(v)


def check_text(text: str, mode: str = "wait") -> tuple[dict, list[Finding]]:
    f: list[Finding] = []
    info = {"version": None, "bytes": len(text.encode("utf-8")), "inputs": 0, "actions": 0, "mode": mode}
    try:
        card = json.loads(text)
    except json.JSONDecodeError as e:
        hint = " (curly quotes found: use straight double quotes)" if any(c in text for c in CURLY) else ""
        f.append(Finding("AC001", "FAIL", f"line {e.lineno}, column {e.colno}", f"not valid JSON: {e.msg}{hint}"))
        return info, f
    if not isinstance(card, dict) or card.get("type") != "AdaptiveCard":
        f.append(Finding("AC001", "FAIL", "type", "the root object must have \"type\": \"AdaptiveCard\""))
        return info, f
    info["version"] = card.get("version")

    if "${" in text:
        where = next((p for p, el in walk(card.get("body", [])) if "${" in json.dumps(el)), "card")
        f.append(Finding("AC002", "FAIL", where, "templating '${...}' isn't supported by Power Automate; insert dynamic content instead"))

    if info["bytes"] > SIZE_FAIL:
        f.append(Finding("AC003", "FAIL", "file", f"{info['bytes']:,} bytes: over the Teams message limit (about 28 KB)"))
    elif info["bytes"] > SIZE_WARN:
        f.append(Finding("AC003", "WARN", "file", f"{info['bytes']:,} bytes: close to the Teams message limit (about 28 KB)"))

    v = _version(card.get("version"))
    if v is None:
        f.append(Finding("AC004", "FAIL", "version", "missing or unreadable version"))
    elif v > MAX_VERSION:
        f.append(Finding("AC004", "FAIL", "version", f"version {card['version']}: newer than Teams renders; target 1.5"))
    elif v > TARGET_VERSION:
        f.append(Finding("AC004", "WARN", "version", f"version {card['version']}: Learn lists 1.5 for Teams on most pages; target 1.5"))

    elements = list(walk(card.get("body", []))) + list(walk(card.get("actions", []), "actions"))
    seen: dict[str, str] = {}
    submits = executes = 0
    for path, el in elements:
        t = str(el.get("type", ""))
        if t.startswith("Input."):
            info["inputs"] += 1
            iid = el.get("id")
            if not iid:
                f.append(Finding("AC005", "FAIL", path, f"{t} has no id: the flow can't read its value"))
            elif iid in seen:
                f.append(Finding("AC005", "FAIL", path, f"duplicate input id '{iid}' (first at {seen[iid]})"))
            else:
                seen[iid] = path
            if not el.get("label"):
                f.append(Finding("AC009", "WARN", path, f"{t} '{iid or '?'}' has no label"))
            if el.get("isRequired") and not el.get("errorMessage"):
                f.append(Finding("AC009", "WARN", path, f"{t} '{iid or '?'}' is required but has no errorMessage"))
        elif t == "Image":
            url = str(el.get("url", ""))
            if not url.lower().startswith("https://"):
                f.append(Finding("AC008", "FAIL", path, "image url must be an https URL (no http, no inline data)"))
        elif t in ACTION_TYPES:
            info["actions"] += 1 if path.startswith("actions") and path.count("[") == 1 else 0
            if t == "Action.Submit":
                submits += 1
                if "isEnabled" in el:
                    f.append(Finding("AC010", "WARN", path, "isEnabled on Action.Submit isn't supported in Teams"))
            if t == "Action.Execute":
                executes += 1
                if mode == "wait":
                    f.append(Finding("AC011", "WARN", path, "Action.Execute: the wait action is documented with Action.Submit"))
            if el.get("style") in ("positive", "destructive"):
                f.append(Finding("AC010", "WARN", path, f"action style '{el['style']}' isn't supported on the Teams platform"))
            if mode == "post" and t in ("Action.Submit", "Action.Execute"):
                f.append(Finding("AC006", "FAIL", path, f"{t} on a card that doesn't wait for a response: only Action.OpenUrl works"))
        elif t == "ColumnSet" and len(el.get("columns") or []) > 3:
            f.append(Finding("AC010", "WARN", path, "ColumnSet with more than three columns (Teams best practice: three)"))
    if info["actions"] > 6:
        f.append(Finding("AC010", "WARN", "actions", f"{info['actions']} actions: Teams cards take up to six"))
    if mode == "wait" and submits == 0:
        f.append(Finding("AC007", "FAIL", "actions", "no Action.Submit: the wait action has nothing to send the response"))

    holders = sorted({m for s in strings(card.get("body", [])) for m in PLACEHOLDER.findall(s)})
    if holders:
        f.append(Finding("AC012", "INFO", "body", "replace with dynamic content in the flow: " + ", ".join(holders)))
    return info, f


def check_file(path: Path, mode: str = "wait"):
    return check_text(path.read_text(encoding="utf-8"), mode)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Offline check of an Adaptive Card for a Power Automate flow to Teams")
    ap.add_argument("card", type=Path)
    ap.add_argument("--mode", choices=["wait", "post"], default="wait",
                    help="wait: Post adaptive card and wait for a response; post: Post card in a chat or channel")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    info, findings = check_file(a.card, a.mode)
    if a.json:
        print(json.dumps({"card": a.card.name, **info, "findings": [asdict(x) for x in findings]}, indent=1))
    else:
        pl = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
        print(f"{a.card.name}: AdaptiveCard {info['version']}, {info['bytes']:,} bytes, {pl(info['inputs'], 'input')}, "
              f"{pl(info['actions'], 'action')} (mode {info['mode']})")
        order = {"FAIL": 0, "WARN": 1, "INFO": 2}
        for x in sorted(findings, key=lambda x: (order[x.level], x.rule)):
            print(f"  {x.rule} {x.level:<4} {x.where}: {x.message}")
        n = {lv: sum(1 for x in findings if x.level == lv) for lv in ("FAIL", "WARN")}
        print(f"{n['FAIL']} FAIL, {n['WARN']} WARN")
    return 1 if any(x.level == "FAIL" for x in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
