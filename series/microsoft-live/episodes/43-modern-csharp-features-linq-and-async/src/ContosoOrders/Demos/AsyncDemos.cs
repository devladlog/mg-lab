using System.Diagnostics;

namespace Contoso.Orders;

public static partial class Demos
{
    public static async Task Deadlock()
    {
        using var ui = new UiContext();
        var timeout = TimeSpan.FromSeconds(2);
        // Blocking with .Result/.Wait() on the UI thread, while the awaited code wants it back.
        Console.WriteLine("UI thread, GetPriceAsync().Result ...");
        Console.WriteLine("  " + await ui.Run(() =>
            PriceClient.BlockOn(PriceClient.GetPriceAsync("CHAIR-01"), timeout)));
        Console.WriteLine("UI thread, library with ConfigureAwait(false) ...");
        Console.WriteLine("  " + await ui.Run(() =>
            PriceClient.BlockOn(PriceClient.GetPriceLibraryAsync("CHAIR-01"), timeout)));
        Console.WriteLine("Fix for app code: await all the way down, no blocking.");
        Console.WriteLine("  awaited: price " + await PriceClient.GetPriceAsync("CHAIR-01"));
    }

    public static async Task ValueTasks()
    {
        var cache = new PriceCache();
        const int calls = 100_000;
        await cache.GetWithTaskAsync("CHAIR-01");
        await cache.GetAsync("CHAIR-01");

        var before = GC.GetAllocatedBytesForCurrentThread();
        for (var i = 0; i < calls; i++) await cache.GetWithTaskAsync("CHAIR-01");
        var taskBytes = GC.GetAllocatedBytesForCurrentThread() - before;

        before = GC.GetAllocatedBytesForCurrentThread();
        for (var i = 0; i < calls; i++) await cache.GetAsync("CHAIR-01");
        var valueTaskBytes = GC.GetAllocatedBytesForCurrentThread() - before;

        Console.WriteLine($"{calls:N0} cache hits");
        Console.WriteLine($"  Task<decimal>      allocated {taskBytes,12:N0} bytes");
        Console.WriteLine($"  ValueTask<decimal> allocated {valueTaskBytes,12:N0} bytes");
        Console.WriteLine($"  miss: {await cache.GetAsync("DESK-02")} (misses: {cache.Misses})");
    }

    public static async Task Cancel()
    {
        using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(1.5));
        var sw = Stopwatch.StartNew();
        try
        {
            var n = await Importer.ImportAsync(SampleData.Orders,
                m => Console.WriteLine($"{sw.Elapsed.TotalSeconds:0.0}s {m}"), cts.Token);
            Console.WriteLine($"imported {n}");
        }
        catch (OperationCanceledException)
        {
            Console.WriteLine($"{sw.Elapsed.TotalSeconds:0.0}s cancelled");
        }
        // linked tokens: stop when the caller cancels OR our own timeout fires
        using var caller = new CancellationTokenSource();
        using var linked = CancellationTokenSource.CreateLinkedTokenSource(caller.Token);
        linked.CancelAfter(TimeSpan.FromSeconds(10));
        caller.Cancel();
        Console.WriteLine($"caller cancels -> linked: {linked.IsCancellationRequested}");
    }

    public static async Task Channels()
    {
        var sw = Stopwatch.StartNew();
        var orders = Enumerable.Range(1, 8)
            .Select(i => SampleData.Orders[0] with { Id = $"SO-20{i:00}" });
        var n = await Importer.PipelineAsync(orders, consumers: 2, Console.WriteLine);
        Console.WriteLine($"packed {n} orders in {sw.Elapsed.TotalSeconds:0.0} s with 2 workers");
    }

    public static async Task WhenEach()
    {
        var sw = Stopwatch.StartNew();
        await Importer.QuotesAsync(m => Console.WriteLine($"{sw.ElapsedMilliseconds,5} ms  {m}"));
        var options = new ParallelOptions { MaxDegreeOfParallelism = 2 };
        await Parallel.ForEachAsync(SampleData.Orders.Take(4), options,
            async (o, ct) =>
            {
                await Task.Delay(200, ct);
                Console.WriteLine($"{sw.ElapsedMilliseconds,5} ms  checked {o.Id}");
            });
    }

    public static Task Functional()
    {
        var summary = Reports.Summarize(SampleData.Orders);
        Console.WriteLine(summary);
        var vip = SampleData.Orders
            .Select(o => o with { Customer = o.Customer with { Tier = Tier.Gold } });
        Console.WriteLine($"as if all were Gold: {Reports.Summarize(vip).Net:0.00} net");
        Console.WriteLine($"original unchanged : {SampleData.Orders[1].Customer.Tier}");
        foreach (var o in SampleData.Orders.Where(o => o.Lines.Count > 0).Take(3))
            Console.WriteLine($"{o.Id} total with VAT {Pricing.Total(o)}");
        return Task.CompletedTask;
    }
}
