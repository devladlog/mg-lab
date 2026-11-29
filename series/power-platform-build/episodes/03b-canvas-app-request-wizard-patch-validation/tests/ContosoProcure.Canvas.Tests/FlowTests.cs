using Microsoft.PowerFx.Types;
using Xunit;

namespace ContosoProcure.Canvas.Tests;

/// <summary>What the screens do: the catalog query, the cart, and the two writes, on in-memory Dataverse-shaped tables.</summary>
public class FlowTests
{
    private static Harness H() => SourceTests.NewHarness();

    private static string[] CatalogSkus(Harness h) =>
        ((TableValue)h.Eval(SourceTests.AppSource.Formula("galCatalog", "Items"))).Rows.Select(r => Harness.Field(r.Value, "cpr_sku")).OrderBy(x => x).ToArray();

    // ---- catalog ---------------------------------------------------------------------------------------------------------

    [Fact]
    public void The_catalog_shows_active_items_only()
    {
        Assert.Equal(new[] { "ITH-0007", "PPE-0001", "PPE-0002", "PPE-0014", "TLS-0003" }, CatalogSkus(H()));   // TLS-0099 is retired
    }

    [Fact]
    public void A_category_pill_filters_and_a_second_tap_clears_it()
    {
        var h = H();
        h.SetThisItem(FormulaValue.NewRecordFromFields(new NamedValue("Value", h.Option("cpr_category", "Safety and PPE"))));
        h.Run("btnCategory", "OnSelect");
        h.SetThisItem(null);
        Assert.Equal(new[] { "PPE-0001", "PPE-0002", "PPE-0014" }, CatalogSkus(h));
        h.SetThisItem(FormulaValue.NewRecordFromFields(new NamedValue("Value", h.Option("cpr_category", "Safety and PPE"))));
        h.Run("btnCategory", "OnSelect");
        h.SetThisItem(null);
        Assert.Equal(5, CatalogSkus(h).Length);
    }

    [Theory]
    [InlineData("helmet", new[] { "PPE-0001" })]
    [InlineData("PPE-001", new[] { "PPE-0014" })]
    [InlineData("dock", new[] { "ITH-0007" })]
    public void Search_looks_in_name_and_sku(string text, string[] expected)
    {
        var h = H();
        h.SetControl("txtCatalogSearch", ("Text", FormulaValue.New(text)));
        Assert.Equal(expected, CatalogSkus(h));
    }

    // ---- cart ------------------------------------------------------------------------------------------------------------

    [Fact]
    public void Add_puts_one_in_the_cart_and_a_second_tap_adds_one_more()
    {
        var h = H();
        h.AddToCart("PPE-0001");
        h.AddToCart("PPE-0001");
        h.AddToCart("PPE-0002");
        Assert.Equal(2, h.CartRows.Count);
        Assert.Equal("2", Harness.Field(h.CartRows[0], "Quantity"));
        Assert.Equal(3m, h.Number("CartCount"));
        Assert.Equal(43.2m, h.Number("CartTotal"));   // 2 x 18.50 + 1 x 6.20
    }

    [Fact]
    public void The_card_says_how_many_are_already_in_the_cart()
    {
        var h = H();
        h.AddToCart("PPE-0001", 3);
        h.SetThisItem(h.CatalogItem("PPE-0001"));
        Assert.Equal("3 in cart", h.Text(SourceTests.AppSource.Formula("lblInCart", "Text")));
        h.SetThisItem(h.CatalogItem("PPE-0002"));
        Assert.Equal("", h.Text(SourceTests.AppSource.Formula("lblInCart", "Text")));
    }

    [Fact]
    public void Quantity_changes_and_remove_work_on_the_cart_line()
    {
        var h = H();
        h.AddToCart("PPE-0014");
        h.AddToCart("PPE-0001");
        h.SetThisItem(h.CartRows[0]);
        h.SetSelf(value: 8);
        h.Run("numQuantity", "OnChange");
        Assert.Equal(12418.5m, h.Number("CartTotal"));   // 8 x 1,550 + 18.50
        h.SetThisItem(h.CartRows[1]);
        h.Run("btnRemoveLine", "OnSelect");
        h.SetThisItem(null);
        Assert.Single(h.CartRows);
        Assert.Equal(12400m, h.Number("CartTotal"));
    }

    // ---- request screen --------------------------------------------------------------------------------------------------

    private static void FillDetails(Harness h, string code = "OPS-POR-01", string justification = "Gas detectors for the Porto maintenance crew, confined spaces.")
    {
        h.PickCostCentre(code);
        h.SetControl("txtJustification", ("Text", FormulaValue.New(justification)));
        h.Recalc();
    }

    [Fact]
    public void RequestProblem_follows_the_controls()
    {
        var h = H();
        Assert.Equal("Add at least one item to the cart.", h.Text("RequestProblem"));
        h.AddToCart("PPE-0001");
        Assert.Equal("Pick the cost centre that pays for it.", h.Text("RequestProblem"));
        FillDetails(h);
        Assert.Equal("", h.Text("RequestProblem"));
    }

    [Fact]
    public void The_budget_and_route_notes_use_the_picked_cost_centre()
    {
        var h = H();
        h.AddToCart("PPE-0014", 8);
        FillDetails(h);
        Assert.StartsWith("Over budget by 9,300 EUR", h.Text(SourceTests.AppSource.Formula("lblBudget", "Text")));
        Assert.Equal("Your manager and Finance approve this (10,000 EUR or more). Procurement asks three suppliers for quotes.",
            h.Text(SourceTests.AppSource.Formula("lblRoute", "Text")));
    }

    [Fact]
    public void The_duplicate_label_lists_only_the_lines_requested_recently()
    {
        var h = H();
        h.AddToCart("PPE-0001");
        h.AddToCart("TLS-0003");
        Assert.Equal("Safety helmet, class E: you asked for this on 27 Nov (PR-01493).", h.Text(SourceTests.AppSource.Formula("lblDuplicates", "Text")));
    }

    [Fact]
    public void Save_draft_writes_the_header_then_all_lines_and_empties_the_cart()
    {
        var h = H();
        h.AddToCart("PPE-0014", 8);
        h.AddToCart("PPE-0001", 2);
        FillDetails(h);
        Assert.True(h.Bool("SaveRequest(\"OPS-POR-01\", DateValue(\"2026-12-21\"), \"Gas detectors for the Porto maintenance crew, confined spaces.\", \"High\", false, false)"));

        var header = h.Rows("cpr_purchaserequest").Single(r => Harness.Field(r, "cpr_requestnumber") == "PR-01501");
        Assert.Equal("Draft", Harness.Field(header, "cpr_status"));
        Assert.Equal("Four-gas detector and 1 more", Harness.Field(header, "cpr_title"));
        Assert.Equal("High", Harness.Field(header, "cpr_priority"));
        Assert.Equal("Safety and PPE", Harness.Field(header, "cpr_category"));
        Assert.Equal("Porto", Harness.Field(header, "cpr_site"));
        Assert.Equal("Alex Demo", Harness.Field(header, "cpr_requestedby"));
        Assert.Equal("1", Harness.Field(header, "cpr_revision"));
        Assert.Equal("", Harness.Field(header, "cpr_submittedon"));

        var lines = h.Rows("cpr_purchaserequestline").Where(l => l.GetField("cpr_purchaserequestid") is RecordValue p
            && Harness.Field(p, "cpr_requestnumber") == "PR-01501").ToList();
        Assert.Equal(new[] { "Four-gas detector:8:1550", "Safety helmet, class E:2:18.5" },
            lines.Select(l => $"{Harness.Field(l, "cpr_name")}:{Harness.Field(l, "cpr_quantity")}:{Harness.Field(l, "cpr_unitprice")}").OrderBy(x => x));
        Assert.Empty(h.CartRows);
        Assert.Contains("Notify(Success): PR-01501 is saved as a draft.", h.Calls);
    }

    [Fact]
    public void Submit_saves_as_draft_first_then_moves_the_status_to_submitted()
    {
        var h = H();
        h.AddToCart("PPE-0001", 4);
        FillDetails(h, "OPS-LIS-01", "Replacing four cracked helmets on the Lisbon crew.");
        Assert.True(h.Bool("SaveRequest(\"OPS-LIS-01\", DateValue(\"2026-12-21\"), \"Replacing four cracked helmets on the Lisbon crew.\", \"Normal\", false, true)"));
        var header = h.Rows("cpr_purchaserequest").Single(r => Harness.Field(r, "cpr_requestnumber") == "PR-01501");
        Assert.Equal("Submitted", Harness.Field(header, "cpr_status"));
        Assert.Equal("2026-12-07 09:00", Harness.Field(header, "cpr_submittedon"));
        Assert.Equal("PR-01501", h.Text("lastRequestNumber"));
        Assert.Contains("Notify(Success): PR-01501 is submitted for approval.", h.Calls);
    }

    [Fact]
    public void An_IT_line_makes_the_whole_request_IT_so_the_IT_review_runs()
    {
        var h = H();
        h.AddToCart("PPE-0014", 2);   // 3,100 EUR of safety kit
        h.AddToCart("ITH-0007");      // 285 EUR docking station
        FillDetails(h, "IT-CEN-01", "Two detectors and a dock for the new site office.");
        Assert.True(h.Bool("SaveRequest(\"IT-CEN-01\", DateValue(\"2026-12-21\"), \"Two detectors and a dock for the new site office.\", \"Normal\", false, false)"));
        Assert.Equal("IT hardware", Harness.Field(h.Rows("cpr_purchaserequest").Last(), "cpr_category"));
    }

    [Fact]
    public void An_invalid_request_writes_nothing_and_says_why()
    {
        var h = H();
        h.AddToCart("PPE-0001");
        var before = h.Rows("cpr_purchaserequest").Count;
        Assert.False(h.Bool("SaveRequest(\"OPS-LIS-01\", DateValue(\"2026-12-21\"), \"short\", \"Normal\", false, true)"));
        Assert.Equal(before, h.Rows("cpr_purchaserequest").Count);
        Assert.Contains("Notify(Warning): Say why you need it (at least 20 characters).", h.Calls);
        Assert.Single(h.CartRows);   // the cart is kept so Alex can fix it
    }

    [Fact]
    public void If_the_lines_fail_the_header_is_removed_so_no_empty_request_is_left()
    {
        var h = H();
        h.AddToCart("PPE-0001", 2);
        h.MakeFailing("cpr_purchaserequestline", "You don't have Create permission on Purchase request lines.");
        var before = h.Rows("cpr_purchaserequest").Count;
        Assert.False(h.Bool("SaveRequest(\"OPS-LIS-01\", DateValue(\"2026-12-21\"), \"Replacing two cracked helmets on the crew.\", \"Normal\", false, true)"));
        Assert.Equal(before, h.Rows("cpr_purchaserequest").Count);
        // One Patch per line (ForAll): the failed line reaches IfError, which removes the header.
        Assert.Contains(h.Calls, c => c.StartsWith("Notify(Error): Couldn't save every line, so nothing was kept:"));
        Assert.DoesNotContain(h.Calls, c => c.Contains("submitted"));
        Assert.Single(h.CartRows);
    }

    [Fact]
    public void A_partly_saved_set_of_lines_goes_with_its_header()
    {
        var h = H();
        h.AddToCart("PPE-0001");
        h.AddToCart("PPE-0002");
        // Lines table that takes the first row and refuses the rest: the header and the one saved line must both go.
        h.MakePartlyFailing("cpr_purchaserequestline", allow: 1);
        var before = (Requests: h.Rows("cpr_purchaserequest").Count, Lines: h.Rows("cpr_purchaserequestline").Count);
        Assert.False(h.Bool("SaveRequest(\"OPS-LIS-01\", DateValue(\"2026-12-21\"), \"Helmets and gloves for the new apprentices.\", \"Normal\", false, true)"));
        Assert.Equal(before, (h.Rows("cpr_purchaserequest").Count, h.Rows("cpr_purchaserequestline").Count));
    }

    [Fact]
    public void If_the_header_fails_nothing_else_runs()
    {
        var h = H();
        h.AddToCart("PPE-0001");
        h.MakeFailing("cpr_purchaserequest", "You don't have Create permission on Purchase requests.");
        Assert.False(h.Bool("SaveRequest(\"OPS-LIS-01\", DateValue(\"2026-12-21\"), \"Replacing a cracked helmet on the crew.\", \"Normal\", false, false)"));
        Assert.Contains(h.Calls, c => c.StartsWith("Notify(Error): Couldn't save the request:"));
        Assert.Equal(3, h.Rows("cpr_purchaserequestline").Count);
    }

    [Fact]
    public void The_submit_button_shows_errors_and_stays_on_the_screen_when_something_is_missing()
    {
        var h = H();
        h.AddToCart("PPE-0001");
        h.Run("btnSubmit", "OnSelect");
        Assert.True(h.Bool("showErrors"));
        Assert.DoesNotContain(h.Calls, c => c.StartsWith("Navigate"));
        Assert.Equal("ValidationState.Error", "ValidationState." + h.Text(SourceTests.AppSource.Formula("cmbCostCentre", "ValidationState")));
    }

    [Fact]
    public void The_submit_button_saves_submits_and_goes_home()
    {
        var h = H();
        h.AddToCart("PPE-0001", 3);
        FillDetails(h, "OPS-LIS-01", "Three helmets for the new apprentices in Lisbon.");
        h.Run("btnSubmit", "OnSelect");
        Assert.Equal("Submitted", Harness.Field(h.Rows("cpr_purchaserequest").Last(), "cpr_status"));
        Assert.Equal("Navigate(HomeScreen, UnCover)", h.Calls.Last());
        Assert.False(h.Bool("showErrors"));
    }
}
