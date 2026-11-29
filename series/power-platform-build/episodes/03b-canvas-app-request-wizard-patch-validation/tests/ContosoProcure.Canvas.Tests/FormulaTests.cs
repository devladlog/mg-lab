using Xunit;

namespace ContosoProcure.Canvas.Tests;

/// <summary>The pure UDFs and named formulas of App.Formulas: thresholds, checks and notes.</summary>
public class FormulaTests
{
    private static Harness H() => SourceTests.NewHarness();

    [Fact]
    public void Thresholds_come_from_the_environment_variable_defaults()
    {
        var h = H();
        Assert.Equal(2500m, h.Number("ThreeQuoteThreshold"));
        Assert.Equal(10000m, h.Number("FinanceThreshold"));
    }

    [Fact]
    public void A_current_value_wins_over_the_default()
    {
        // Learn (environment variables overview): "A defined value is used even if a default value is also present."
        var h = H();
        h.SetCurrentValue("cpr_FinanceThreshold", "8000");
        Assert.Equal(8000m, h.Number("FinanceThreshold"));
        Assert.Equal(2500m, h.Number("ThreeQuoteThreshold"));
    }

    [Theory]
    [InlineData(null, "Pick the date you need it by.")]
    [InlineData("2026-12-06", "The needed-by date is in the past.")]
    [InlineData("2026-12-07", "")]
    [InlineData("2027-01-15", "")]
    public void Needed_by_cannot_be_blank_or_in_the_past(string? date, string expected)
    {
        var arg = date == null ? "Blank()" : $"DateValue(\"{date}\")";
        Assert.Equal(expected, H().Text($"NeededByProblem({arg})"));
    }

    [Theory]
    [InlineData("Too short", 100, false, "Say why you need it (at least 20 characters).")]
    [InlineData("   Twenty characters ok   ", 100, false, "")]
    [InlineData("The Porto crew needs these for the new site.", 2500, true, "")]          // at the threshold: not above it
    [InlineData("The Porto crew needs these for the new site.", 2501, true, "Above 2,500 EUR a sole-source request needs at least 60 characters of justification.")]
    [InlineData("The Porto crew needs these for the new site.", 9000, false, "")]          // not sole source: procurement gets quotes
    public void Justification_rules_follow_the_three_quote_threshold(string text, int total, bool soleSource, string expected) =>
        Assert.Equal(expected, H().Text($"JustificationProblem(\"{text}\", {total}, {(soleSource ? "true" : "false")})"));

    [Theory]
    [InlineData(0, 0, true, "Add at least one item to the cart.")]
    [InlineData(1, 0, true, "The total must be more than zero.")]
    [InlineData(2, 380, false, "Pick the cost centre that pays for it.")]
    [InlineData(2, 380, true, "")]
    public void ValidateRequest_reports_the_first_problem(int lines, int total, bool hasCentre, string expected) =>
        Assert.Equal(expected, H().Text(
            $"ValidateRequest({lines}, {total}, {(hasCentre ? "true" : "false")}, DateValue(\"2026-12-21\"), \"Replacing worn helmets for the crew\", false)"));

    [Fact]
    public void ValidateRequest_passes_on_date_and_justification_problems_word_for_word()
    {
        var h = H();
        Assert.Equal("The needed-by date is in the past.",
            h.Text("ValidateRequest(1, 50, true, DateValue(\"2026-11-30\"), \"Replacing worn helmets for the crew\", false)"));
        Assert.Equal("Say why you need it (at least 20 characters).", h.Text("ValidateRequest(1, 50, true, DateValue(\"2026-12-21\"), \"helmets\", false)"));
    }

    [Theory]
    [InlineData(380, 3100, "")]
    [InlineData(3100, 3100, "")]
    [InlineData(12400, 3100, "Over budget by 9,300 EUR: the cost centre has 3,100 EUR left. You can still submit; your approvers will see it.")]
    public void BudgetNote_warns_but_does_not_block(int total, int remaining, string expected) =>
        Assert.Equal(expected, H().Text($"BudgetNote({total}, {remaining})"));

    [Fact]
    public void BudgetNote_is_silent_until_a_cost_centre_is_picked() => Assert.Equal("", H().Text("BudgetNote(500, Blank())"));

    [Theory]
    [InlineData(9999, false, "Your manager approves this. Procurement asks three suppliers for quotes.")]
    [InlineData(10000, false, "Your manager and Finance approve this (10,000 EUR or more). Procurement asks three suppliers for quotes.")]
    [InlineData(12400, true, "Your manager and Finance approve this (10,000 EUR or more).")]
    [InlineData(380, false, "Your manager approves this.")]
    public void ApprovalNote_matches_the_flow_route(int total, bool soleSource, string expected) =>
        Assert.Equal(expected, H().Text($"ApprovalNote({total}, {(soleSource ? "true" : "false")})"));

    [Fact]
    public void DuplicateNote_finds_my_own_line_from_ten_days_ago()
    {
        var h = H();
        var id = Harness.Id(41);   // Safety helmet, class E: Alex asked for 6 ten days ago (PR-01493)
        Assert.Equal("Safety helmet, class E: you asked for this on 27 Nov (PR-01493).",
            h.Text($"DuplicateNote(GUID(\"{id}\"), \"Safety helmet, class E\")"));
    }

    [Fact]
    public void DuplicateNote_ignores_lines_older_than_14_days_and_other_peoples_lines()
    {
        var h = H();
        Assert.Equal("", h.Text($"DuplicateNote(GUID(\"{Harness.Id(45)}\"), \"Cordless drill 18 V\")"));   // Alex, 20 days ago
        Assert.Equal("", h.Text($"DuplicateNote(GUID(\"{Harness.Id(42)}\"), \"Cut-resistant gloves\")"));  // Sam's line, 3 days ago
        h.UserEmail = Harness.SamEmail;
        h.Recalc();
        Assert.Equal("Cut-resistant gloves: you asked for this on 4 Dec (PR-01495).", h.Text($"DuplicateNote(GUID(\"{Harness.Id(42)}\"), \"Cut-resistant gloves\")"));
    }

    [Fact]
    public void RecentCutoff_is_fourteen_days_before_now() =>
        Assert.Equal("2026-11-23 09:00", H().Text("Text(RecentCutoff, \"yyyy-mm-dd hh:mm\")"));
}
