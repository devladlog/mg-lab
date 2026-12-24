"""A small, honest simulator for the part of the Power Automate (Logic Apps) workflow language the Power Platform Live
flows use. Every episode that ships a flow definition keeps its own copy of this file under tests/python/.

It evaluates expressions ('@expr', '@{expr}' interpolation, '?[...]' / '[...]' access, 'body/x' paths), trigger
conditions, and walks actions: runAfter (Succeeded, Failed, Skipped), If, Switch, Scope, Foreach, Compose, Select,
Query (Filter array), Table (Create HTML table), the variable actions, Terminate and connector actions. Connector
actions are answered by handlers that each test registers per operationId, so a test states exactly what Dataverse,
SharePoint, Excel, Forms, Teams, Outlook or Planner would return.

What it proves: the logic of a definition (routing, expressions, what is written where) and that every expression
parses. What it can't prove: that the real connectors accept these parameter names. For that, build or import the
flow in your own environment and read its run history.
"""
from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_EVEN
from typing import Any, Callable

TOKEN = re.compile(r"\s*(?:(?P<num>-?\d+(?:\.\d+)?)|(?P<str>'(?:[^']|'')*')|(?P<id>[A-Za-z_][A-Za-z0-9_]*)|(?P<op>\?|\[|\]|\(|\)|,|\.))")


def tokenize(text: str) -> list[tuple[str, str]]:
    out, pos = [], 0
    while pos < len(text):
        if text[pos:].strip() == "":
            break
        m = TOKEN.match(text, pos)
        if not m:
            raise SyntaxError(f"cannot read expression at {pos}: {text!r}")
        out.append((m.lastgroup, m.group(m.lastgroup)))
        pos = m.end()
    return out


class Parser:
    def __init__(self, text: str):
        self.tokens = tokenize(text)
        self.i = 0

    def peek(self, value: str | None = None):
        if self.i >= len(self.tokens):
            return None
        tok = self.tokens[self.i]
        return tok if value is None or tok[1] == value else None

    def take(self, value: str | None = None):
        tok = self.peek(value)
        if tok is None:
            raise SyntaxError(f"expected {value!r} at token {self.i} in {self.tokens}")
        self.i += 1
        return tok

    def parse(self):
        node = self.expr()
        if self.i != len(self.tokens):
            raise SyntaxError(f"trailing tokens {self.tokens[self.i:]}")
        return node

    def expr(self):
        kind, value = self.take()
        if kind == "num":
            node = ("lit", Decimal(value) if "." in value else int(value))
        elif kind == "str":
            node = ("lit", value[1:-1].replace("''", "'"))
        elif kind == "id" and value in ("true", "false", "null"):
            node = ("lit", {"true": True, "false": False, "null": None}[value])
        elif kind == "id":
            self.take("(")
            args = []
            if not self.peek(")"):
                args.append(self.expr())
                while self.peek(","):
                    self.take(",")
                    args.append(self.expr())
            self.take(")")
            node = ("call", value, args)
        else:
            raise SyntaxError(f"unexpected {value!r}")
        while self.peek("?") or self.peek("[") or self.peek("."):
            safe = bool(self.peek("?"))
            if safe:
                self.take("?")
            if self.peek("."):
                self.take(".")
                node = ("get", node, ("lit", self.take()[1]), safe)
            else:
                self.take("[")
                key = self.expr()
                self.take("]")
                node = ("get", node, key, safe)
        return node


def get_path(obj: Any, key: Any, safe: bool) -> Any:
    if obj is None:
        if safe:
            return None
        raise KeyError(f"null has no {key!r}")
    if isinstance(key, int) and isinstance(obj, list):
        return obj[key] if -len(obj) <= key < len(obj) or not safe else None
    for part in str(key).split("/"):
        if obj is None:
            return None
        if not isinstance(obj, dict):
            raise TypeError(f"cannot read {part!r} from {type(obj).__name__}")
        if part not in obj and not safe:
            raise KeyError(part)
        obj = obj.get(part)
    return obj


def num(v: Any) -> Decimal:
    if isinstance(v, bool) or v is None:
        raise TypeError(f"number expected, got {v!r}")
    return Decimal(str(v))


def equals(a: Any, b: Any) -> bool:
    if isinstance(a, (int, Decimal)) and isinstance(b, (int, Decimal)) and not isinstance(a, bool) and not isinstance(b, bool):
        return Decimal(str(a)) == Decimal(str(b))
    return a == b


def interpolations(value: str) -> list[tuple[int, int, str]]:
    """Every '@{...}' in a string as (start, end, expression), honouring quotes, so 'body/{Link}' inside works."""
    found, i = [], 0
    while True:
        i = value.find("@{", i)
        if i < 0:
            return found
        j, quote = i + 2, False
        while j < len(value):
            ch = value[j]
            if ch == "'":
                quote = not quote
            elif ch == "}" and not quote:
                break
            j += 1
        found.append((i, j + 1, value[i + 2:j]))
        i = j + 1


def text_of(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, (dict, list)):
        return json.dumps(v, separators=(",", ":"))
    return str(v)


def format_number(n: Any, fmt: str, locale: str = "en-US") -> str:
    m = re.fullmatch(r"N(\d)", fmt)
    if not m or locale not in ("en-GB", "en-US"):
        raise ValueError(f"format {fmt} {locale} not modelled")
    q = Decimal(1).scaleb(-int(m.group(1)))
    return f"{num(n).quantize(q, rounding=ROUND_HALF_EVEN):,}"


def parse_time(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def format_datetime(s: str, fmt: str = "o") -> str:
    d = parse_time(s)
    table = {"yyyy-MM-dd": "%Y-%m-%d", "dd/MM/yyyy": "%d/%m/%Y", "yyyy-MM-ddTHH:mm:ssZ": "%Y-%m-%dT%H:%M:%SZ"}
    if fmt == "o":
        return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.0000000Z")
    if fmt not in table:
        raise ValueError(f"date format {fmt} not modelled")
    return d.strftime(table[fmt])


@dataclass
class Context:
    trigger: dict
    parameters: dict = field(default_factory=dict)
    clock: str = "2026-12-09T10:15:00Z"
    outputs: dict = field(default_factory=dict)
    variables: dict = field(default_factory=dict)
    items: dict = field(default_factory=dict)
    current_item: list = field(default_factory=list)

    def call(self, name: str, args: list) -> Any:
        fns: dict[str, Callable[..., Any]] = {
            "triggerOutputs": lambda: {"body": self.trigger, "headers": {}},
            "triggerBody": lambda: self.trigger,
            "outputs": lambda n: self.outputs[n],
            "body": lambda n: (self.outputs[n] or {}).get("body"),
            "items": lambda n: self.items[n],
            "item": lambda: self.current_item[-1],
            "variables": lambda n: self.variables[n],
            "parameters": lambda n: self.parameters[n],
            "string": text_of,
            "int": lambda v: int(num(v)),
            "float": num,
            "add": lambda a, b: num(a) + num(b),
            "sub": lambda a, b: num(a) - num(b),
            "mul": lambda a, b: num(a) * num(b),
            "div": lambda a, b: num(a) / num(b),
            "if": lambda c, a, b: a if c else b,
            "equals": equals,
            "not": lambda a: not a,
            "and": lambda *a: all(a),
            "or": lambda *a: any(a),
            "greater": lambda a, b: num(a) > num(b),
            "greaterOrEquals": lambda a, b: num(a) >= num(b),
            "less": lambda a, b: num(a) < num(b),
            "lessOrEquals": lambda a, b: num(a) <= num(b),
            "contains": lambda c, v: (v in c) if c is not None else False,
            "empty": lambda v: v is None or len(v) == 0,
            "length": lambda v: len(v),
            "coalesce": lambda *a: next((x for x in a if x is not None), None),
            "concat": lambda *a: "".join(text_of(x) for x in a),
            "toLower": lambda s: text_of(s).lower(),
            "toUpper": lambda s: text_of(s).upper(),
            "trim": lambda s: text_of(s).strip(),
            "replace": lambda s, a, b: text_of(s).replace(a, b),
            "split": lambda s, d: text_of(s).split(d),
            "join": lambda xs, d: d.join(text_of(x) for x in xs),
            "first": lambda xs: xs[0] if xs else None,
            "last": lambda xs: xs[-1] if xs else None,
            "createArray": lambda *a: list(a),
            "json": lambda s: json.loads(s),
            "formatNumber": format_number,
            "utcNow": lambda: self.clock,
            "formatDateTime": format_datetime,
            "addDays": lambda s, n, *f: (parse_time(s) + timedelta(days=int(n))).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        if name not in fns:
            raise NameError(f"function {name} is not modelled")
        return fns[name](*args)

    def eval_node(self, node) -> Any:
        if node[0] == "lit":
            return node[1]
        if node[0] == "call":
            return self.call(node[1], [self.eval_node(a) for a in node[2]])
        _, target, key, safe = node
        return get_path(self.eval_node(target), self.eval_node(key), safe)

    def evaluate(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {k: self.evaluate(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self.evaluate(v) for v in value]
        if not isinstance(value, str) or "@" not in value:
            return value
        if value.startswith("@") and not value.startswith("@{") and not value.startswith("@@"):
            return self.eval_node(Parser(value[1:]).parse())
        out, last = [], 0
        for start, end, expr in interpolations(value):
            out += [value[last:start], text_of(self.eval_node(Parser(expr).parse()))]
            last = end
        return "".join(out) + value[last:]

    def condition(self, expr: Any) -> bool:
        if isinstance(expr, str):
            return bool(self.evaluate(expr))
        (op, arg), = expr.items()
        if op == "and":
            return all(self.condition(e) for e in arg)
        if op == "or":
            return any(self.condition(e) for e in arg)
        if op == "not":
            return not self.condition(arg)
        a, b = (self.evaluate(x) for x in arg)
        ops = {"equals": equals, "greater": lambda x, y: num(x) > num(y), "greaterOrEquals": lambda x, y: num(x) >= num(y),
               "less": lambda x, y: num(x) < num(y), "lessOrEquals": lambda x, y: num(x) <= num(y),
               "contains": lambda x, y: y in x if x is not None else False}
        if op not in ops:
            raise NameError(f"condition {op} is not modelled")
        return ops[op](a, b)


def expressions_in(value: Any) -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for v in value.values():
            found += expressions_in(v)
    elif isinstance(value, list):
        for v in value:
            found += expressions_in(v)
    elif isinstance(value, str) and "@" in value:
        if value.startswith("@") and not value.startswith("@{") and not value.startswith("@@"):
            found.append(value[1:])
        found += [e for _, _, e in interpolations(value)]
    return found


def all_actions(actions: dict) -> dict:
    """Every action in a definition, nested ones included, by name."""
    out = {}
    for name, a in actions.items():
        out[name] = a
        for key in ("actions",):
            if key in a:
                out.update(all_actions(a[key]))
        if "else" in a:
            out.update(all_actions(a["else"].get("actions", {})))
        for case in (a.get("cases") or {}).values():
            out.update(all_actions(case.get("actions", {})))
        if "default" in a:
            out.update(all_actions(a["default"].get("actions", {})))
    return out


class Terminated(Exception):
    def __init__(self, status: str, message: str = ""):
        super().__init__(f"{status}: {message}")
        self.status, self.message = status, message


@dataclass
class World:
    """Connector stand-ins: operationId -> handler(params) returning the action's outputs ({'body': ...})."""
    handlers: dict[str, Callable[[dict], Any]] = field(default_factory=dict)
    calls: list[tuple[str, str, dict]] = field(default_factory=list)

    def run(self, action: str, op: str, params: dict) -> Any:
        self.calls.append((action, op, params))
        if op not in self.handlers:
            raise NameError(f"operation {op} is not modelled in this test")
        return self.handlers[op](params)

    def ops(self) -> list[str]:
        return [c[1] for c in self.calls]


def run_actions(actions: dict, ctx: Context, world: World, log: list[str]) -> dict[str, str]:
    status: dict[str, str] = {}
    pending = dict(actions)
    while pending:
        ready = [n for n, a in sorted(pending.items())
                 if all(dep in status for dep in a.get("runAfter", {}))]
        if not ready:
            raise RuntimeError(f"actions that never start: {sorted(pending)}")
        for name in ready:
            a = pending.pop(name)
            allowed = all(status[d] in s for d, s in a.get("runAfter", {}).items())
            if not allowed:
                status[name] = "Skipped"
                continue
            try:
                run_action(name, a, ctx, world, log)
                status[name] = "Succeeded"
            except Terminated:
                raise
            except Exception as e:  # noqa: BLE001 - a failed action is a status in the language
                if not any("Failed" in s for x in pending.values() for s in x.get("runAfter", {}).values()):
                    raise
                ctx.outputs[name] = {"error": str(e)}
                status[name] = "Failed"
    return status


def run_action(name: str, a: dict, ctx: Context, world: World, log: list[str]) -> None:
    t = a["type"]
    log.append(name)
    inp = a.get("inputs")
    if t == "InitializeVariable":
        for v in inp["variables"]:
            ctx.variables[v["name"]] = ctx.evaluate(v.get("value"))
    elif t == "SetVariable":
        ctx.variables[inp["name"]] = ctx.evaluate(inp["value"])
    elif t == "IncrementVariable":
        ctx.variables[inp["name"]] = num(ctx.variables[inp["name"]]) + num(ctx.evaluate(inp.get("value", 1)))
    elif t == "AppendToStringVariable":
        ctx.variables[inp["name"]] += text_of(ctx.evaluate(inp["value"]))
    elif t == "AppendToArrayVariable":
        ctx.variables[inp["name"]].append(ctx.evaluate(inp["value"]))
    elif t == "Compose":
        ctx.outputs[name] = ctx.evaluate(inp)
    elif t == "Select":
        rows = ctx.evaluate(inp["from"])
        out = []
        for r in rows:
            ctx.current_item.append(r)
            out.append(ctx.evaluate(inp["select"]))
            ctx.current_item.pop()
        ctx.outputs[name] = {"body": out}
    elif t == "Query":
        rows = ctx.evaluate(inp["from"])
        out = []
        for r in rows:
            ctx.current_item.append(r)
            if ctx.condition(inp["where"]):
                out.append(r)
            ctx.current_item.pop()
        ctx.outputs[name] = {"body": out}
    elif t == "Table":
        rows = ctx.evaluate(inp["from"])
        cols = inp.get("columns")
        if not cols:
            cols = [{"header": k, "value": f"@item()?['{k}']"} for k in (rows[0].keys() if rows else [])]
        head = "".join(f"<th>{html.escape(c['header'])}</th>" for c in cols)
        body = ""
        for r in rows:
            ctx.current_item.append(r)
            body += "<tr>" + "".join(f"<td>{html.escape(text_of(ctx.evaluate(c['value'])))}</td>" for c in cols) + "</tr>"
            ctx.current_item.pop()
        ctx.outputs[name] = {"body": f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"}
    elif t == "Foreach":
        for item in ctx.evaluate(a["foreach"]):
            ctx.items[name] = item
            run_actions(a["actions"], ctx, world, log)
    elif t == "If":
        branch = a["actions"] if ctx.condition(a["expression"]) else a.get("else", {}).get("actions", {})
        run_actions(branch, ctx, world, log)
    elif t == "Switch":
        value = ctx.evaluate(a["expression"])
        case = next((c for c in a.get("cases", {}).values() if equals(c["case"], value)), None)
        run_actions((case or a.get("default", {})).get("actions", {}), ctx, world, log)
    elif t == "Scope":
        st = run_actions(a["actions"], ctx, world, log)
        if "Failed" in st.values():
            raise RuntimeError(f"scope {name} failed")
    elif t == "Terminate":
        raise Terminated(inp["runStatus"], ctx.evaluate(inp.get("runError", {}).get("message", "")))
    elif t in ("OpenApiConnection", "OpenApiConnectionWebhook"):
        params = ctx.evaluate(inp["parameters"])
        ctx.outputs[name] = world.run(name, inp["host"]["operationId"], params)
    else:
        raise NameError(f"action type {t} is not modelled")


def trigger_conditions_hold(trigger: dict, body: dict, ctx_kwargs: dict | None = None) -> bool:
    """Trigger conditions (Settings > Trigger conditions): every expression must be true, or the run never starts."""
    ctx = Context(trigger=body, **(ctx_kwargs or {}))
    return all(bool(ctx.evaluate(c["expression"])) for c in trigger.get("conditions", []))


def dataverse_filter_holds(expr: str, row: dict) -> bool:
    """The small subset of OData Filter rows the live flows use: 'col eq N' joined by ' and '."""
    for part in expr.split(" and "):
        m = re.fullmatch(r"(\w+) eq (\d+|'[^']*')", part.strip())
        if not m:
            raise ValueError(f"filter {part} not modelled")
        want = m.group(2).strip("'")
        if str(row.get(m.group(1))) != want:
            return False
    return True


def run_flow(definition: dict, trigger_body: dict, world: World, parameters: dict | None = None,
             clock: str = "2026-12-09T10:15:00Z") -> tuple[Context, list[str]]:
    ctx = Context(trigger=dict(trigger_body), parameters=parameters or {}, clock=clock)
    log: list[str] = []
    run_actions(definition["actions"], ctx, world, log)
    return ctx, log


def load(path) -> dict:
    return json.loads(open(path, encoding="utf-8").read())
