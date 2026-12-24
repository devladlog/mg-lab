"""The five PPL-09 flows through the shared simulator and its PPL-09 extension: expressions, data operations, the
case-sensitive Filter array (the gotcha), loop versus Select (same result, fewer actions), XPath, Parse JSON schema
checks, and the trigger condition of the Dataverse flow."""
import json
import sys
from decimal import Decimal

import pytest

from conftest import SRC

sys.path.insert(0, str(SRC / "tools"))
import flowsim  # noqa: E402
import flowsim09  # noqa: E402

REQUESTS = (SRC / "samples" / "requests.json").read_text(encoding="utf-8")
XML = (SRC / "samples" / "delivery-note.xml").read_text(encoding="utf-8")


def definition(name):
    return json.loads((SRC / "flow" / f"{name}.json").read_text(encoding="utf-8"))["properties"]["definition"]


def run(name, text=REQUESTS):
    ctx, log, status = flowsim09.run_flow(definition(name), {"text": text})
    return ctx, log, status


def out(ctx, action):
    o = ctx.outputs[action]
    return o["body"] if isinstance(o, dict) and set(o) == {"body"} else o


def test_every_expression_parses():
    for f in (SRC / "flow").glob("*.json"):
        d = json.loads(f.read_text())["properties"]["definition"]
        for a in flowsim.all_actions(d["actions"]).values():
            for e in flowsim.expressions_in(a.get("inputs")) + flowsim.expressions_in(a.get("foreach", "")):
                flowsim.Parser(e).parse()


def test_expressions_flow():
    ctx, _, status = run("PPL09Expressions")
    assert set(status.values()) == {"Succeeded"}
    assert out(ctx, "First_number") == "PR-02501" and out(ctx, "Count") == 5
    assert out(ctx, "Site_upper") == "PORTO" and out(ctx, "Number_digits") == "02501"
    assert out(ctx, "Needed_or_default") == "not set"                     # coalesce over a null neededBy
    assert out(ctx, "Needed_formatted") == "14/12/2026"
    assert out(ctx, "Due_in_30_days") == "2027-01-08"                     # clock 9 Dec 2026
    assert out(ctx, "Is_big") is True and out(ctx, "Label") == "needs finance approval"
    assert len(out(ctx, "First_two")) == 2 and out(ctx, "Sites") == ["Porto", "Lisbon", "Faro"]


def test_filter_array_is_case_sensitive_the_gotcha():
    ctx, _, _ = run("PPL09DataOps")
    assert out(ctx, "Count_exact_case") == 2                              # 'porto' (PR-02503) is missed
    assert out(ctx, "Count_any_case") == 3
    assert out(ctx, "Join_numbers") == "PR-02501, PR-02503, PR-02505"


def test_select_reshapes_and_tables_render():
    ctx, _, _ = run("PPL09DataOps")
    assert out(ctx, "Select_lines")[2] == {"Request": "PR-02505", "Total": Decimal("15.75"), "Needed by": "not set"} or \
        out(ctx, "Select_lines")[2]["Needed by"] == "not set"
    csv = out(ctx, "Create_CSV_table").splitlines()
    assert csv[0] == "Request,Total,Needed by" and len(csv) == 4
    assert out(ctx, "Create_HTML_table").startswith("<table><thead><tr><th>Request</th>")


def test_parse_json_rejects_a_request_without_a_site():
    bad = json.loads(REQUESTS)
    del bad[1]["site"]
    with pytest.raises(flowsim09.SchemaError, match="site"):
        run("PPL09DataOps", json.dumps(bad))


def test_loop_and_select_give_the_same_numbers_with_fewer_actions():
    ctx, log, _ = run("PPL09LoopVsSelect")
    loop = out(ctx, "Loop_result")
    sel = out(ctx, "Select_result")
    assert loop["numbers"] == sel["numbers"] and sel["count"] == 5
    assert loop["total"] == Decimal("6296.15")
    loop_actions = log.count("Add_to_total") + log.count("Append_number") + 1
    assert loop_actions == 11 and log.count("Select_numbers2") == 1   # Learn: a loop of 2 actions x 5 items = 11 actions


def test_xpath_reads_the_delivery_note():
    ctx, _, _ = run("PPL09DeliveryNoteXml", XML)
    assert out(ctx, "Skus") == ["PPE-100", "PPE-210", "TL-330"]
    assert out(ctx, "Units") == 54 and out(ctx, "Supplier") == "Northwind Safety Supplies"
    assert out(ctx, "Summary") == "Northwind Safety Supplies: 54 units, SKUs PPE-100, PPE-210, TL-330"


def test_trigger_condition_only_starts_for_submitted_requests():
    (t,) = definition("PPL09RequestSubmitted")["triggers"].values()
    assert t["inputs"]["parameters"]["subscriptionRequest/filteringattributes"] == "cpr_status"
    assert flowsim.trigger_conditions_hold(t, {"cpr_status": 726060001})
    assert not flowsim.trigger_conditions_hold(t, {"cpr_status": 726060000})


def test_dataverse_flow_summary_and_email():
    d = definition("PPL09RequestSubmitted")
    w = flowsim.World()
    w.handlers["SendEmailV2"] = lambda p: {"body": {}}
    ctx, _, _ = flowsim09.run_flow(d, {"cpr_requestnumber": "PR-02516", "cpr_total": 1830.4, "cpr_status": 726060001}, w)
    assert out(ctx, "Summary") == "PR-02516 submitted, total 1,830.40"
    assert w.calls[0][2]["emailMessage/Subject"] == "PR-02516 submitted, total 1,830.40"


def test_runflow_cli(capsys):
    import runflow
    assert runflow.main([str(SRC / "flow" / "PPL09DataOps.json"), str(SRC / "samples" / "requests.json"), "Count_any_case"]) == 0
    assert "actions ran" in capsys.readouterr().out
