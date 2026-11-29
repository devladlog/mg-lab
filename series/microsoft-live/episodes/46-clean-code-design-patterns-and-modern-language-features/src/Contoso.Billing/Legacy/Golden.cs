using System.Globalization;
using Contoso.Billing.Refactored;

namespace Contoso.Billing.Legacy;

// Golden master: run the legacy class and the refactored code on the same generated cases and compare every total.
public static class Golden
{
    private static readonly string[] Tiers = ["gold", "silver", "staff", "standard", "bronze"];
    private static readonly string[] Countries = ["PT", "DE", "FR", "US"];

    public static IEnumerable<(string Tier, string Country, decimal[] Lines, DateTime When)> Cases(int n)
    {
        var rng = new Random(46);
        for (var i = 0; i < n; i++)
        {
            var lines = Enumerable.Range(0, rng.Next(1, 6)).Select(_ => Math.Round((decimal)rng.NextDouble() * 1800m, 2)).ToArray();
            yield return (Tiers[rng.Next(Tiers.Length)], Countries[rng.Next(Countries.Length)], lines,
                new DateTime(2026, rng.Next(1, 13), 15));
        }
    }

    public static List<string> Compare(int n)
    {
        var calc = new InvoiceCalculator(new VatTable(), DiscountPolicies.For);
        var legacy = new InvoiceProcessor();
        var mismatches = new List<string>();
        var console = Console.Out;
        Console.SetOut(TextWriter.Null);       // the legacy class writes to the console; keep the comparison quiet
        try
        {
            foreach (var (tier, country, lines, when) in Cases(n))
            {
                var expected = legacy.Process(tier, country, lines, when);
                var request = new InvoiceRequest(TierParser.LegacyCompatible(tier), country, lines, DateOnly.FromDateTime(when));
                var actual = calc.Calculate(request).Total.ToString("0.00", CultureInfo.InvariantCulture);
                if (expected != actual)
                    mismatches.Add($"{tier} {country} month {when.Month}: legacy {expected}, refactored {actual}");
            }
        }
        finally
        {
            Console.SetOut(console);
        }
        return mismatches;
    }
}
