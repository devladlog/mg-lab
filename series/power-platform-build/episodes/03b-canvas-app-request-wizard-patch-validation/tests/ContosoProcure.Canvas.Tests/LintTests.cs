using System.Text.RegularExpressions;
using Xunit;

namespace ContosoProcure.Canvas.Tests;

/// <summary>
/// Static checks for what the interpreter can't prove: delegation to Dataverse. The rules are Learn's lists (Delegation
/// overview; Dataverse delegable functions and operations): inside a query on a Dataverse table, no Text() cast of a column,
/// no Len/Trim/DateDiff on a column, no IsBlank on a choice column, and no aggregate over the 1,500 requests in the app.
/// </summary>
public class LintTests
{
    private static readonly CanvasSource App = SourceTests.AppSource;
    private static readonly string[] DataverseTables = ["'Catalog items'", "'Purchase request lines'", "'Purchase requests'", "'Cost centres'"];

    /// <summary>Every Filter/Search/LookUp/CountIf over a Dataverse table, from the screens and App.Formulas.</summary>
    private static IEnumerable<(string Where, string Query)> Queries()
    {
        var sources = App.Controls.Values.SelectMany(c => c.Properties.Select(p => ($"{c.Name}.{p.Key}", p.Value)))
            .Append(("App.Formulas", App.AppProperties["Formulas"]));
        foreach (var (where, text) in sources)
            foreach (Match m in Regex.Matches(text, @"\b(Filter|Search|LookUp|CountIf)\(\s*('[^']+')"))
                if (DataverseTables.Contains(m.Groups[2].Value))
                    yield return (where, Balanced(text, m.Index + m.Groups[1].Length));
    }

    private static string Balanced(string text, int open)
    {
        var depth = 0;
        for (var i = open; i < text.Length; i++)
        {
            if (text[i] == '(') depth++;
            else if (text[i] == ')' && --depth == 0) return text[open..(i + 1)];
        }
        throw new FormatException("unbalanced");
    }

    [Fact]
    public void The_app_has_the_queries_this_part_is_about() =>
        Assert.True(Queries().Count() >= 5, string.Join("\n", Queries()));

    [Fact]
    public void No_query_casts_or_measures_a_column()
    {
        foreach (var (where, q) in Queries())
            Assert.False(Regex.IsMatch(q, @"\b(Text|Len|Trim|TrimEnds|DateDiff|Value)\("), $"{where}: not delegable to Dataverse: {q}");
    }

    [Fact]
    public void No_query_tests_a_choice_column_for_blank()
    {
        foreach (var (where, q) in Queries())
            Assert.False(Regex.IsMatch(q, @"IsBlank\(\s*(Category|cpr_status|Priority|Site)\s*\)"), $"{where}: IsBlank on a choice isn't delegable: {q}");
    }

    [Fact]
    public void The_catalog_chooses_between_two_queries_instead_of_testing_the_variable_inside_one()
    {
        var items = App.Formula("galCatalog", "Items");
        Assert.StartsWith("If(", items.Trim());
        Assert.DoesNotContain("IsBlank(selectedCategory) ||", items);
    }

    [Fact]
    public void Money_is_never_summed_over_Dataverse_rows_in_the_app()
    {
        // Learn: an aggregate over a non-delegable expression only sees the first rows. Budget comes from the cost centre's
        // Remaining column instead, computed by Dataverse. The only Sum in the app is over the local cart collection.
        foreach (Match m in Regex.Matches(App.AppProperties["Formulas"] + string.Concat(App.Controls.Values.SelectMany(c => c.Properties.Values)), @"\bSum\(\s*([^,]+),"))
            Assert.Equal("cart", m.Groups[1].Value.Trim());
    }

    [Fact]
    public void The_shipped_duplicate_check_compares_with_a_constant_cutoff()
    {
        var f = App.AppProperties["Formulas"];
        Assert.Contains("'Created On' >= RecentCutoff", f);
        Assert.DoesNotContain("DateDiff(", f);
        var snippet = File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "app", "snippets", "duplicate-check-not-delegable.fx"));
        Assert.Contains("DateDiff('Created On', Now(), TimeUnit.Days) <= 14", snippet);   // the version typed first, then replaced
    }

    [Fact]
    public void The_lines_are_written_one_Patch_per_line_so_a_failed_line_reaches_IfError()
    {
        // Live Studio, 24 Nov 2026: the single Collect plus a count of the lines rolled back every save in the published app.
        var f = App.AppProperties["Formulas"];
        Assert.Contains("ForAll(cart As line, Patch('Purchase request lines', Defaults('Purchase request lines'), {", f);
        Assert.DoesNotContain("Collect('Purchase request lines'", f);
        Assert.DoesNotContain("CountIf('Purchase request lines'", f);
        var snippet = File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "app", "snippets", "lines-loop-patch.fx"));
        Assert.Contains("Patch('Purchase request lines', Defaults('Purchase request lines'), {", snippet);
    }

    [Fact]
    public void The_header_is_saved_as_a_draft_before_its_lines_and_submitted_last()
    {
        var f = App.AppProperties["Formulas"];
        var header = f.IndexOf("Patch('Purchase requests', Defaults('Purchase requests')", StringComparison.Ordinal);
        var lines = f.IndexOf("Patch('Purchase request lines'", StringComparison.Ordinal);
        var draft = f.IndexOf("cpr_status: 'Status (Purchase requests)'.Draft", StringComparison.Ordinal);
        Assert.True(header >= 0 && lines > header && draft > header && draft < lines);
        Assert.Contains("cpr_status: 'Status (Purchase requests)'.Submitted", f);
        Assert.DoesNotContain("Collect('Purchase requests'", f);   // Collect returns the table, not the new row
    }

    [Fact]
    public void Every_input_has_an_accessible_label()
    {
        var inputs = App.Controls.Values.Where(c => c.Type.StartsWith("Modern") && !c.Type.StartsWith("ModernText@"));
        foreach (var c in inputs.Where(c => c.Type != "ModernTextInput@1.0.0" || true))
            Assert.True(c.Properties.ContainsKey("AccessibleLabel"), $"{c.Name} has no AccessibleLabel");
    }

    [Fact]
    public void Yellow_is_a_fill_with_navy_text_never_text_on_white()
    {
        // MG brand rule (plan section 2.1): #FFD600 on white fails 4.5:1; navy text on yellow passes.
        foreach (var c in App.Controls.Values)
        {
            if (c.Properties.TryGetValue("Color", out var color) && color.Contains("Brand.Yellow"))
                Assert.True(c.Owner.Length > 0 && (c.Parent?.Contains("Header") ?? false), $"{c.Name}: yellow text is only allowed on the navy header");
            if (c.Properties.TryGetValue("BasePaletteColor", out var p) && p.Contains("Brand.Yellow"))
                Assert.Equal("=Brand.Navy", c.Properties["Color"]);
        }
    }

    [Theory]
    [InlineData("#080814", "#FFD600")]
    [InlineData("#080814", "#FFFFFF")]
    [InlineData("#B91C1C", "#FFFFFF")]
    [InlineData("#080814", "#F5F6FA")]
    public void Text_colour_pairs_reach_4_5_to_1(string fg, string bg) => Assert.True(Contrast(fg, bg) >= 4.5, $"{fg} on {bg}: {Contrast(fg, bg):F2}");

    private static double Contrast(string a, string b)
    {
        static double L(string hex)
        {
            double C(int i) { var v = Convert.ToInt32(hex.Substring(1 + 2 * i, 2), 16) / 255.0; return v <= 0.03928 ? v / 12.92 : Math.Pow((v + 0.055) / 1.055, 2.4); }
            return 0.2126 * C(0) + 0.7152 * C(1) + 0.0722 * C(2);
        }
        var (l1, l2) = (L(a), L(b));
        return (Math.Max(l1, l2) + 0.05) / (Math.Min(l1, l2) + 0.05);
    }
}
