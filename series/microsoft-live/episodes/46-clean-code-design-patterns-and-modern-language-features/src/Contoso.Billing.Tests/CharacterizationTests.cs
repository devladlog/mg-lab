using Contoso.Billing.Legacy;

namespace Contoso.Billing.Tests;

// Pin what the legacy class does today, quirks included, before changing anything.
public class CharacterizationTests
{
    private static string Run(string tier, string country, decimal[] lines, int month)
    {
        var old = Console.Out;
        Console.SetOut(TextWriter.Null);
        try { return new InvoiceProcessor().Process(tier, country, lines, new DateTime(2026, month, 15)); }
        finally { Console.SetOut(old); }
    }

    [Theory]
    [InlineData("gold", "PT", 11, "1306.88")]
    [InlineData("gold", "PT", 12, "1301.88")]
    [InlineData("staff", "PT", 12, "1076.25")]
    [InlineData("bronze", "US", 11, "1250.00")]
    public void Legacy_totals_are_pinned(string tier, string country, int month, string expected) =>
        Assert.Equal(expected, Run(tier, country, [800m, 450m], month));

    [Fact]
    public void December_rebate_is_taken_after_vat()
    {
        // gold 1250: discount 15 % = 187.50, net 1062.50, VAT 23 % of 1062.50 = 244.375, then the rebate: 1057.50 + 244.375
        Assert.Equal("1301.88", Run("gold", "PT", [1250m], 12));
    }

    [Fact]
    public void Refactored_code_matches_the_golden_master() => Assert.Empty(Golden.Compare(2000));
}
