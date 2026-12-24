#!/usr/bin/env python3
"""Check an agent instructions file before it's uploaded to Copilot Studio (AB-620 Exam Prep, episode 3).

  python check_instructions.py <instructions.md> --manifest <agent.yaml> --knowledge <folder of policy .md files>

Learn rules it applies (Configure agent details and instructions, Microsoft Copilot harness):
  - the upload is one UTF-8 Markdown file of up to 1 MB, and it replaces the current instructions;
  - refer to tools, skills and connected agents by their exact names;
  - naming a policy the agent can't retrieve doesn't make it available.
Series rule (not Learn): instructions load on every turn, so warn above 1,200 words.
A reference is "the <Name> tool|skill|workflow|agent|connected agent|knowledge source", a policy title such as
"Three Quotes Rule" or "Travel and Expenses Policy", or a policy code such as CFG-PRC-02.
Exit code 1 when there's an error (unknown component, too large, not UTF-8).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

MAX_BYTES = 1024 * 1024
MAX_WORDS = 1200
KINDS = {"tool": "tools", "workflow": "tools", "skill": "skills", "agent": "connected_agents",
         "connected agent": "connected_agents", "knowledge source": "knowledge"}
REF = re.compile(r"\bthe ([A-Z][\w-]*(?:[ -][\w-]+){0,5}?|[a-z0-9]+(?:-[a-z0-9]+)+) "
                 r"(connected agent|knowledge source|tool|workflow|skill|agent)\b")
POLICY = re.compile(r"\b((?:[A-Z][\w-]*)(?: (?:and|of|for|[A-Z][\w-]*))*) (Policy|Rule|Matrix)\b")
CODE = re.compile(r"\bCFG-PRC-\d{2}\b")


def policy_titles(folder: Path) -> dict[str, str]:
    """'Three Quotes Rule' -> 'CFG-PRC-02' for every '# <Title> (<code>)' first line."""
    out = {}
    for md in sorted(folder.glob("*.md")):
        m = re.match(r"#\s+(.+?)\s+\((CFG-PRC-\d{2})\)", md.read_text(encoding="utf-8").splitlines()[0])
        if m:
            out[m.group(1)] = m.group(2)
    return out


def check(text_bytes: bytes, manifest: dict, titles: dict[str, str]) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    if len(text_bytes) > MAX_BYTES:
        findings.append(("ERROR", f"{len(text_bytes):,} bytes: the upload takes one file of up to 1 MB"))
    if text_bytes.startswith(b"\xef\xbb\xbf"):
        findings.append(("INFO", "UTF-8 with a byte-order mark: plain UTF-8 is enough"))
        text_bytes = text_bytes[3:]
    try:
        text = text_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return findings + [("ERROR", "not UTF-8: save the file as UTF-8 before uploading")]
    words = len(text.split())
    findings.append(("WARN" if words > MAX_WORDS else "OK",
                     f"{words} words, loaded on every turn{' (series limit 1,200)' if words > MAX_WORDS else ''}"))
    known = {k: {c["name"].lower(): c["name"] for c in (manifest.get(k) or [])}
             for k in ("tools", "skills", "connected_agents", "knowledge")}
    used: set[str] = set()
    flat = re.sub(r"\s+", " ", text)             # references can wrap across lines
    for name, kind in REF.findall(flat):
        group = KINDS[kind]
        if name.lower() in known[group]:
            used.add(name.lower())
            findings.append(("OK", f"{kind} '{name}' exists"))
        else:
            have = ", ".join(known[group].values()) or "none"
            findings.append(("ERROR", f"{kind} '{name}' isn't on the agent (it has: {have})"))
    lower_titles = {t.lower(): code for t, code in titles.items()}
    for name, word in POLICY.findall(flat):
        title = f"{name} {word}"
        if title.lower() in lower_titles:
            findings.append(("OK", f"policy '{title}' is in the knowledge folder ({lower_titles[title.lower()]})"))
        else:
            findings.append(("WARN", f"policy '{title}' isn't in the knowledge folder: naming it in the "
                                     "instructions doesn't make it available"))
    for code in sorted(set(CODE.findall(text))):
        if code not in titles.values():
            findings.append(("WARN", f"policy code {code} isn't in the knowledge folder"))
    for group in ("tools", "skills", "connected_agents"):
        for low, name in known[group].items():
            if low not in used:
                findings.append(("INFO", f"{group[:-1].replace('_', ' ')} '{name}' is never named in the instructions"))
    return findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check agent instructions against the agent's components")
    ap.add_argument("instructions")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--knowledge", required=True)
    a = ap.parse_args(argv)
    manifest = yaml.safe_load(Path(a.manifest).read_text(encoding="utf-8"))
    findings = check(Path(a.instructions).read_bytes(), manifest, policy_titles(Path(a.knowledge)))
    for level, msg in findings:
        print(f"{level:<6} {msg}")
    errors = sum(1 for lv, _ in findings if lv == "ERROR")
    warns = sum(1 for lv, _ in findings if lv == "WARN")
    print(f"{'FAIL' if errors else 'PASS'}  {errors} errors, {warns} warnings: {Path(a.instructions).name}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
