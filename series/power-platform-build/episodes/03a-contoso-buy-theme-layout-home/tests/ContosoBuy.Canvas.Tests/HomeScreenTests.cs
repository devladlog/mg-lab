using Xunit;

namespace ContosoBuy.Canvas.Tests;

/// <summary>HomeScreen control properties evaluated against the sample requests: list, tabs, search, empty state, budget, layout.</summary>
public class HomeScreenTests
{
    private static readonly CanvasSource Source = new(CanvasSource.AppDir);

    [Fact]
    public void Open_lists_the_eight_open_requests_newest_first()
    {
        var h = new Harness(Source);
        var open = h.GalleryNumbers("Open");
        Assert.Equal(8, open.Count);
        Assert.Equal(new[] { "PR-01484", "PR-01483", "PR-01482", "PR-01481", "PR-01480" }, open.Take(5));   // the ten recent ones are on top
    }

    [Fact]
    public void Approved_and_done_and_all_split_the_rest()
    {
        var h = new Harness(Source);
        Assert.Equal(new[] { "PR-01479", "PR-01478" }, h.GalleryNumbers("Approved").Take(2));
        Assert.Equal(7, h.GalleryNumbers("Approved").Count);
        Assert.Equal(new[] { "PR-01476", "PR-01474", "PR-01470" }, h.GalleryNumbers("Done").Take(3));
        Assert.Equal(33, h.GalleryNumbers("Done").Count);
        Assert.Equal(48, h.GalleryNumbers("All").Count);
    }

    [Theory]
    // Part 3B: StartsWith on the number and the title (delegable in one Filter), so a search matches the start of either.
    [InlineData("All", "new laptop", new[] { "PR-01480" })]
    [InlineData("All", "NEW LAPTOP", new[] { "PR-01480" })]
    [InlineData("Open", "new laptop", new[] { "PR-01480" })]
    [InlineData("Approved", "new laptop", new string[0])]
    [InlineData("All", "laptop", new string[0])]
    [InlineData("All", "PR-0148", new[] { "PR-01484", "PR-01483", "PR-01482", "PR-01481", "PR-01480" })]
    [InlineData("Approved", "pressure washer", new[] { "PR-01478" })]
    public void Search_matches_the_number_or_the_title_inside_the_selected_tab(string tab, string search, string[] expected)
    {
        var h = new Harness(Source);
        Assert.Equal(expected, h.GalleryNumbers(tab, search));
    }

    [Fact]
    public void A_search_with_no_match_shows_the_empty_state_with_the_search_text()
    {
        var h = new Harness(Source);
        Assert.Empty(h.GalleryNumbers("Open", "forklift"));
        Assert.True(h.Bool(Source.Formula("conEmpty", "Visible")));
        Assert.Equal("Nothing matches \"forklift\" in Open.", h.Prop("lblEmpty", "Text"));
    }

    [Fact]
    public void An_empty_tab_without_search_says_so_and_the_empty_state_hides_while_refreshing()
    {
        var h = new Harness(Source);
        h.UserEmail = "sam.demo@contoso.com";
        h.Recalc();
        Assert.Empty(h.GalleryNumbers("Done"));
        Assert.Equal("No done requests yet.", h.Prop("lblEmpty", "Text"));
        h.Engine.UpdateVariable("isRefreshing", Microsoft.PowerFx.Types.FormulaValue.New(true));
        Assert.False(h.Bool(Source.Formula("conEmpty", "Visible")));
        Assert.True(h.Bool(Source.Formula("lblRefreshing", "Visible")));
    }

    [Fact]
    public void Show_all_resets_the_search_and_selects_the_all_tab()
    {
        var h = new Harness(Source);
        // Default is a record ({ Value: ... }): the Tab list 1.0.2 rejects a plain text (live Studio, part 3B), and with the
        // record Reset(tabStatus) really lands on All (filmed in part 3B).
        Assert.Equal("Open", h.Text(Source.Formula("tabStatus", "Default") + ".Value"));
        h.Run("btnClearFilters", "OnSelect");
        Assert.Equal(new[] { "Reset()", "Reset()" }, h.Calls);
        Assert.Equal("All", h.Text(Source.Formula("tabStatus", "Default") + ".Value"));
    }

    [Fact]
    public void Refresh_reloads_the_requests_and_ends_with_the_flag_cleared()
    {
        var h = new Harness(Source);
        h.Run("btnRefresh", "OnSelect");
        Assert.Equal(new[] { "Refresh()" }, h.Calls);
        Assert.False(h.Bool("isRefreshing"));
    }

    [Fact]
    public void The_greeting_uses_the_first_name_and_the_counts()
    {
        var h = new Harness(Source);
        Assert.Equal("Hello Alex. 8 open, 4 waiting for approval.", h.Prop("lblGreeting", "Text"));
    }

    [Fact]
    public void A_row_shows_number_total_needed_by_and_a_status_chip_with_a_spoken_label()
    {
        var h = new Harness(Source);
        h.SetThisItem("PR-01482");
        Assert.Equal("PR-01482", h.Prop("lblNumber", "Text"));
        Assert.Equal("10,400 EUR · needed by 10 Dec 2026", h.Prop("lblMeta", "Text"));
        Assert.Equal("Finance approval", h.Prop("badStatus", "Content"));
        Assert.Equal("Status Finance approval", h.Prop("badStatus", "AccessibleLabel"));
        Assert.Equal("#FFD600", h.Hex(Source.Formula("badStatus", "Fill")));
        Assert.Equal("#080814", h.Hex(Source.Formula("badStatus", "Color")));
    }

    [Fact]
    public void The_budget_card_shows_what_is_left_and_turns_red_when_overspent()
    {
        var h = new Harness(Source);
        Assert.Equal("Budget · OPS-LIS-01", h.Prop("lblBudgetTitle", "Text"));
        Assert.Equal("12,400 EUR left", h.Prop("lblBudgetRemaining", "Text"));
        Assert.Equal("of 180,000 EUR for Operations Lisbon", h.Prop("lblBudgetOf", "Text"));
        Assert.Equal("#FFD600", h.Hex(Source.Formula("lblBudgetRemaining", "Color")));
        h.SetRemaining(-1250m);
        Assert.Equal("-1,250 EUR left", h.Prop("lblBudgetRemaining", "Text"));
        Assert.Equal("#F87171", h.Hex(Source.Formula("lblBudgetRemaining", "Color")));
    }

    [Fact]
    public void A_user_with_no_requests_gets_no_budget_card()
    {
        var h = new Harness(Source);
        h.UserEmail = "nobody@contoso.com";
        h.Recalc();
        Assert.False(h.Bool(Source.Formula("conBudget", "Visible")));
    }

    [Theory]
    [InlineData(1, "Vertical", false)]
    [InlineData(2, "Horizontal", true)]
    [InlineData(3, "Horizontal", true)]
    public void The_body_stacks_on_a_phone_and_sits_side_by_side_from_medium(decimal size, string direction, bool buildLine)
    {
        var h = new Harness(Source);
        h.SetScreenSize(size);
        Assert.Equal(direction, h.Prop("conBody", "LayoutDirection"));
        Assert.Equal(buildLine, h.Bool(Source.Formula("lblBuild", "Visible")));
    }
}
