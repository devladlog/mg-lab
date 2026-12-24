#!/usr/bin/env python3
"""Integration decision record checker for agents on the Microsoft Copilot harness (AB-620 Exam Prep, episode 2).

  python decision_record.py check  <record.yaml> [--notes]   # exit 1 when any ERROR is found
  python decision_record.py matrix <record.yaml>             # one line per need: component, identity, status

A decision record lists the business needs of one agent. For each need it records what the need asks for, the
component that answers it (knowledge, a tool or a connected agent), whose identity it uses, what is confirmed, what is
still open, and what would unblock it. The rules below come from Microsoft Learn, read on 23 Dec 2026:
  - Design integration strategies for agents in Microsoft Copilot Studio (Microsoft Copilot), units 2 to 5
  - Add a Copilot Studio agent as a connected agent (Microsoft Copilot)
  - Add a workflow to your agent as a tool (Microsoft Copilot) (preview)
  - Available channels for agents (Microsoft Copilot); Design an identity and authentication strategy
  - Connect to Foundry IQ from an agent (Microsoft Copilot)
Preview status changes: re-read Learn before you rely on the PREVIEW table for a go-live decision.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ASKS = {  # what a need asks for -> the component Learn maps it to
    "answer-from-content": "knowledge",
    "current-data": "tool",
    "change": "tool",
    "specialist": "connected-agent",
}
TOOL_TYPES = {"connector", "mcp-server", "workflow", "foundry-iq", "fabric-iq", "work-iq"}
PREVIEW = {  # on the Microsoft Copilot harness, Dec 2026
    "mcp-server": "MCP servers are preview on this harness",
    "fabric-iq": "Fabric IQ is preview on this harness",
    "work-iq": "Work IQ is marked preview on this harness",
    "workflow": "workflows as tools are preview on this harness",
}
IDENTITIES = {"end-user", "maker-provided"}
AUTHENTICATION = {"no-authentication", "authenticate-with-microsoft"}
CHANNELS = {"microsoft-copilot", "teams-personal-chat", "demo-website", "web-app"}
PREVIEW_CHANNELS = {"mcp-client", "a2a-client"}
STATUSES = {"confirmed", "open", "blocked"}
CONNECT_PREREQS = ["same environment", "published", "allow other agents to connect"]

LEARN_DESCRIBE = "Learn: Write descriptions that help the agent choose"
LEARN_CONNECTED = "Learn: Add a Copilot Studio agent as a connected agent"
LEARN_IDENTITY = "Learn: Confirm identity and access for each approach"
LEARN_CHANNELS = "Learn: Available channels for agents (Microsoft Copilot)"


class Finding:
    def __init__(self, level: str, rid: str, text: str, learn: str = ""):
        self.level, self.rid, self.text, self.learn = level, rid, text, learn


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9'-]+", text or ""))


def says_when(text: str) -> bool:
    return re.search(r"\bUse (for|when|only|after|before|to)\b", text or "") is not None


def says_what(text: str) -> bool:
    return re.search(r"\breturns?\b", text or "", re.I) is not None


def check_record(rec: dict) -> list[Finding]:
    out: list[Finding] = []
    add = lambda level, rid, text, learn="": out.append(Finding(level, rid, text, learn))  # noqa: E731

    if rec.get("harness") != "microsoft-copilot":
        add("ERROR", "agent", "these rules are for agents on the Microsoft Copilot harness (harness: microsoft-copilot)")
    auth = rec.get("authentication")
    if auth == "authenticate-manually":
        add("ERROR", "agent", "Authenticate manually is a standard harness option; this harness offers "
            "No authentication or Authenticate with Microsoft", LEARN_IDENTITY)
    elif auth not in AUTHENTICATION:
        add("ERROR", "agent", f"authentication must be one of {sorted(AUTHENTICATION)}")
    if rec.get("audience") == "external" and auth == "authenticate-with-microsoft":
        add("WARN", "agent", "external users need Microsoft Entra ID accounts: this harness supports no other "
            "identity provider (customers over web chat or phone: consider the Customer Conversation harness)",
            LEARN_IDENTITY)
    for ch in rec.get("channels") or []:
        if ch == "teams-group-chat":
            add("ERROR", "agent", "Teams: agents deploy to personal chats; group and meeting chats aren't supported",
                LEARN_CHANNELS)
        elif ch == "sharepoint":
            add("ERROR", "agent", "SharePoint isn't an available channel on this harness yet", LEARN_CHANNELS)
        elif ch in PREVIEW_CHANNELS:
            add("WARN", "agent", f"{ch} channel is preview and only in early release cycle environments",
                LEARN_CHANNELS)
        elif ch not in CHANNELS:
            add("ERROR", "agent", f"unknown channel {ch}")
    if rec.get("secured_access") and "demo-website" in (rec.get("channels") or []):
        add("ERROR", "agent", "with Require secured access on, the demo website isn't available", LEARN_CHANNELS)
    for d in rec.get("defaults") or []:
        add("NOTE", "agent", f"default component {d.get('name')}: {d.get('note')}; decision: {d.get('decision')}")

    needs = rec.get("requirements") or []
    names = [n.get("name") for n in needs]
    for dup in sorted({x for x in names if x and names.count(x) > 1}):
        add("ERROR", "agent", f"two needs use the name '{dup}': names must be distinct")
    foundry = [n.get("id") for n in needs if n.get("type") == "foundry-iq"]
    if len(foundry) > 1:
        add("ERROR", ", ".join(foundry), "an agent can have only one Foundry IQ connection",
            "Learn: Connect to Foundry IQ from an agent (Microsoft Copilot)")
    descriptions = [n.get("description") for n in needs if n.get("description")]
    for dup in sorted({x for x in descriptions if descriptions.count(x) > 1}):
        add("ERROR", "agent", f"two needs share the description '{dup[:40]}...': overlapping descriptions "
            "make the agent choose the wrong capability", LEARN_DESCRIBE)

    for n in needs:
        out.extend(check_need(n, auth))
    return out


def check_need(n: dict, auth: str | None) -> list[Finding]:
    out: list[Finding] = []
    rid = n.get("id", "?")
    add = lambda level, text, learn="": out.append(Finding(level, rid, text, learn))  # noqa: E731
    comp, asks, kind, name = n.get("component"), n.get("asks_for"), n.get("type"), n.get("name", "?")

    for field in ("id", "need", "asks_for", "component", "name", "episode", "status"):
        if n.get(field) in (None, "", []):
            add("ERROR", f"missing {field}")
    if asks not in ASKS:
        add("ERROR", f"asks_for must be one of {sorted(ASKS)}")
    elif ASKS[asks] != comp and not (asks == "answer-from-content" and comp == "tool" and kind == "foundry-iq"):
        add("ERROR", f"'{asks}' calls for {ASKS[asks]}, not {comp}",
            "Learn: Identify the capability each business need calls for")

    if comp in ("knowledge", "tool"):
        identity = n.get("identity")
        if identity not in IDENTITIES:
            add("ERROR", f"identity must be end-user or maker-provided (whose identity does '{name}' act as?)",
                LEARN_IDENTITY)
        elif identity == "maker-provided":
            add("NOTE", f"'{name}' uses maker-provided credentials: everyone who uses the agent can reach whatever "
                "they can, so limit them to what the agent needs", LEARN_IDENTITY)
        if identity == "end-user" and auth == "no-authentication":
            add("ERROR", f"'{name}' needs the user's identity, but No authentication means the agent doesn't "
                "know who the user is", LEARN_IDENTITY)

    if comp == "tool":
        if kind not in TOOL_TYPES:
            add("ERROR", f"tool type must be one of {sorted(TOOL_TYPES)}")
        op = n.get("operation")
        if op not in ("read", "write"):
            add("ERROR", f"tool '{name}': operation must be read or write")
        if asks == "change" and op != "write":
            add("ERROR", f"'{name}' makes a change, so its operation is write: plan write access separately",
                "Learn: Identify the capability each business need calls for")
        if op == "write" and n.get("identity") == "maker-provided":
            add("WARN", f"'{name}' writes with maker-provided credentials: changes are recorded under the maker "
                "for every user", LEARN_IDENTITY)
        if kind == "workflow" and n.get("identity") == "maker-provided":
            add("ERROR", f"workflow '{name}': a workflow an agent calls uses each user's connections; the Shared "
                "account setting doesn't apply to its connector actions",
                "Learn: Add a workflow to your agent as a tool (Microsoft Copilot)")
        if kind in PREVIEW:
            add("WARN", f"{kind} '{name}': {PREVIEW[kind]}, not meant for production use")
        if kind == "mcp-server":
            add("NOTE", f"MCP server '{name}': you write the server name and description; each tool's "
                "description comes from the server's author", LEARN_DESCRIBE)
        if kind == "foundry-iq":
            add("NOTE", f"Foundry IQ '{name}': update its name and description after you connect; tune retrieval in "
                "Foundry, not in Copilot Studio")
        desc = n.get("description", "")
        if not (says_when(desc) and says_what(desc) and words(desc) >= 12):
            add("ERROR", f"tool '{name}': description must say when to use it and what it returns", LEARN_DESCRIBE)

    if comp == "knowledge" and not n.get("source"):
        add("ERROR", f"knowledge '{name}': name the source the agent answers from")

    if comp == "connected-agent":
        desc = n.get("description", "")
        if not (says_when(desc) and words(desc) >= 10):
            add("ERROR", f"connected agent '{name}': describe its specialty and when to use it", LEARN_DESCRIBE)
        if not n.get("why_separate"):
            add("ERROR", f"connected agent '{name}': say why the work needs its own agent (own knowledge and "
                "tools, different access, shared by several agents, another owner)",
                "Learn: Identify the capability each business need calls for")
        have = [p.lower() for p in n.get("prerequisites") or []]
        missing = [p for p in CONNECT_PREREQS if p not in have]
        if missing:
            add("ERROR", f"connected agent '{name}': prerequisites missing: {', '.join(missing)}", LEARN_CONNECTED)
        tools = n.get("tools") or []
        if not tools:
            add("ERROR", f"connected agent '{name}': list its tools and the identity each one uses", LEARN_CONNECTED)
        for t in tools:
            if t.get("identity") not in IDENTITIES:
                add("ERROR", f"connected agent tool '{t.get('name')}': identity must be end-user or maker-provided")
            elif t["identity"] == "maker-provided" and not t.get("accepted_risk"):
                add("ERROR", f"connected agent '{name}': tool '{t.get('name')}' uses maker-provided credentials, so it "
                    "can return data the user can't open; leaving the agent unshared doesn't prevent it",
                    LEARN_CONNECTED)
            elif t["identity"] == "maker-provided":
                add("WARN", f"connected agent tool '{t.get('name')}': maker-provided credentials accepted: "
                    f"{t['accepted_risk']}", LEARN_CONNECTED)

    status = n.get("status")
    if status not in STATUSES:
        add("ERROR", f"status must be one of {sorted(STATUSES)}")
    elif status == "open" and not n.get("open"):
        add("ERROR", "status open: list what is still open")
    elif status == "blocked" and not n.get("unblock"):
        add("ERROR", "status blocked: say what would unblock it", LEARN_IDENTITY)
    return out


def identity_of(n: dict) -> str:
    if n.get("component") == "connected-agent":
        ids = {t.get("identity") for t in n.get("tools") or []}
        return f"{ids.pop()} (tools)" if len(ids) == 1 else "mixed (tools)"
    return n.get("identity", "?")


def load(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def cmd_check(rec: dict, show_notes: bool) -> int:
    findings = check_record(rec)
    print(f"{rec.get('agent', '?')}: {rec.get('harness')} harness, {rec.get('audience')} audience, "
          f"{rec.get('authentication')}")
    order = {"ERROR": 0, "WARN": 1, "NOTE": 2}
    for f in sorted(findings, key=lambda f: order[f.level]):
        if f.level == "NOTE" and not show_notes:
            continue
        lines = wrap(f.text, 96)
        print(f"{f.level:<5} {f.rid:<5} {lines[0]}")
        for extra in lines[1:] + ([f.learn] if f.learn else []):
            print(f"{'':<11} {extra}")
    n = {lvl: sum(1 for f in findings if f.level == lvl) for lvl in order}
    verdict = "FAIL" if n["ERROR"] else "PASS"
    hint = "" if show_notes or not n["NOTE"] else " (--notes shows them)"
    print(f"{verdict}  {n['ERROR']} errors, {n['WARN']} warnings, {n['NOTE']} notes{hint} in "
          f"{len(rec.get('requirements') or [])} needs")
    return 1 if n["ERROR"] else 0


def cmd_matrix(rec: dict) -> int:
    print(f"{'ID':<4} {'Component':<16} {'Type':<11} {'Name':<30} {'Identity':<18} {'Status':<8} Ep")
    for n in rec.get("requirements") or []:
        print(f"{n.get('id', '?'):<4} {n.get('component', '?'):<16} {n.get('type', '-'):<11} "
              f"{str(n.get('name', '?'))[:30]:<30} {identity_of(n):<18} {n.get('status', '?'):<8} "
              f"{n.get('episode', '?')}")
    blocked = [n for n in rec.get("requirements") or [] if n.get("status") == "blocked"]
    for n in blocked:
        print(f"     {n['id']} unblock: {n.get('unblock')}")
    return 0


def wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur] if cur else lines or [""]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check an agent's integration decision record")
    ap.add_argument("command", choices=["check", "matrix"])
    ap.add_argument("record")
    ap.add_argument("--notes", action="store_true", help="also print NOTE lines")
    a = ap.parse_args(argv)
    rec = load(a.record)
    return cmd_check(rec, a.notes) if a.command == "check" else cmd_matrix(rec)


if __name__ == "__main__":
    sys.exit(main())
