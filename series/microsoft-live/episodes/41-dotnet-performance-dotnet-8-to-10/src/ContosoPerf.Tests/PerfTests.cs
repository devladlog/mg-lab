using Microsoft.Extensions.Caching.Hybrid;
using Microsoft.Extensions.DependencyInjection;

namespace ContosoPerf.Tests;

/// <summary>Fast code must still be correct code: the optimized versions give the same answers.</summary>
public class PerfTests
{
    [Fact]
    public void Span_parser_returns_the_same_rows_as_Split()
    {
        foreach (var line in OrderParser.SampleLines(1_000))
            Assert.Equal(OrderParser.ParseWithSplit(line), OrderParser.ParseWithSpan(line));
    }

    [Theory]
    [InlineData("1;PT;3;24.90", 1, "PT", 3, "24.90")]
    [InlineData("42;NL;1;0.10", 42, "NL", 1, "0.10")]
    public void Span_parser_reads_each_field(string line, int id, string country, int quantity, string price)
    {
        var row = OrderParser.ParseWithSpan(line);
        Assert.Equal(new OrderRow(id, country, quantity, decimal.Parse(price, System.Globalization.CultureInfo.InvariantCulture)), row);
    }

    [Fact]
    public void Span_parser_allocates_nothing_for_known_countries()
    {
        var lines = OrderParser.SampleLines(1_000);
        OrderParser.ParseWithSpan(lines[0]);
        var before = GC.GetAllocatedBytesForCurrentThread();
        foreach (var line in lines) OrderParser.ParseWithSpan(line);
        Assert.Equal(0, GC.GetAllocatedBytesForCurrentThread() - before);
    }

    [Fact]
    public void Split_parser_allocates_for_every_line()
    {
        var lines = OrderParser.SampleLines(1_000);
        OrderParser.ParseWithSplit(lines[0]);
        var before = GC.GetAllocatedBytesForCurrentThread();
        foreach (var line in lines) OrderParser.ParseWithSplit(line);
        Assert.True(GC.GetAllocatedBytesForCurrentThread() - before > 100_000);
    }

    [Theory]
    [InlineData(1_024)]
    [InlineData(65_536)]
    public void Pooled_buffer_gives_the_same_checksum(int size) =>
        Assert.Equal(Buffers.ChecksumNew(size), Buffers.ChecksumPooled(size));

    [Fact]
    public void Pooled_buffer_allocates_nothing_after_warm_up()
    {
        Buffers.ChecksumPooled(65_536);
        var before = GC.GetAllocatedBytesForCurrentThread();
        for (var i = 0; i < 100; i++) Buffers.ChecksumPooled(65_536);
        Assert.Equal(0, GC.GetAllocatedBytesForCurrentThread() - before);
    }

    [Fact]
    public void CountBy_and_AggregateBy_group_without_GroupBy()
    {
        Demos.Sale[] sales = [new("PT", 10m), new("DE", 5m), new("PT", 2.5m)];
        Assert.Equal(2, sales.CountBy(s => s.Country).Single(p => p.Key == "PT").Value);
        Assert.Equal(12.5m, sales.AggregateBy(s => s.Country, 0m, (sum, s) => sum + s.Amount).Single(p => p.Key == "PT").Value);
    }

    [Fact]
    public void LeftJoin_keeps_rows_without_a_match()
    {
        string[] countries = ["PT", "ES"];
        Demos.Sale[] sales = [new("PT", 10m)];
        var rows = countries.LeftJoin(sales, c => c, s => s.Country, (c, s) => (c, s?.Amount)).ToList();
        Assert.Equal([("PT", (decimal?)10m), ("ES", null)], rows);
    }

    [Fact]
    public async Task HybridCache_calls_the_factory_once_for_concurrent_requests_and_again_after_tag_removal()
    {
        await using var provider = new ServiceCollection().AddHybridCache().Services.BuildServiceProvider();
        var cache = provider.GetRequiredService<HybridCache>();
        var calls = 0;
        async ValueTask<int> Factory(CancellationToken ct)
        {
            Interlocked.Increment(ref calls);
            await Task.Delay(100, ct);
            return 42;
        }

        var values = await Task.WhenAll(Enumerable.Range(0, 20).Select(_ => cache.GetOrCreateAsync("k", Factory, tags: ["t"]).AsTask()));
        Assert.All(values, v => Assert.Equal(42, v));
        Assert.Equal(1, calls);

        await cache.RemoveByTagAsync("t");
        await cache.GetOrCreateAsync("k", Factory, tags: ["t"]);
        Assert.Equal(2, calls);
    }
}
