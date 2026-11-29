using System.Text.RegularExpressions;
using Json.Schema;
using YamlDotNet.Serialization;
using Xunit;

namespace ContosoBuy.Canvas.Tests;

/// <summary>The pa.yaml files against Microsoft's schema, naming, accessibility, delegation hygiene and brand discipline.</summary>
public class SourceTests
{
    private static readonly CanvasSource Source = new(CanvasSource.AppDir);

    // The published schema's code-component pattern has an unbalanced group (same note as powerapps episodes 3 to 12): it is
    // patched in memory only, and a test fails once upstream fixes it so the patch can go.
    private const string BrokenPattern = "^([a-zA-Z][a-zA-Z0-9]{1,7})_)?";
    private const string FixedPattern = "^(([a-zA-Z][a-zA-Z0-9]{1,7})_)?";

    private static JsonSchema Schema()
    {
        var yaml = CanvasSource.YamlReader().Deserialize<object?>(
            File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "tests", "schema", "pa.schema.yaml")));
        return JsonSchema.FromText(CanvasSource.ToJson(yaml)!.ToJsonString().Replace(BrokenPattern, FixedPattern));
    }

    [Fact]
    public void Upstream_schema_still_has_the_broken_code_component_pattern()
    {
        Assert.Contains(BrokenPattern, File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "tests", "schema", "pa.schema.yaml")));
    }

    [Fact]
    public void Every_pa_yaml_file_validates_against_the_pa_yaml_v3_schema()
    {
        var schema = Schema();
        foreach (var (file, doc) in Source.Documents)
        {
            var result = schema.Evaluate(CanvasSource.ToJson(doc), new EvaluationOptions { OutputFormat = OutputFormat.List });
            Assert.True(result.IsValid, file + ": " + string.Join("; ", (result.Details ?? []).Where(d => d.HasErrors)
                .SelectMany(d => d.Errors!.Select(e => $"{d.InstanceLocation} {e.Value}"))));
        }
    }

    [Fact]
    public void Control_names_are_unique_and_use_the_type_prefixes()
    {
        Assert.Empty(Source.DuplicateNames);
        var prefixes = new Dictionary<string, string>
        {
            ["GroupContainer"] = "con", ["ModernText@1.0.0"] = "lbl", ["ModernButton@1.0.0"] = "btn", ["ModernTextInput@1.0.0"] = "txt",
            ["ModernTabList@1.0.0"] = "tab", ["Gallery"] = "gal", ["ModernBadge@1.0.0"] = "bad",
        };
        foreach (var c in Source.Controls.Values)
        {
            Assert.True(prefixes.ContainsKey(c.Type), $"{c.Name}: unexpected control type {c.Type}");
            Assert.StartsWith(prefixes[c.Type], c.Name);
        }
    }

    [Fact]
    public void Only_modern_controls_are_used_besides_containers_and_the_gallery()
    {
        Assert.DoesNotContain(Source.Controls.Values, c => c.Type.StartsWith("Classic/") || c.Type == "Label");
    }

    [Fact]
    public void Every_control_a_person_can_reach_has_an_accessible_label()
    {
        var reachable = new[] { "ModernButton@1.0.0", "ModernTextInput@1.0.0", "ModernTabList@1.0.0", "Gallery", "ModernBadge@1.0.0" };
        foreach (var c in Source.Controls.Values.Where(c => reachable.Contains(c.Type)))
            Assert.True(c.Properties.ContainsKey("AccessibleLabel"), $"{c.Name} has no AccessibleLabel");
    }

    [Fact]
    public void Every_formula_property_starts_with_an_equals_sign()
    {
        foreach (var c in Source.Controls.Values)
            foreach (var (prop, value) in c.Properties)
                Assert.True(value.StartsWith('='), $"{c.Name}.{prop}");
    }

    // Learn, "Power Apps delegable functions and operations for Dataverse": no Len/Trim on text, no casting with Text(column),
    // FirstN isn't supported. AddColumns/ForAll/Distinct would pull rows to the device first.
    private static readonly Regex NotDelegable = new(@"\b(Len|Trim|TrimEnds|FirstN|LastN|AddColumns|ForAll|Distinct|ShowColumns|DropColumns)\s*\(|Text\(\s*cpr_", RegexOptions.Compiled);

    [Fact]
    public void Data_formulas_over_purchase_requests_use_only_delegable_building_blocks()
    {
        var formulas = new List<(string Where, string Text)> { ("galRequests.Items", Source.Formula("galRequests", "Items")) };
        formulas.AddRange(Source.Definitions().Where(d => d.Name is "MyRequests" or "OpenCount" or "WaitingCount" or "LatestRequest")
            .Select(d => (d.Name, d.Expression)));
        foreach (var (where, text) in formulas)
            Assert.False(NotDelegable.IsMatch(text), $"{where}: {NotDelegable.Match(text).Value}");
        Assert.Contains("cpr_status in TabStatuses", Source.Formula("galRequests", "Items"));
        Assert.Contains("\"Open\", OpenStatuses", Source.Definitions().Single(d => d.Name == "TabStatuses").Expression);
    }

    [Fact]
    public void Search_on_the_list_waits_for_typing_to_pause()
    {
        // Every keystroke would send a new Dataverse query; Delayed waits for a short pause (Learn: Text input, TriggerOutput).
        Assert.Equal("=TriggerOutput.Delayed", Source.Controls["txtSearch"].Properties["TriggerOutput"]);
    }

    [Fact]
    public void Every_hex_colour_in_the_app_is_a_brand_token_or_a_status_colour()
    {
        var tokens = (File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "brand", "brand.yaml")) +
            File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "brand", "app-extras.yaml"))).ToUpperInvariant();
        var all = string.Join("\n", Source.Documents.Keys.Select(k => File.ReadAllText(Path.Combine(CanvasSource.AppDir, k))));
        foreach (Match m in Regex.Matches(all, "#[0-9A-Fa-f]{6}"))
            Assert.Contains($"\"{m.Value.ToUpperInvariant()}\"", tokens);
    }

    [Fact]
    public void The_theme_yaml_has_the_properties_learn_requires_and_only_known_override_slots()
    {
        var yaml = (Dictionary<object, object?>)new DeserializerBuilder().Build().Deserialize<object>(
            File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "brand", "mg-lab.theme.yaml")))!;
        var themes = (Dictionary<object, object?>)yaml["Themes"]!;
        var theme = (Dictionary<object, object?>)themes["MG Lab"]!;
        foreach (var key in new[] { "Font", "BasePaletteColor", "HueTorsion", "Vibrancy" }) Assert.True(theme.ContainsKey(key), key);
        Assert.Equal("#3B82F6", theme["BasePaletteColor"]);
        foreach (var k in new[] { "HueTorsion", "Vibrancy" }) Assert.InRange(int.Parse((string)theme[k]!), -100, 100);
        var slots = new[] { "Lighter30", "Lighter20", "Lighter10", "Base", "Darker10", "Darker20", "Darker30", "Darker40" };
        foreach (var slot in ((Dictionary<object, object?>)theme["ColorOverrides"]!).Keys) Assert.Contains((string)slot, slots);
    }
}

/// <summary>The delegation demo: the first attempt and the fix return the same rows here, and only the fix is delegable.</summary>
public class DelegationDemoTests
{
    private static readonly CanvasSource Source = new(CanvasSource.AppDir);

    private static string Fx(string name) => string.Join("\n", File.ReadAllLines(
        Path.Combine(CanvasSource.EpisodeDir, "src", "app", "delegation", name)).Where(l => !l.TrimStart().StartsWith("//")));

    private static readonly Regex Cast = new(@"Text\(\s*cpr_", RegexOptions.Compiled);

    [Fact]
    public void The_first_attempt_casts_the_column_and_the_fix_does_not()
    {
        Assert.Matches(Cast, Fx("open-tab.before.fx"));
        Assert.DoesNotMatch(Cast, Fx("open-tab.after.fx"));
        // Part 3B folded the fixed Open filter into TabStatuses: the gallery tests `cpr_status in TabStatuses`.
        Assert.Contains("cpr_status in OpenStatuses", Fx("open-tab.after.fx"));
        Assert.Contains("cpr_status in TabStatuses", Source.Formula("galRequests", "Items"));
    }

    [Fact]
    public void Both_versions_return_the_same_eight_rows_on_the_sample_data()
    {
        var h = new Harness(Source);
        string Numbers(string fx) => string.Join(",", ((Microsoft.PowerFx.Types.TableValue)h.Eval(fx)).Rows
            .Select(r => Harness.Field(r.Value, "cpr_requestnumber")).OrderBy(x => x));
        Assert.Equal(Numbers(Fx("open-tab.after.fx")), Numbers(Fx("open-tab.before.fx")));
        Assert.Equal(8, Numbers(Fx("open-tab.after.fx")).Split(',').Length);
        Assert.EndsWith("PR-01480,PR-01481,PR-01482,PR-01483,PR-01484", Numbers(Fx("open-tab.after.fx")));
    }
}
