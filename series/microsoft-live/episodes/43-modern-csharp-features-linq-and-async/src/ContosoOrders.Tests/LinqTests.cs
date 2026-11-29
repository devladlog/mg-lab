namespace Contoso.Orders.Tests;

public class LinqTests
{
    [Fact]
    public void A_query_runs_again_every_time_it_is_enumerated()
    {
        var store = new InMemoryOrderStore(SampleData.Orders);
        var large = store.All().Where(o => o.Subtotal >= 1000m);
        Assert.Equal(0, store.Reads);
        _ = large.Count();
        _ = large.Count();
        Assert.Equal(12, store.Reads);
    }

    [Fact]
    public void ToList_reads_once()
    {
        var store = new InMemoryOrderStore(SampleData.Orders);
        var snapshot = store.All().Where(o => o.Subtotal >= 1000m).ToList();
        _ = snapshot.Count;
        _ = snapshot.Sum(o => o.Subtotal);
        Assert.Equal(6, store.Reads);
    }

    [Fact]
    public void Tap_is_lazy_and_First_stops_early()
    {
        var seen = new List<string>();
        var first = SampleData.Orders.Tap(o => seen.Add(o.Id)).Select(o => o.Id).First();
        Assert.Equal("SO-1001", first);
        Assert.Equal(["SO-1001"], seen);
    }

    [Fact]
    public void WhereIf_filters_only_when_asked()
    {
        Assert.Equal(6, SampleData.Orders.WhereIf(false, o => o.Lines.Count > 0).Count());
        Assert.Equal(5, SampleData.Orders.WhereIf(true, o => o.Lines.Count > 0).Count());
    }

    [Fact]
    public void CountBy_and_AggregateBy()
    {
        Assert.All(Reports.OrdersPerCountry(SampleData.Orders), kv => Assert.Equal(2, kv.Value));
        var revenue = Reports.RevenuePerTier(SampleData.Orders).ToDictionary();
        Assert.Equal(2245.00m, revenue[Tier.Gold]);
        Assert.Equal(777.70m, revenue[Tier.Silver]);
        Assert.Equal(3505.00m, revenue[Tier.Standard]);
    }

    [Fact]
    public void Index_numbers_from_zero() =>
        Assert.Equal(["1. SO-1001", "2. SO-1002"], Reports.Numbered(SampleData.Orders.Take(2)));

    [Fact]
    public void Summary_is_a_pure_fold()
    {
        var s = Reports.Summarize(SampleData.Orders);
        Assert.Equal(new OrderSummary(5, 6171.75m, 3505.00m), s);
        Assert.Equal(s, Reports.Summarize(SampleData.Orders));
    }
}
