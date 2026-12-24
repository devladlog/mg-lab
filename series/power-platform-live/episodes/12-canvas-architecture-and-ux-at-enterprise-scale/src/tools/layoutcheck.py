#!/usr/bin/env python3
"""Check a canvas app's Power Apps YAML (pa.yaml) against the layout rules of PPL-12, offline.

  python3 src/tools/layoutcheck.py lint  src/app/Src                 # rules below; exit 1 on any finding
  python3 src/tools/layoutcheck.py at    src/app/Src 390 820 1180 1920   # what each screen shows at these widths
  python3 src/tools/layoutcheck.py paste src/app/Src/HomeScreen.pa.yaml conHeader   # paste-ready YAML for Studio

Rules (Microsoft Learn: responsive layouts, auto-layout containers, gallery guidance, accessibility):
  R1 no X or Y on a direct child of an auto-layout container (the container positions it)
  R2 each screen's root control fills the screen: X 0, Y 0, Width Parent.Width, Height Parent.Height
  R3 controls in a gallery template size from Parent.TemplateWidth / TemplateHeight, never Parent.Width / Height
  R4 galleries nest at most two levels
  R5 every button has an AccessibleLabel
  R6 a size condition names its own screen (HomeScreen.Size inside HomeScreen)
  R7 gallery Items use no function Dataverse can't delegate (Search, FirstN, LastN, Len, Trim, CountIf, Text of a column)
Screen size (Learn): the screen's Size compares its Width with App.SizeBreakpoints; [600, 900, 1200] gives
Small up to 600, Medium up to 900, Large up to 1200, ExtraLarge above (the exact boundary is checked in the lab).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

NON_DELEGABLE = ["Search(", "FirstN(", "LastN(", "Len(", "Trim(", "CountIf(", "Text(ThisRecord"]
SIZES = {"Small": 1, "Medium": 2, "Large": 3, "ExtraLarge": 4}


def load_app(folder: Path) -> tuple[dict, dict]:
    app, screens = {}, {}
    for p in sorted(folder.glob("*.pa.yaml")):
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        if "App" in doc:
            app = doc["App"]
        screens.update(doc.get("Screens", {}))
    return app, screens


def children(node: dict):
    for entry in node.get("Children", []) or []:
        (name, ctrl), = entry.items()
        yield name, ctrl


def walk(node: dict, parent: dict | None = None, depth: int = 0, gallery_depth: int = 0, in_template: bool = False):
    for name, ctrl in children(node):
        yield name, ctrl, parent if parent is not None else node, depth, gallery_depth, in_template
        is_gallery = ctrl.get("Control") == "Gallery"
        yield from walk(ctrl, ctrl, depth + 1, gallery_depth + is_gallery, in_template or is_gallery)


def props(ctrl: dict) -> dict:
    return {k: str(v) for k, v in (ctrl.get("Properties") or {}).items()}


def breakpoints(app: dict) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", str(app["Properties"]["SizeBreakpoints"]))]


def lint(folder: Path) -> list[str]:
    app, screens = load_app(folder)
    found = []
    if not app.get("Properties", {}).get("SizeBreakpoints") or not app.get("Properties", {}).get("Formulas"):
        found.append("App: SizeBreakpoints and Formulas expected")
    for sname, screen in screens.items():
        roots = list(children(screen))
        for rname, root in roots:
            p = props(root)
            want = {"X": "=0", "Y": "=0", "Width": "=Parent.Width", "Height": "=Parent.Height"}
            if any(p.get(k) != v for k, v in want.items()):
                found.append(f"R2 {sname}.{rname}: the root control must fill the screen")
        for name, ctrl, parent, depth, gdepth, in_template in walk(screen):
            p = props(ctrl)
            if parent.get("Variant") == "AutoLayout" and ({"X", "Y"} & set(p)):
                found.append(f"R1 {sname}.{name}: X/Y inside an auto-layout container")
            if in_template and any("Parent.Width" in v or "Parent.Height" in v for k, v in p.items() if k in ("Width", "Height", "X", "Y")):
                found.append(f"R3 {sname}.{name}: size from Parent.TemplateWidth/TemplateHeight in a gallery template")
            if ctrl.get("Control") == "Gallery" and gdepth + 1 > 2:
                found.append(f"R4 {sname}.{name}: more than two levels of galleries")
            if str(ctrl.get("Control", "")).startswith("ModernButton") and "AccessibleLabel" not in p:
                found.append(f"R5 {sname}.{name}: button without AccessibleLabel")
            for k, v in p.items():
                for other in re.findall(r"(\w+)\.Size\b", v):
                    if other in screens and other != sname:
                        found.append(f"R6 {sname}.{name}.{k}: size condition names {other}")
            if ctrl.get("Control") == "Gallery":
                items = p.get("Items", "")
                for fn in NON_DELEGABLE:
                    if fn in items:
                        found.append(f"R7 {sname}.{name}: {fn.rstrip('(')} in Items is not delegated to Dataverse")
    return found


def size_for(width: int, points: list[int]) -> int:
    return 1 + sum(1 for b in points if width > b)


def condition_holds(expr: str, size: int, flags: dict) -> bool:
    expr = expr.lstrip("=").strip()
    for var, val in flags.items():
        expr = re.sub(rf"\b{var}\b", "True" if val else "False", expr)
    expr = re.sub(r"\w+\.Size", str(size), expr)
    expr = re.sub(r"ScreenSize\.(\w+)", lambda m: str(SIZES[m.group(1)]), expr)
    expr = expr.replace("||", " or ").replace("&&", " and ").replace("!", " not ")
    if not re.fullmatch(r"[\d\s<>=a-zA-Z()]+", expr):
        raise ValueError(f"condition not modelled: {expr}")
    return bool(eval(expr, {"__builtins__": {}}, {"True": True, "False": False}))  # noqa: S307 - digits and operators only


def at(folder: Path, widths: list[int]) -> list[str]:
    app, screens = load_app(folder)
    points = breakpoints(app)
    names = {v: k for k, v in SIZES.items()}
    out = [f"SizeBreakpoints {points}"]
    for w in widths:
        size = size_for(w, points)
        shown, hidden, direction = [], [], []
        for sname, screen in screens.items():
            for name, ctrl, *_ in walk(screen):
                p = props(ctrl)
                if "Size" in p.get("Visible", ""):
                    (shown if condition_holds(p["Visible"], size, {"showMenu": False}) else hidden).append(name)
                d = p.get("LayoutDirection", "")
                if d.startswith("=If("):
                    cond = d[4:].split(",")[0]
                    direction.append(f"{name} {'horizontal' if condition_holds(cond, size, {}) else 'vertical'}")
        out.append(f"{w:>5} px  {names[size]:<10} shown: {', '.join(shown) or '-'}; hidden: {', '.join(hidden) or '-'}; "
                   + "; ".join(direction))
    return out


def paste(file: Path, control: str) -> str:
    """Studio's paste accepts version-less modern control names (lesson of build-along part 3B)."""
    doc = yaml.safe_load(file.read_text(encoding="utf-8"))
    for screen in doc.get("Screens", {}).values():
        for name, ctrl, *_ in walk(screen):
            if name == control:
                text = yaml.safe_dump([{name: ctrl}], sort_keys=False, allow_unicode=True, width=200)
                return re.sub(r"(Control: \w+)@[\d.]+", r"\1", text)
    raise SystemExit(f"{control} not found in {file.name}")


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    cmd, target, *rest = argv
    if cmd == "lint":
        found = lint(Path(target))
        _, screens = load_app(Path(target))
        count = sum(1 for s in screens.values() for _ in walk(s))
        for f in found:
            print("FINDING", f)
        print(f"{len(screens)} screens, {count} controls, {len(found)} findings")
        return 1 if found else 0
    if cmd == "at":
        print("\n".join(at(Path(target), [int(x) for x in rest])))
        return 0
    if cmd == "paste":
        print(paste(Path(target), rest[0]), end="")
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
