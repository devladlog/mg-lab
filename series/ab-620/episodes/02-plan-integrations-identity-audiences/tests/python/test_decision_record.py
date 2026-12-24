"""decision_record.py: the two example records, then one test per rule."""
import copy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[1] / "src" / "design"
sys.path.insert(0, str(DESIGN))

import decision_record as dr  # noqa: E402

FINAL = str(DESIGN / "concierge-integrations.yaml")
DRAFT = str(DESIGN / "concierge-integrations.draft.yaml")


def errors(rec):
    return [f for f in dr.check_record(rec) if f.level == "ERROR"]


def levels(rec):
    return [(f.level, f.rid) for f in dr.check_record(rec)]


def base():
    return copy.deepcopy(dr.load(FINAL))


def need(rec, rid):
    return next(n for n in rec["requirements"] if n["id"] == rid)


def test_final_record_passes(capsys):
    assert dr.main(["check", FINAL]) == 0
    out = capsys.readouterr().out
    assert "PASS  0 errors, 4 warnings, 4 notes (--notes shows them) in 9 needs" in out


def test_draft_fails_on_exactly_two_errors(capsys):
    assert dr.main(["check", DRAFT]) == 1
    errs = errors(dr.load(DRAFT))
    assert [(e.rid, e.learn) for e in errs] == [
        ("R2", dr.LEARN_DESCRIBE),
        ("R9", dr.LEARN_CONNECTED),
    ]
    assert "FAIL  2 errors" in capsys.readouterr().out


def test_matrix_lists_every_need_and_what_unblocks_it(capsys):
    assert dr.main(["matrix", FINAL]) == 0
    out = capsys.readouterr().out
    for rid in [f"R{i}" for i in range(1, 10)]:
        assert f"\n{rid} " in "\n" + out
    assert "R9   connected-agent  -           Contoso Supplier Risk Analyst  end-user (tools)" in out
    assert "R6 unblock: an admin creates the Copilot connector" in out


def test_notes_only_with_the_flag(capsys):
    dr.main(["check", FINAL, "--notes"])
    assert "NOTE  R5" in capsys.readouterr().out
    dr.main(["check", FINAL])
    assert "NOTE" not in capsys.readouterr().out


def test_authenticate_manually_is_standard_harness_only():
    rec = base()
    rec["authentication"] = "authenticate-manually"
    assert any("standard harness" in e.text for e in errors(rec))


def test_no_authentication_cannot_serve_end_user_identities():
    rec = base()
    rec["authentication"] = "no-authentication"
    assert ("ERROR", "R1") in levels(rec) and ("ERROR", "R2") in levels(rec)


def test_external_audience_with_microsoft_sign_in_warns():
    rec = base()
    rec["audience"] = "external"
    assert ("WARN", "agent") in levels(rec)


def test_teams_group_chat_and_secured_demo_website():
    rec = base()
    rec["channels"] = ["teams-group-chat", "demo-website"]
    rec["secured_access"] = True
    texts = [e.text for e in errors(rec)]
    assert any("personal chats" in t for t in texts)
    assert any("demo website isn't available" in t for t in texts)


def test_preview_channels_warn():
    rec = base()
    rec["channels"] = ["mcp-client"]
    assert ("WARN", "agent") in levels(rec) and not errors(rec)


def test_asks_for_must_match_component_with_the_foundry_iq_exception():
    rec = base()
    need(rec, "R2")["component"] = "knowledge"
    assert any("calls for tool" in e.text for e in errors(rec))
    rec = base()
    assert need(rec, "R7")["component"] == "tool" and not errors(rec)   # answer-from-content through Foundry IQ


def test_a_change_must_be_a_write():
    rec = base()
    need(rec, "R3")["operation"] = "read"
    assert any("operation is write" in e.text for e in errors(rec))


def test_workflow_cannot_use_maker_credentials():
    rec = base()
    need(rec, "R3")["identity"] = "maker-provided"
    assert any("Shared account setting doesn't apply" in e.text for e in errors(rec))


def test_write_with_maker_credentials_warns_for_connectors():
    rec = base()
    n = need(rec, "R2")
    n["operation"], n["identity"] = "write", "maker-provided"
    assert ("WARN", "R2") in levels(rec)


def test_only_one_foundry_iq_connection():
    rec = base()
    extra = copy.deepcopy(need(rec, "R7"))
    extra.update(id="R10", name="Second knowledge base", description=extra["description"] + " Second copy.")
    rec["requirements"].append(extra)
    assert any("only one Foundry IQ" in e.text for e in errors(rec))


def test_names_and_descriptions_must_not_overlap():
    rec = base()
    need(rec, "R4")["name"] = "Submit purchase request"
    need(rec, "R4")["description"] = need(rec, "R3")["description"]
    texts = [e.text for e in errors(rec)]
    assert any("two needs use the name" in t for t in texts)
    assert any("share the description" in t for t in texts)


def test_connected_agent_needs_prerequisites_reason_and_tools():
    rec = base()
    n = need(rec, "R9")
    n["prerequisites"], n["why_separate"], n["tools"] = ["published"], [], []
    texts = [e.text for e in errors(rec)]
    assert any("prerequisites missing: same environment, allow other agents to connect" in t for t in texts)
    assert any("own agent" in t for t in texts)
    assert any("list its tools" in t for t in texts)


def test_accepted_risk_turns_the_author_auth_error_into_a_warning():
    rec = base()
    need(rec, "R9")["tools"][0].update(identity="maker-provided", accepted_risk="notes are public to all buyers")
    assert not errors(rec) and ("WARN", "R9") in levels(rec)


def test_status_needs_open_items_or_an_unblock():
    rec = base()
    need(rec, "R1")["open"] = []
    need(rec, "R5").pop("unblock")
    texts = [(e.rid, e.text) for e in errors(rec)]
    assert ("R1", "status open: list what is still open") in texts
    assert ("R5", "status blocked: say what would unblock it") in texts
