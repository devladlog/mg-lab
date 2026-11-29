"""procurement-hub.yaml against the shared schema: every table, column, lookup and view exists and fits where it is used."""
import pytest

from conftest import build_hub

SYSTEM = {"ownerid", "createdon"}


def known(model, spec, table, logical):
    std = spec["standardColumns"]
    return (model.column(table, logical) is not None or logical in SYSTEM
            or (table == "account" and logical in std["account"]))


def test_every_navigation_page_is_a_table_of_the_model(spec, model):
    pages = [p for a in spec["app"]["areas"] for g in a["groups"] for p in g["pages"]]
    assert len(spec["app"]["areas"]) == 5 and spec["app"]["navigation"]["enableAreas"] is True
    for p in pages:
        assert p["table"] in model.tables, p
    assert len({p["table"] for p in pages}) == len(pages)
    custom = {t for t in model.tables if t.startswith("cpr_") and t != "cpr_purchaserequestline"}
    assert custom <= {p["table"] for p in pages}, "every custom table except lines (shown on the request form) has a page"


def test_the_app_unique_name_uses_the_publisher_prefix(spec, schema):
    assert spec["app"]["uniqueName"].startswith(schema["publisher"]["prefix"] + "_")


def test_every_form_field_exists(spec, model):
    for table, forms in spec["forms"].items():
        for kind, form in forms.items():
            fields = list(form.get("header", [])) + list(form.get("fields", []))
            for tab in form.get("tabs", []):
                for sec in tab["sections"]:
                    fields += sec.get("fields", [])
            for f in fields:
                assert known(model, spec, table, f), f"{table} {kind}: {f}"


def test_a_field_appears_once_per_form_body_and_the_header_has_at_most_four(spec):
    for table, forms in spec["forms"].items():
        main = forms.get("main")
        if not main:
            continue
        body = [f for tab in main["tabs"] for sec in tab["sections"] for f in sec.get("fields", [])]
        dupes = {f for f in body if body.count(f) > 1}
        assert not dupes, (table, dupes)
        assert len(main.get("header", [])) <= 4


def test_subgrids_use_real_relationships_and_views(spec, schema):
    rels = {r["name"]: r for r in schema["relationships"]}
    views = {(v["table"], v["name"]) for v in spec["views"]}
    for table, forms in spec["forms"].items():
        for tab in forms.get("main", {}).get("tabs", []):
            for sec in tab["sections"]:
                sg = sec.get("subgrid")
                if not sg:
                    continue
                r = rels[sg["relationship"]]
                assert r["referenced"] == table and r["referencing"] == sg["table"]
                assert (sg["table"], sg["view"]) in views
                assert 2 <= sg["maxRows"] <= 250   # Learn: subgrid maximum number of rows


def test_the_lines_subgrid_is_the_editable_one_and_the_approval_log_is_read_only(spec):
    tabs = {t["name"]: t for t in spec["forms"]["cpr_purchaserequest"]["main"]["tabs"]}
    lines = tabs["lines"]["sections"][0]["subgrid"]
    approvals = tabs["approvals"]["sections"][0]["subgrid"]
    assert lines["control"] == approvals["control"] == "Power Apps grid control"
    assert lines["enableEditing"] is True and approvals["enableEditing"] is False


def test_the_quick_view_shows_the_budget_of_the_selected_cost_centre(spec, model):
    budget = next(s for t in spec["forms"]["cpr_purchaserequest"]["main"]["tabs"] for s in t["sections"] if s["name"] == "budget")
    qv = budget["quickView"]
    assert qv["lookup"] in budget["fields"]
    assert model.column("cpr_purchaserequest", qv["lookup"])["type"] == "lookup"
    assert spec["forms"]["cpr_costcentre"]["quickView"]["name"] == qv["form"]
    assert {"cpr_remaining", "cpr_committed", "cpr_annualbudget"} <= set(spec["forms"]["cpr_costcentre"]["quickView"]["fields"])


def test_quick_create_forms_hold_every_required_column(spec, schema):
    tables = {t["logicalName"]: t for t in schema["tables"]}
    for table, forms in spec["forms"].items():
        qc = forms.get("quickCreate")
        if not qc:
            continue
        assert qc["enableQuickCreate"] is True
        required = {c["logicalName"] for c in tables[table]["columns"] if c.get("required")}
        primary = tables[table].get("primary")
        required |= {primary["logicalName"]} if primary else {"name"}
        assert required <= set(qc["fields"]), (table, required - set(qc["fields"]))


def test_no_computed_column_is_put_on_a_form_as_if_it_were_editable(spec, model):
    """Formula, rollup and autonumber columns are shown, never typed: they must not be on a quick create form."""
    for table, forms in spec["forms"].items():
        for f in forms.get("quickCreate", {}).get("fields", []):
            col = model.column(table, f)
            assert col is None or col["type"] not in {"formula", "rollup", "autonumber"}, (table, f)


def test_views_build_and_their_columns_exist(spec, model):
    for v in spec["views"]:
        for c, width in v["columns"]:
            assert known(model, spec, v["table"], c), (v["name"], c)
            assert 50 <= width <= 400
        build_hub.view_xml(model, v)   # raises on an unknown operator or label


def test_only_one_default_view_per_table(spec):
    defaults = [v["table"] for v in spec["views"] if v.get("default")]
    assert len(defaults) == len(set(defaults))


def test_the_requests_views_never_filter_on_a_computed_column(spec, model):
    for v in spec["views"]:
        if v["table"] != "cpr_purchaserequest":
            continue
        for attr, _, _ in v.get("filter", []):
            assert model.column(v["table"], attr)["type"] not in {"formula", "rollup"}, (v["name"], attr)


def test_the_gotcha_query_reads_the_iban_with_the_schema_value_for_active(spec, model):
    q = spec["gotcha"]["webApiCheck"]
    active = model.options(model.column("account", "cpr_onboardingstatus"))["Active"]
    assert "cpr_iban" in q and f"cpr_onboardingstatus eq {active}" in q and q.startswith("/api/data/v9.2/accounts?")


def test_the_choice_colours_come_from_the_brand_status_table(spec, brand, model):
    labels = set(model.options(model.column("cpr_purchaserequest", "cpr_status")))
    assert set(brand["status"]) == labels
    assert spec["choiceColours"]["cpr_purchaserequest.cpr_status"]["source"] == "brand.yaml status bg"
