namespace Contoso.Orders.Tests;

public class AsyncTests
{
    [Fact]
    public async Task Blocking_on_the_ui_thread_deadlocks_without_ConfigureAwait_false()
    {
        using var ui = new UiContext();
        var t = TimeSpan.FromSeconds(1);
        var blocked = await ui.Run(() =>
            PriceClient.BlockOn(PriceClient.GetPriceAsync("LAMP-03"), t));
        var library = await ui.Run(() =>
            PriceClient.BlockOn(PriceClient.GetPriceLibraryAsync("LAMP-03"), t));
        Assert.StartsWith("deadlocked", blocked);
        Assert.Equal("price 70.00", library);
    }

    [Fact]
    public async Task ValueTask_cache_hit_completes_synchronously()
    {
        var cache = new PriceCache();
        var hit = cache.GetAsync("CHAIR-01");
        Assert.True(hit.IsCompletedSuccessfully);
        Assert.Equal(189.00m, await hit);
        Assert.Equal(99.00m, await cache.GetAsync("DESK-02"));
        Assert.Equal(1, cache.Misses);
        Assert.Equal(99.00m, await cache.GetAsync("DESK-02"));
        Assert.Equal(1, cache.Misses);
    }

    [Fact]
    public async Task Import_stops_when_the_token_is_cancelled()
    {
        using var cts = new CancellationTokenSource(TimeSpan.FromMilliseconds(900));
        var log = new List<string>();
        await Assert.ThrowsAnyAsync<OperationCanceledException>(
            () => Importer.ImportAsync(SampleData.Orders, log.Add, cts.Token));
        Assert.InRange(log.Count, 1, 3);
    }

    [Fact]
    public async Task Pipeline_packs_every_order_once()
    {
        var orders = Enumerable.Range(1, 8)
            .Select(i => SampleData.Orders[0] with { Id = $"SO-20{i:00}" }).ToList();
        var log = new List<string>();
        var packed = await Importer.PipelineAsync(orders, 2, m => { lock (log) log.Add(m); });
        Assert.Equal(8, packed);
        Assert.Equal(8, log.Count(m => m.Contains("packed")));
    }

    [Fact]
    public async Task WhenEach_yields_in_completion_order()
    {
        var arrived = await Importer.QuotesAsync(_ => { });
        Assert.Equal(["Madrid", "Berlin", "Lisbon"], arrived.Select(q => q.Split(' ')[0]));
    }
}
