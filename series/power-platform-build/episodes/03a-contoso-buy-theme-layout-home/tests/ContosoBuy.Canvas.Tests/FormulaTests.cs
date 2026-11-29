using YamlDotNet.Serialization;
using Xunit;

namespace ContosoBuy.Canvas.Tests;

/// <summary>App.Formulas: the brand record, the status colours, the signed-in user and the counts.</summary>
public class FormulaTests
{
    private static readonly CanvasSource Source = new(CanvasSource.AppDir);

    private static Dictionary<object, object?> Yaml(string file) =>
        (Dictionary<object, object?>)new DeserializerBuilder().Build().Deserialize<object>(
            File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "brand", file)))!;

    private static string Color(string file, string key) =>
        ((string)((Dictionary<object, object?>)Yaml(file)["colors"]!)[key]!).ToUpperInvariant();

    [Fact]
    public void Every_named_formula_binds_and_every_function_compiles()
    {
        var h = new Harness(Source);
        Assert.True(h.FunctionsResult.IsSuccess, string.Join("; ", h.FunctionsResult.Errors.Select(e => e.Message)));
        Assert.Equal(new[] { "StatusFill", "StatusText", "Money" },
            Source.Definitions().Where(d => d.Kind == CanvasSource.DefinitionKind.Function).Select(d => d.Name));
    }

    [Theory]
    [InlineData("Navy", "brand.yaml", "spaceNavy")]
    [InlineData("Panel", "brand.yaml", "codePanel")]
    [InlineData("Yellow", "brand.yaml", "mgYellow")]
    [InlineData("Blue", "brand.yaml", "mgBlue")]
    [InlineData("Muted", "brand.yaml", "muted")]
    [InlineData("White", "brand.yaml", "white")]
    [InlineData("Surface", "app-extras.yaml", "surface")]
    [InlineData("Danger", "app-extras.yaml", "danger")]
    public void The_brand_record_uses_the_shared_brand_colours(string field, string file, string key)
    {
        var h = new Harness(Source);
        Assert.Equal(Color(file, key), h.Hex($"Brand.{field}"));
    }

    [Fact]
    public void Every_status_chip_uses_the_fill_and_text_colour_of_the_brand_table()
    {
        var h = new Harness(Source);
        var status = (Dictionary<object, object?>)Yaml("brand.yaml")["status"]!;
        var labels = h.Labels("cpr_purchaserequest.cpr_status");
        Assert.Equal(labels.OrderBy(x => x), status.Keys.Cast<string>().OrderBy(x => x));
        foreach (var (label, pair) in status)
        {
            var p = (Dictionary<object, object?>)pair!;
            Assert.Equal(((string)p["bg"]!).ToUpperInvariant(), h.Hex($"StatusFill(\"{label}\")"));
            Assert.Equal(((string)p["fg"]!).ToUpperInvariant(), h.Hex($"StatusText(\"{label}\")"));
        }
    }

    [Fact]
    public void The_signed_in_user_sees_only_requests_where_they_are_the_requester()
    {
        var h = new Harness(Source);
        Assert.Equal("Alex Demo", h.Text("CurrentUser.'Full Name'"));
        Assert.Equal(48m, h.Number("CountRows(MyRequests)"));   // 38 from part 1B, 10 recent
        Assert.DoesNotContain("PR-01485", h.GalleryNumbers("All"));
        h.UserEmail = "sam.demo@contoso.com";
        h.Recalc();
        Assert.Equal(new[] { "PR-01486", "PR-01485" }, h.GalleryNumbers("All"));
    }

    [Fact]
    public void Open_means_still_with_the_requester_or_the_approvers_and_rejected_counts_as_open()
    {
        var h = new Harness(Source);
        Assert.Equal(8m, h.Number("OpenCount"));     // the ten add Draft, Submitted, Manager and Finance approval, Rejected; 1B adds 2 rejected, 1 submitted
        Assert.Equal(4m, h.Number("WaitingCount"));  // Submitted (2), Manager approval, Finance approval
    }

    [Fact]
    public void Every_status_is_in_exactly_one_tab()
    {
        var h = new Harness(Source);
        var all = h.Labels("cpr_purchaserequest.cpr_status");
        var grouped = new[] { "OpenStatuses", "ApprovedStatuses", "DoneStatuses" }
            .SelectMany(name => ((Microsoft.PowerFx.Types.TableValue)h.Eval(name)).Rows
                .Select(r => ((Microsoft.PowerFx.Types.OptionSetValue)r.Value.GetField("Value")).DisplayName)).ToList();
        Assert.Equal(all.OrderBy(x => x), grouped.OrderBy(x => x));
    }

    [Fact]
    public void The_cost_centre_card_reads_the_latest_requests_cost_centre()
    {
        var h = new Harness(Source);
        Assert.Equal("PR-01484", h.Text("LatestRequest.'Request number'"));
        Assert.Equal("OPS-LIS-01", h.Text("MyCostCentre.Code"));
    }

    [Theory]
    [InlineData(12400, "12,400 EUR")]
    [InlineData(75, "75 EUR")]
    [InlineData(0, "0 EUR")]
    [InlineData(-1250, "-1,250 EUR")]
    public void Money_formats_whole_euros_with_a_thousands_separator(decimal amount, string expected)
    {
        var h = new Harness(Source);
        Assert.Equal(expected, h.Text($"Money({amount})"));
    }
}
