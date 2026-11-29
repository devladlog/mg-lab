using Contoso.Billing.Errors;
using Contoso.Billing.Patterns;
using Contoso.Billing.Refactored;
using Contoso.Billing.Text;
using System.Text.RegularExpressions;

namespace Contoso.Billing.Tests;

public class PatternTests
{
    private static InvoiceCalculator Calculator() => new(new VatTable(), DiscountPolicies.For);

    [Theory]
    [InlineData(Tier.Gold, 1200, 180)]
    [InlineData(Tier.Gold, 800, 80)]
    [InlineData(Tier.Silver, 800, 0)]
    [InlineData(Tier.Staff, 1000, 300)]
    [InlineData(Tier.Standard, 5000, 0)]
    public void Each_strategy_has_one_rule(Tier tier, int subtotal, int discount) =>
        Assert.Equal(discount, DiscountPolicies.For(tier).DiscountFor(subtotal));

    [Fact]
    public void A_new_rule_needs_no_change_to_the_calculator()
    {
        var calc = new InvoiceCalculator(new VatTable(), _ => new HalfPrice());
        var r = calc.Calculate(new InvoiceRequest(Tier.Standard, "US", [100m], new DateOnly(2026, 11, 1)));
        Assert.Equal(50m, r.Total);
    }

    private sealed class HalfPrice : IDiscountPolicy
    {
        public decimal DiscountFor(decimal subtotal) => subtotal / 2;
    }

    [Fact]
    public void Observers_receive_every_issued_invoice()
    {
        var service = new InvoiceService(Calculator(), new Demos.FixedClock(new DateTimeOffset(2026, 11, 24, 9, 0, 0, TimeSpan.Zero)));
        var review = new ReviewQueue();
        var audit = new AuditLog();
        service.Issued += review.OnIssued;
        service.Issued += audit.OnIssued;
        service.Issue("gold", "FR", [5200m, 900m]);
        Assert.Single(audit.Lines);
        Assert.Equal(["review: Gold 6222.00"], review.Items);
    }

    [Fact]
    public void Expected_failures_are_results_not_exceptions()
    {
        var service = new InvoiceService(Calculator(), TimeProvider.System);
        var r = service.Issue("platinum", "PT", [10m]);
        Assert.False(r.IsSuccess);
        Assert.Equal("unknown tier 'platinum'", r.Error);
        Assert.Throws<ArgumentException>(() => Calculator().Calculate(new InvoiceRequest(Tier.Gold, "PT", [-1m], new DateOnly(2026, 1, 1))));
    }

    [Theory]
    [InlineData("CNT-2026-000123", true)]
    [InlineData("FAB-2025-004711", true)]
    [InlineData("CNT-26-000123", false)]
    [InlineData("cnt-2026-000123", false)]
    [InlineData("CNT-2026-0001234", false)]
    public void Order_references(string text, bool valid) => Assert.Equal(valid, OrderRef.Parse(text).IsSuccess);

    [Fact]
    public void Backtracking_regex_times_out_and_non_backtracking_does_not()
    {
        Assert.Contains("RegexMatchTimeoutException", Redos.Try(RegexOptions.None, 40, TimeSpan.FromMilliseconds(200)));
        Assert.Contains("match=False", Redos.Try(RegexOptions.NonBacktracking, 40, TimeSpan.FromSeconds(2)));
    }

    [Fact]
    public void Amount_parsing_both_ways_agrees()
    {
        var input = AmountParsing.Sample(100);
        Assert.Equal(10, AmountParsing.WithExceptions(input).Failures);
        Assert.Equal(10, AmountParsing.WithResults(input).Failures);
    }
}
