#!/usr/bin/env python3
"""Offline view of the AS-PA #4 triage flow: what the trigger conditions let through, and what run after does.

  python aspa_truth.py triggers [flow.json] [items.json]   # trigger condition vs a Condition action, item by item
  python aspa_truth.py runafter [flow.json]                # Teams post succeeds or fails: which actions run

Runs the flow definition (src/flows/ASPA04NewRequestTriage.json, the flow episode 4 builds) on the flow simulator
(flowsim.py, the same simulator as the Power Platform Live flow episodes). Nothing reaches a tenant. The real run
history in your environment proves the same rules on the service; this only makes them readable side by side.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flowsim  # noqa: E402

FLOW = HERE.parent / "flows" / "ASPA04NewRequestTriage.json"
ITEMS = HERE.parent / "samples" / "triage-items.json"


def definition(path: Path = FLOW) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["properties"]["definition"]


def trigger_of(defn: dict) -> dict:
    return next(iter(defn["triggers"].values()))


def condition_action_branch(item: dict) -> str:
    """The same test written as a Condition action inside the flow: the run always starts, then a branch is chosen."""
    ok = item["Status"]["Value"] == "New" and item["Quantity"] >= 10
    return "runs, true branch" if ok else "runs, false branch"


def triggers(defn: dict, items: list[dict]) -> list[str]:
    trig = trigger_of(defn)
    out = ["Trigger conditions (trigger > Settings > Trigger conditions, all must be true):"]
    out += [f"  {n}  {c['expression']}" for n, c in enumerate(trig.get("conditions", []), start=1)]
    out += ["", f"{'Item':<36}{'Status':<10}{'Qty':>4}  {'Trigger condition':<22}Condition action instead"]
    runs = 0
    for it in items:
        fires = flowsim.trigger_conditions_hold(trig, it)
        runs += fires
        out.append(f"{it['Title'][:35]:<36}{it['Status']['Value']:<10}{it['Quantity']:>4}  "
                   f"{('runs' if fires else 'no run, no history'):<22}{condition_action_branch(it)}")
    wrong = copy.deepcopy(trig)
    wrong["conditions"][0]["expression"] = wrong["conditions"][0]["expression"].replace("body/Status/Value", "body/Status")
    silent = sum(flowsim.trigger_conditions_hold(wrong, it) for it in items)
    out += ["", f"Runs with trigger conditions: {runs} of {len(items)}. With a Condition action: {len(items)} of "
                f"{len(items)}, and every run counts.",
            f"Path body/Status instead of body/Status/Value: {silent} of {len(items)} run, and no error says why."]
    return out


def run_status(defn: dict, status: dict[str, str]) -> str:
    """Logic Apps rule (Learn: error-exception-handling): each branch ends with its last action's status; a skipped
    action takes its predecessor's status; if any branch ends in failure, the run is marked Failed."""
    actions = defn["actions"]
    followed = {d for a in actions.values() for d in a.get("runAfter", {})}
    leaves = [n for n in actions if n not in followed]

    def resolve(name: str) -> str:
        st = status.get(name, "Skipped")
        if st != "Skipped":
            return st
        preds = list(actions[name].get("runAfter", {}))
        return "Failed" if any(resolve(p) == "Failed" for p in preds) else "Succeeded"
    failed = [leaf for leaf in leaves if resolve(leaf) == "Failed"]
    if failed:
        return "Failed (a branch ends after the failed post: " + ", ".join(failed) + ")"
    handled = [n for n, st in status.items() if st == "Failed"]
    return "Succeeded (the failure counts as handled)" if handled else "Succeeded"


def run(defn: dict, teams_ok: bool, item: dict) -> tuple[dict[str, str], str]:
    def post(_params):
        if not teams_ok:
            raise RuntimeError("recipient not found")
        return {"body": {"messageId": "1"}}
    world = flowsim.World(handlers={"PostMessageToConversation": post, "SendEmailV2": lambda p: {"body": {}}})
    ctx = flowsim.Context(trigger=dict(item), parameters={}, clock="2027-01-20T10:00:00Z")
    status: dict[str, str] = {}
    log: list[str] = []
    pending = dict(defn["actions"])
    verdict = None
    while pending and verdict is None:
        ready = [n for n, a in pending.items() if all(d in status for d in a.get("runAfter", {}))]
        for name in ready:
            a = pending.pop(name)
            if not all(status[d] in s for d, s in a.get("runAfter", {}).items()):
                status[name] = "Skipped"
                continue
            try:
                flowsim.run_action(name, a, ctx, world, log)
                status[name] = "Succeeded"
            except flowsim.Terminated as t:
                status[name] = "Succeeded"
                verdict = f"{t.status} (Terminate: {t.message})"
                break
            except Exception:  # noqa: BLE001 - a failed action is a status
                status[name] = "Failed"
    for name in pending:
        status.setdefault(name, "Skipped")
    return status, verdict or run_status(defn, status)


def scenarios(defn: dict) -> list[tuple[str, dict, bool]]:
    no_term = copy.deepcopy(defn)
    no_term["actions"].pop("Stop_as_failed")
    alert_only = copy.deepcopy(no_term)
    alert_only["actions"].pop("Email_by_site")
    return [("Teams OK", defn, True), ("Teams fails", defn, False),
            ("no Terminate", no_term, False), ("alert only", alert_only, False)]


def runafter(defn: dict, item: dict) -> list[str]:
    alert = defn["actions"]["Alert_Teams_failed"]["runAfter"]
    out = [f"Alert_Teams_failed runs after Tell_Lab_Admin_in_Teams when it is: "
           f"{', '.join(alert['Tell_Lab_Admin_in_Teams'])}", ""]
    results = [(title, d, *run(d, ok, item)) for title, d, ok in scenarios(defn)]
    out.append(f"{'Action':<26}" + "".join(f"{t:<14}" for t, *_ in results))
    for name in defn["actions"]:
        out.append(f"{name:<26}" + "".join(f"{(st.get(name, 'Skipped') if name in d['actions'] else '(removed)'):<14}"
                                            for _, d, st, _ in results))
    out.append(f"{'Run status':<26}" + "".join(f"{v.split(' ')[0]:<14}" for *_, v in results))
    out.append("")
    out += [f"{t}: {v}" for t, _, _, v in results]
    return out


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("triggers", "runafter"):
        print(__doc__.strip().splitlines()[2])
        return 2
    defn = definition(Path(argv[1]) if len(argv) > 1 else FLOW)
    items = json.loads((Path(argv[2]) if len(argv) > 2 else ITEMS).read_text(encoding="utf-8"))
    lines = triggers(defn, items) if argv[0] == "triggers" else runafter(defn, items[0])
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
