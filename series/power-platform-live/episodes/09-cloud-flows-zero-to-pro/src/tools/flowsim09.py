"""PPL-09 extensions to the flow simulator in tests/python/flowsim.py.

Adds what the zero-to-pro episode uses and the shared file doesn't model yet:
- expression functions substring, indexOf, startsWith, endsWith, take, skip, union, intersection, xml and xpath (the
  XPath subset of the episode: /a/b/text(), string(...), sum(...), count(...) and /a/@attribute)
- data operations Join, Parse JSON (with the schema's required properties and types checked) and Create CSV table
  (Table with format CSV); Create HTML table stays the shared implementation
Run order, conditions, loops, variables, Select and Filter array are the shared simulator's.
"""
from __future__ import annotations

import csv
import io
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parents[1] / "tests" / "python"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import flowsim  # noqa: E402
from flowsim import Context, World, text_of  # noqa: E402


class XmlDoc(str):
    """What xml() returns: the XML text, parsed on demand by xpath()."""


def xpath(doc, expr: str):
    root = ET.fromstring(str(doc).encode("utf-8"))

    def nodes(path: str):
        parts = path.strip("/").split("/")
        if parts[0] != root.tag:
            return []
        rel = "/".join(parts[1:])
        return [root] if not rel else root.findall(rel)

    for fn in ("string", "sum", "count"):
        if expr.startswith(fn + "(") and expr.endswith(")"):
            inner = expr[len(fn) + 1:-1]
            if fn == "string":
                if "/@" in inner:
                    path, attr = inner.rsplit("/@", 1)
                    found = nodes(path)
                    return found[0].get(attr, "") if found else ""
                found = nodes(inner)
                return (found[0].text or "") if found else ""
            found = nodes(inner)
            return len(found) if fn == "count" else sum(Decimal(n.text) for n in found)
    if expr.endswith("/text()"):
        return [n.text for n in nodes(expr[:-len("/text()")])]
    return [ET.tostring(n, encoding="unicode") for n in nodes(expr)]


EXTRA = {
    "substring": lambda s, start, length=None: text_of(s)[int(start):] if length is None else text_of(s)[int(start):int(start) + int(length)],
    "indexOf": lambda s, t: text_of(s).lower().find(text_of(t).lower()),
    "startsWith": lambda s, t: text_of(s).lower().startswith(text_of(t).lower()),
    "endsWith": lambda s, t: text_of(s).lower().endswith(text_of(t).lower()),
    "take": lambda xs, n: xs[:int(n)],
    "skip": lambda xs, n: xs[int(n):],
    "union": lambda *xs: list(dict.fromkeys(x for arr in xs for x in arr)),
    "intersection": lambda a, *rest: [x for x in dict.fromkeys(a) if all(x in r for r in rest)],
    "xml": lambda s: XmlDoc(s),
    "xpath": xpath,
}


class Ctx09(Context):
    def call(self, name, args):
        if name in EXTRA:
            return EXTRA[name](*args)
        return super().call(name, args)


class SchemaError(Exception):
    pass


def check_schema(value, schema, where="body"):
    """The part of JSON schema Parse JSON enforces at run time in these flows: type and required properties."""
    types = schema.get("type")
    allowed = types if isinstance(types, list) else [types] if types else []
    names = {"string": str, "number": (int, float, Decimal), "integer": int, "boolean": bool, "array": list,
             "object": dict, "null": type(None)}
    if allowed and not any(isinstance(value, names[t]) and not (t in ("number", "integer") and isinstance(value, bool))
                           for t in allowed):
        raise SchemaError(f"Invalid type. Expected {' or '.join(allowed)} at {where}, got {type(value).__name__}")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                raise SchemaError(f"Required properties are missing from object: {req} at {where}")
        for k, sub in schema.get("properties", {}).items():
            if k in value:
                check_schema(value[k], sub, f"{where}.{k}")
    if isinstance(value, list) and "items" in schema:
        for i, v in enumerate(value):
            check_schema(v, schema["items"], f"{where}[{i}]")


_shared_run_action = flowsim.run_action


def run_action(name, a, ctx, world, log):
    t = a["type"]
    if t == "Join":
        log.append(name)
        inp = a["inputs"]
        ctx.outputs[name] = {"body": inp["joinWith"].join(text_of(x) for x in ctx.evaluate(inp["from"]))}
    elif t == "ParseJson":
        log.append(name)
        content = ctx.evaluate(a["inputs"]["content"])
        check_schema(content, a["inputs"]["schema"])
        ctx.outputs[name] = {"body": content}
    elif t == "Table" and a["inputs"].get("format") == "CSV":
        log.append(name)
        rows = ctx.evaluate(a["inputs"]["from"])
        buf = io.StringIO()
        if rows:
            w = csv.writer(buf, lineterminator="\r\n")
            w.writerow(rows[0].keys())
            for r in rows:
                w.writerow(text_of(v) for v in r.values())
        ctx.outputs[name] = {"body": buf.getvalue()}
    else:
        _shared_run_action(name, a, ctx, world, log)


flowsim.run_action = run_action          # run_actions (shared) looks the function up at call time


def run_flow(definition: dict, trigger_body: dict, world: World | None = None, clock: str = "2026-12-09T10:15:00Z"):
    ctx = Ctx09(trigger=dict(trigger_body), clock=clock)
    log: list[str] = []
    status = flowsim.run_actions(definition["actions"], ctx, world or World(), log)
    return ctx, log, status
