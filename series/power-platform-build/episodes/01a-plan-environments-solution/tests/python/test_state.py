"""cpr_state.py against an in-memory Dataverse: show finds what is missing, reset plans the right deletes."""
import cpr_state
from conftest import SCHEMA_PATH, FakeDataverse

URL = "https://contoso-dev.crm4.dynamics.com"


def lines(fn):
    captured = []
    code = fn(captured.append)
    return code, captured


def test_show_passes_on_an_environment_built_to_1a(schema):
    fake = FakeDataverse.built_up_to(schema, {"1a"})
    code, out = lines(lambda o: cpr_state.main(["show", "--env-url", URL, "--part", "1a"], transport=fake, out=o))
    assert code == 0, out
    assert out[-1] == "state matches the schema up to part 1a"
    assert "OK      environment variable cpr_FinanceThreshold = 10000" in out
    assert "OK      lookup cpr_costcentre.cpr_departmentid" in out
    assert all(method == "GET" for method, _ in fake.calls)


def test_show_reports_what_is_missing(schema):
    fake = FakeDataverse.built_up_to(schema, {"1a"})
    fake.entities["cpr_costcentre"].discard("cpr_annualbudget")
    fake.envvars = [v for v in fake.envvars if v["schemaname"] != "cpr_PriceTolerancePct"]
    fake.publishers[0]["customizationoptionvalueprefix"] = 12345
    code, out = lines(lambda o: cpr_state.main(["show", "--env-url", URL, "--part", "1a"], transport=fake, out=o))
    assert code == 1
    assert "MISSING column cpr_costcentre.cpr_annualbudget" in out
    assert "MISSING environment variable cpr_PriceTolerancePct = 2" in out
    assert "MISSING choice value prefix 72606" in out
    assert out[-1] == "3 missing"


def test_an_1a_environment_is_not_yet_1b(schema):
    fake = FakeDataverse.built_up_to(schema, {"1a"})
    code, out = lines(lambda o: cpr_state.main(["show", "--env-url", URL, "--part", "1b"], transport=fake, out=o))
    assert code == 1
    assert "MISSING table cpr_purchaserequest" in out and "MISSING column cpr_costcentre.cpr_remaining" in out


def test_a_fresh_environment_fails_cleanly(schema):
    code, out = lines(lambda o: cpr_state.main(["show", "--env-url", URL, "--part", "1a"], transport=FakeDataverse(), out=o))
    assert code == 1 and "MISSING publisher ContosoFacilitiesGroup" in out and "MISSING table cpr_department" in out


def test_reset_plans_newest_first_and_sends_nothing(schema):
    fake = FakeDataverse.built_up_to(schema, {"1a"})
    code, out = lines(lambda o: cpr_state.main(["reset", "--env-url", URL, "--part", "1a"], transport=fake, out=o))
    assert code == 0
    planned = [line.split()[0] for line in out[:-1]]
    assert planned == ["Table", "Table", "Choice", "EnvVar", "EnvVar", "EnvVar", "EnvVar", "EnvVar", "Solution", "Publisher"]
    assert "EntityDefinitions(LogicalName='cpr_costcentre')" in out[0] and "cpr_department" in out[1]
    assert out[-1] == "10 deletes planned for part 1a"
    assert all(method == "GET" for method, _ in fake.calls)


def test_reset_yes_sends_the_deletes(schema):
    fake = FakeDataverse.built_up_to(schema, {"1a"})
    code, _ = lines(lambda o: cpr_state.main(["reset", "--env-url", URL, "--part", "1a", "--yes"], transport=fake, out=o))
    deletes = [path for method, path in fake.calls if method == "DELETE"]
    assert code == 0 and len(deletes) == 10
    assert deletes[0] == "EntityDefinitions(LogicalName='cpr_costcentre')" and deletes[-1].startswith("publishers(")


def test_reset_never_touches_standard_tables(schema):
    fake = FakeDataverse.built_up_to(schema, {"1a", "1b"})
    code, out = lines(lambda o: cpr_state.main(["reset", "--env-url", URL, "--part", "1b"], transport=fake, out=o))
    assert code == 0
    assert not any(line.rstrip().endswith("EntityDefinitions(LogicalName='account')") for line in out)
    assert "Column        DELETE  EntityDefinitions(LogicalName='account')/Attributes(LogicalName='cpr_taxid')" in out
    assert "Column        DELETE  EntityDefinitions(LogicalName='cpr_costcentre')/Attributes(LogicalName='cpr_remaining')" in out


def test_the_token_is_sent_and_never_printed(schema, monkeypatch):
    monkeypatch.setenv("DATAVERSE_ACCESS_TOKEN", "test-token-value")
    seen = []
    fake = FakeDataverse.built_up_to(schema, {"1a"})

    def spy(method, url, headers, body):
        seen.append(headers.get("Authorization"))
        return fake(method, url, headers, body)

    code, out = lines(lambda o: cpr_state.main(["show", "--env-url", URL], transport=spy, out=o))
    assert code == 0 and set(seen) == {"Bearer test-token-value"}
    assert not any("test-token-value" in line for line in out)
    assert SCHEMA_PATH.exists()
