"""Offline tests for the Contoso Care seed (no tenant): an in-memory fake Dataverse transport."""
import re
import sys
from urllib.parse import unquote
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "scripts"))
import contoso_care_data as data  # noqa: E402
import contoso_care_seed as seed  # noqa: E402
from dvlite import Dataverse  # noqa: E402


class FakeDv:
    def __init__(self, has_incident=True):
        self.rows = {"accounts": [], "contacts": [], "incidents": []}
        self.has_incident, self.n = has_incident, 0

    def __call__(self, method, path, body):
        if path.startswith("EntityDefinitions"):
            return (200, {}) if self.has_incident else (404, None)
        table = path.split("?")[0]
        if method == "GET":
            m = re.search(r"\$filter=(\w+) eq '(.*)'", unquote(path))
            col, val = m.group(1), m.group(2).replace("''", "'")
            return 200, {"value": [r for r in self.rows[table] if r.get(col) == val]}
        self.n += 1
        row = dict(body, **{f"{table[:-1] if table != 'incidents' else 'incident'}id": f"id-{self.n}"})
        self.rows[table].append(row)
        return 201, row


def test_counts_and_idempotent():
    fake = FakeDv()
    made = seed.seed(Dataverse(fake))
    assert (made["accounts"], made["contacts"], made["cases"]) == (12, 40, 60)
    again = seed.seed(Dataverse(fake))
    assert (again["accounts"], again["contacts"], again["cases"], again["skipped"]) == (0, 0, 0, 112)


def test_no_case_table_skips_cases():
    made = seed.seed(Dataverse(FakeDv(has_incident=False)))
    assert made["cases"] == -1 and made["contacts"] == 40


def test_fictional_values_only():
    for i, (f, l, _a, _lang) in enumerate(data.CONTACTS):
        assert data.email(f, l).endswith("@example.com")
        assert re.fullmatch(r"\+142555501\d\d", data.phone(i))
    assert len({data.email(f, l) for f, l, _a, _g in data.CONTACTS}) == 40


def test_dry_run_and_csv(tmp_path, capsys):
    assert seed.main(["--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "dry run: accounts 12, contacts 40, cases 60" in out and "@" not in out and "+1" not in out
    assert seed.main(["--csv", str(tmp_path)]) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["accounts.csv", "cases.csv", "contacts.csv"]
