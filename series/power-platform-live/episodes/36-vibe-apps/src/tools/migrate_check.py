"""PPL-36 / PPL-41 migrate_check: offline checks before you move an app off Power Apps Vibe or App Builder.

Both products retire on 31 Dec 2026 (Microsoft Learn's migration pages). For the manual path you download the app's
source as a .zip and attach it to a migration prompt in Copilot Studio (App tile) or Copilot Cowork (/app). This tool
checks the two things you prepare, against the points Learn's migration guidance makes. It never connects anywhere
and never prints an environment id.

  source <folder-or-.zip> [--source vibe|app-builder]
    VM101 FAIL  power.config.json points at a default environment (environmentId "Default-..."): rebuilt apps can't
                connect to Dataverse tables in the default environment
    VM102 WARN  generated folders left in (node_modules/, dist/): remove them before you zip
    VM103 INFO  connectionReferences / databaseReferences present: keep a copy if you convert to a code app instead
    VM104 WARN  images on the Vibe CDN hosts: allowlist them in the code apps CSP if you convert to a code app
    VM105 FAIL  over 10 MB: Copilot Studio takes attachments of 10 MB or less
    VM106 FAIL  (vibe) no apps/<app name>/power.config.json found

  prompt <file.txt> [--target copilot-studio|cowork] [--source vibe|app-builder]
    VM201 FAIL  doesn't say you're migrating your own app ("I'm migrating my app", "I built this app")
    VM202 FAIL  asks for a new design ("similar to", "inspired by")
    VM203 FAIL  no data instruction (existing Dataverse tables in an environment, existing SharePoint lists on a
                site, or no data source)
    VM204 FAIL  Dataverse instruction without an environment id, or with a default environment ("Default-...")
    VM205 WARN  Dataverse table names that aren't logical names (spaces or capitals)
    VM206 FAIL  doesn't ask for a rebuild from the exact attached source
    VM207 FAIL  --target cowork without the /app prefix (WARN: /app with --target copilot-studio)
    VM208 WARN  the data instruction doesn't rule out new tables or lists and sample data
    VM209 FAIL  placeholders left in angle brackets
    VM210 WARN  (app-builder) a Dataverse instruction: App Builder apps keep their data in SharePoint lists

  build <spec.json> [--site-host-env VAR] [--prompt-only]
                      writes a migration prompt in this repo's own words from a small spec, then checks it.
                      On a console the paragraphs wrap at word boundaries to the window width; sent to a file,
                      or with --prompt-only, each paragraph stays on one line.
                      --site-host-env swaps the placeholder SharePoint host for the value of an environment variable,
                      and --prompt-only prints the prompt alone (pipe it to Set-Clipboard; nothing reaches the screen)

Exit code: 1 if any FAIL, else 0.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import textwrap
import zipfile
from dataclasses import dataclass
from pathlib import Path

ATTACH_LIMIT = 10 * 1024 * 1024
VIBE_CDN = ("res-dev.cdn.officeppe.net", "res-sdf.cdn.office.net", "cdn.hubblecontent.osi.office.net")
GENERATED = ("node_modules", "dist")
TEXT_EXT = {".ts", ".tsx", ".js", ".jsx", ".json", ".css", ".html", ".md", ".txt"}


@dataclass
class Finding:
    rule: str
    level: str
    where: str
    message: str


# ---------------------------------------------------------------- source
def _entries(path: Path):
    """(relative posix path, size, read_text callable) for every file in a folder or a .zip."""
    if path.is_file() and path.suffix.lower() == ".zip":
        z = zipfile.ZipFile(path)
        for i in z.infolist():
            if not i.is_dir():
                yield i.filename, i.file_size, (lambda n=i.filename: z.read(n).decode("utf-8", "replace"))
        return
    for p in sorted(path.rglob("*")):
        if p.is_file():
            yield p.relative_to(path).as_posix(), p.stat().st_size, (lambda p=p: p.read_text("utf-8", "replace"))


def check_source(path: Path, source: str = "vibe"):
    files = list(_entries(path))
    size = path.stat().st_size if path.is_file() else sum(s for _, s, _ in files)
    info = {"name": path.name, "files": len(files), "bytes": size, "zip": path.is_file(), "app": None}
    f: list[Finding] = []
    if size > ATTACH_LIMIT:
        f.append(Finding("VM105", "FAIL", "size", f"{size / 1048576:.1f} MB: Copilot Studio takes attachments of 10 MB or less"))
    for g in GENERATED:
        if any(f"/{g}/" in f"/{name}" for name, _, _ in files):
            f.append(Finding("VM102", "WARN", f"{g}/", "generated folder left in: remove it before you zip the source"))
    configs = [(n, r) for n, _, r in files if re.fullmatch(r"(?:.*/)?apps/[^/]+/power\.config\.json", n)]
    if source == "vibe" and not configs:
        f.append(Finding("VM106", "FAIL", "apps/", "no apps/<app name>/power.config.json: is this a Vibe source download?"))
    for name, read in configs:
        info["app"] = name.split("/")[-2]
        try:
            cfg = json.loads(read())
        except json.JSONDecodeError as e:
            f.append(Finding("VM106", "FAIL", "power.config.json", f"not valid JSON: {e.msg}"))
            continue
        env = str(cfg.get("environmentId", ""))
        if env.lower().startswith("default-"):
            f.append(Finding("VM101", "FAIL", "power.config.json", "environmentId is a default environment: rebuilt apps can't connect to its Dataverse tables"))
        refs = [k for k in ("connectionReferences", "databaseReferences") if cfg.get(k)]
        if refs:
            f.append(Finding("VM103", "INFO", "power.config.json", f"{' and '.join(refs)} present: keep a copy if you convert to a code app"))
    hits = set()
    for name, _, read in files:
        if Path(name).suffix.lower() in TEXT_EXT and not any(f"/{g}/" in f"/{name}" for g in GENERATED):
            text = read()
            hits |= {h for h in VIBE_CDN if h in text}
    if hits:
        f.append(Finding("VM104", "WARN", "src", f"images on {len(hits)} Vibe CDN host(s): allowlist them in the code apps CSP if you convert to a code app"))
    return info, f


# ---------------------------------------------------------------- prompt
OWN_APP = re.compile(r"\bI(?:'|\u2019)?m migrating my (?:own )?app\b|\bI am migrating my (?:own )?app\b|\bI built this app\b", re.I)
NEW_DESIGN = re.compile(r"\bsimilar to\b|\binspired by\b", re.I)
DV = re.compile(r"Dataverse tables?\s+(?:\S+\s+)?in (?:the )?environment\s+([^\s:,]+)\s*(?:\([^)]*\))?\s*:?\s*([^\n.]*)", re.I)
DV_ANY = re.compile(r"\bDataverse tables?\b", re.I)
SP = re.compile(r"existing SharePoint lists?\s+on\s+(\S+)", re.I)
NONE = re.compile(r"doesn(?:'|\u2019)?t connect to a data source|no data source", re.I)
NO_NEW = re.compile(r"don(?:'|\u2019)?t create new (?:tables|lists)", re.I)
NO_SAMPLE = re.compile(r"don(?:'|\u2019)?t use sample data|no sample data", re.I)
REBUILD = re.compile(r"rebuild (?:this|the) app (?:from|by referencing) the (?:exact )?(?:source|attached)", re.I)
PLACEHOLDER = re.compile(r"<[^<>\n]{1,40}>")
LOGICAL = re.compile(r"^[a-z0-9]+_[a-z0-9_]+$")


def check_prompt(text: str, target: str = "copilot-studio", source: str = "vibe"):
    f: list[Finding] = []
    words = len(re.findall(r"\b\w+\b", text))
    info = {"words": words, "target": target, "source": source, "data": None}
    if not OWN_APP.search(text):
        f.append(Finding("VM201", "FAIL", "intro", "say it's your own app: 'I'm migrating my app ... I built this app'"))
    m = NEW_DESIGN.search(text)
    if m:
        f.append(Finding("VM202", "FAIL", "wording", f"'{m.group(0)}' asks for a new design, not a faithful rebuild"))
    dv, sp, none = DV.search(text), SP.search(text), NONE.search(text)
    if dv:
        info["data"] = "dataverse"
        env = dv.group(1)
        if env.lower().startswith("default-"):
            f.append(Finding("VM204", "FAIL", "data", "a default environment: rebuilt apps can't connect to Dataverse tables there"))
        elif PLACEHOLDER.fullmatch(env) or not re.search(r"\d", env):
            f.append(Finding("VM204", "FAIL", "data", "the Dataverse instruction needs the environment id"))
        names = [n.strip() for n in re.split(r",|\band\b", dv.group(2)) if n.strip()]
        bad = [n for n in names if not LOGICAL.match(n)]
        if bad:
            f.append(Finding("VM205", "WARN", "data", f"{len(bad)} table name(s) aren't logical names (use e.g. cr8a1_inspection, not display names)"))
        if source == "app-builder":
            f.append(Finding("VM210", "WARN", "data", "App Builder apps keep their data in SharePoint lists"))
    elif DV_ANY.search(text) and not sp and not none:
        info["data"] = "dataverse?"
        f.append(Finding("VM203", "FAIL", "data", "no data instruction: name the existing tables and the environment they're in"))
    elif sp:
        info["data"] = "sharepoint"
    elif none:
        info["data"] = "none"
    else:
        f.append(Finding("VM203", "FAIL", "data", "no data instruction: tables and environment, lists and site, or no data source"))
    if info["data"] in ("dataverse", "sharepoint") and not (NO_NEW.search(text) and NO_SAMPLE.search(text)):
        f.append(Finding("VM208", "WARN", "data", "rule out new tables or lists and sample data, or the agent may create its own"))
    if not REBUILD.search(text):
        f.append(Finding("VM206", "FAIL", "rebuild", "ask for a rebuild from the exact attached source code"))
    starts_app = text.lstrip().startswith("/app ")
    if target == "cowork" and not starts_app:
        f.append(Finding("VM207", "FAIL", "start", "Copilot Cowork: start the message with /app and a space"))
    elif target == "copilot-studio" and starts_app:
        f.append(Finding("VM207", "WARN", "start", "/app is for Copilot Cowork; Copilot Studio uses the App tile"))
    left = sorted(set(PLACEHOLDER.findall(text)))
    if left:
        f.append(Finding("VM209", "FAIL", "placeholders", f"{len(left)} placeholder(s) left: " + ", ".join(left)))
    return info, f


# ---------------------------------------------------------------- build
def build_prompt(spec: dict) -> str:
    """A migration prompt in this repo's own words, following the points of Learn's guidance."""
    src = {"vibe": "Power Apps Vibe", "app-builder": "App Builder"}[spec.get("source", "vibe")]
    app = spec["app"]
    d = spec.get("data", {"kind": "none"})
    if d["kind"] == "dataverse":
        data = (f"Connect the app to my existing Dataverse tables in environment {d['environment_id']}: "
                f"{', '.join(d['tables'])}. Create the app in that same environment. Use only these tables for the "
                "app's data. Don't create new tables, and don't use sample data.")
    elif d["kind"] == "sharepoint":
        data = (f"Connect the app to my existing SharePoint lists on {d['site_url']}: {', '.join(d['lists'])}. Use only "
                "these lists for the app's data. Don't create new lists, and don't use sample data.")
    else:
        data = "This app doesn't connect to a data source. Keep the data that's in the source code."
    parts = [
        f"I'm migrating my app, {app}, from {src}. I built this app, and the attached .zip file is its full source "
        f"code. Name the new app {app}.",
        f"{app} helps {spec['purpose']}. Its screens are {', '.join(spec['screens'])}. Users {spec['tasks']}.",
        data,
        "Rebuild the app by referencing the exact source code in the attached .zip file. Read every file first, and "
        "treat the source as the specification: keep the same screens, text, fields, rules and actions, and change "
        "only what the new host needs, such as the data connections. If something can't be reproduced exactly, use "
        "the closest match and tell me what's different. If you build it in stages, list what's still missing after "
        "each stage.",
    ]
    text = "\n\n".join(parts)
    return ("/app " + text) if spec.get("target") == "cowork" else text


# ---------------------------------------------------------------- output
def screen_width() -> int:
    """Columns of the console the output is shown in, or 0 when it goes to a file or there is no console.

    PowerShell pipelines give the tool a pipe, not the console, so on Windows
    the console is asked directly (CONOUT$)."""
    try:
        if stat.S_ISREG(os.fstat(sys.stdout.fileno()).st_mode):
            return 0
    except (OSError, ValueError, AttributeError):
        return 0
    for fd in (1, 2):
        try:
            return os.get_terminal_size(fd).columns
        except OSError:
            pass
    if os.name == "nt":
        try:
            with open("CONOUT$", "w") as con:
                return os.get_terminal_size(con.fileno()).columns
        except OSError:
            pass
    return 0


def wrap_for_screen(text: str, width: int) -> str:
    """Wrap each paragraph at word boundaries; addresses and long words stay whole. Width 0 leaves the text as is."""
    if width < 40:
        return text
    return "\n\n".join(textwrap.fill(p, width=width - 1, break_long_words=False, break_on_hyphens=False)
                       for p in text.split("\n\n"))


def report(title: str, findings: list[Finding]) -> int:
    print(title)
    order = {"FAIL": 0, "WARN": 1, "INFO": 2}
    for x in sorted(findings, key=lambda x: (order[x.level], x.rule)):
        print(f"  {x.rule} {x.level:<4} {x.where}: {x.message}")
    n = {lv: sum(1 for x in findings if x.level == lv) for lv in ("FAIL", "WARN")}
    print(f"{n['FAIL']} FAIL, {n['WARN']} WARN")
    return 1 if n["FAIL"] else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Offline checks before migrating a Vibe or App Builder app")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("source")
    s.add_argument("path", type=Path)
    s.add_argument("--source", choices=["vibe", "app-builder"], default="vibe")
    p = sub.add_parser("prompt")
    p.add_argument("file", type=Path)
    p.add_argument("--target", choices=["copilot-studio", "cowork"], default="copilot-studio")
    p.add_argument("--source", choices=["vibe", "app-builder"], default="vibe")
    b = sub.add_parser("build")
    b.add_argument("spec", type=Path)
    b.add_argument("--site-host-env", metavar="VAR", help="environment variable with the real SharePoint host")
    b.add_argument("--prompt-only", action="store_true", help="print only the prompt, no check")
    a = ap.parse_args(argv)
    if a.cmd == "source":
        info, f = check_source(a.path, a.source)
        kind = ".zip" if info["zip"] else "folder"
        app = f"; app folder: {info['app']}" if info["app"] else ""
        return report(f"source {info['name']} ({kind}): {info['files']} files, {info['bytes'] / 1048576:.2f} MB of 10 MB{app}", f)
    if a.cmd == "prompt":
        info, f = check_prompt(a.file.read_text(encoding="utf-8"), a.target, a.source)
        return report(f"prompt {a.file.name}: {info['words']} words, data: {info['data'] or 'none found'}, "
                      f"target {info['target']}, source {info['source']}", f)
    spec = json.loads(a.spec.read_text(encoding="utf-8"))
    if a.site_host_env and spec.get("data", {}).get("kind") == "sharepoint":
        host = os.environ.get(a.site_host_env, "")
        if not host:
            print(f"environment variable {a.site_host_env} is not set", file=sys.stderr)
            return 2
        spec["data"]["site_url"] = re.sub(r"^https://[^/]+", "https://" + host.strip().strip("/"), spec["data"]["site_url"])
    text = build_prompt(spec)
    if a.prompt_only:
        print(text)  # one line per paragraph, for Set-Clipboard
        return 0
    print(wrap_for_screen(text, screen_width()))
    print()
    info, f = check_prompt(text, spec.get("target", "copilot-studio"), spec.get("source", "vibe"))
    return report(f"check: {info['words']} words, data: {info['data']}, target {info['target']}", f)


if __name__ == "__main__":
    sys.exit(main())
