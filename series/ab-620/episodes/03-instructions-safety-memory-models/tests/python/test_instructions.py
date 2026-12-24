"""check_instructions.py and make_policy_docs.py: the filmed draft fails, the uploaded file passes, the Word files
carry descriptive titles."""
import sys
from pathlib import Path

import yaml
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scripts"))

import check_instructions as ci  # noqa: E402
import make_policy_docs as mp  # noqa: E402

MANIFEST = yaml.safe_load((ROOT / "src/agent/concierge.yaml").read_text(encoding="utf-8"))
TITLES = ci.policy_titles(ROOT / "src/knowledge")


def run(path, capsys):
    code = ci.main([str(path), "--manifest", str(ROOT / "src/agent/concierge.yaml"),
                    "--knowledge", str(ROOT / "src/knowledge")])
    return code, capsys.readouterr().out


def test_eight_policies_with_codes():
    assert len(TITLES) == 8
    assert TITLES["Three Quotes Rule"] == "CFG-PRC-02"
    assert sorted(TITLES.values()) == [f"CFG-PRC-0{i}" for i in range(1, 9)]


def test_filmed_draft_fails_on_the_tool_and_warns_on_the_policy(capsys):
    code, out = run(ROOT / "src/instructions/concierge-instructions.draft.md", capsys)
    assert code == 1
    assert "ERROR  tool 'Request status' isn't on the agent (it has: Purchase request lookup)" in out
    assert "WARN   policy 'Travel and Expenses Policy' isn't in the knowledge folder" in out
    assert out.strip().endswith("FAIL  1 errors, 1 warnings: concierge-instructions.draft.md")


def test_uploaded_instructions_pass(capsys):
    code, out = run(ROOT / "src/instructions/concierge-instructions.md", capsys)
    assert code == 0
    assert "OK     tool 'Purchase request lookup' exists" in out
    assert "PASS  0 errors, 0 warnings: concierge-instructions.md" in out


def test_size_encoding_and_word_limits():
    big = ("word " * 300_000).encode()
    assert ("ERROR", f"{len(big):,} bytes: the upload takes one file of up to 1 MB") in ci.check(big, MANIFEST, TITLES)
    assert ci.check(b"\xff\xfe bad", MANIFEST, TITLES)[-1] == ("ERROR", "not UTF-8: save the file as UTF-8 before uploading")
    bom = ci.check(b"\xef\xbb\xbfShort text.", MANIFEST, TITLES)
    assert bom[0] == ("INFO", "UTF-8 with a byte-order mark: plain UTF-8 is enough")
    long = ci.check(("policy " * 1300).encode(), MANIFEST, TITLES)
    assert long[0][0] == "WARN" and "series limit 1,200" in long[0][1]


def test_skills_and_connected_agents_are_checked_too():
    m = dict(MANIFEST, skills=[{"name": "quote-comparison"}], connected_agents=[])
    out = ci.check(b"Use the quote-comparison skill. Ask the Contoso Supplier Risk Analyst agent.", m, TITLES)
    assert ("ERROR", "agent 'Contoso Supplier Risk Analyst' isn't on the agent (it has: none)") in out
    assert ("OK", "skill 'quote-comparison' exists") in out
    assert not any("never named" in msg for _, msg in out if "quote-comparison" in msg)


def test_policy_docs_have_descriptive_names_and_titles(tmp_path):
    assert mp.main([str(ROOT / "src/knowledge"), str(tmp_path)]) == 0
    files = sorted(p.name for p in tmp_path.glob("*.docx"))
    assert files[1] == "CFG-PRC-02 Three Quotes Rule.docx" and len(files) == 8
    doc = Document(tmp_path / "CFG-PRC-03 Approval Matrix.docx")
    assert doc.core_properties.title == "CFG-PRC-03 Approval Matrix"
    assert doc.tables and doc.tables[0].cell(2, 0).text == "Finance"
    assert any(p.style.name == "List Bullet" for p in doc.paragraphs)
