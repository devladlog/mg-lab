using System.Diagnostics;
using System.Runtime;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using Microsoft.Extensions.Caching.Hybrid;
using Microsoft.Extensions.DependencyInjection;

namespace Contoso.Perf;

public static class Demos
{
    public static Task Version()
    {
        Console.WriteLine($"{RuntimeInformation.FrameworkDescription} on {RuntimeInformation.OSArchitecture}, " +
                          $"{Environment.ProcessorCount} CPUs, dynamic code {(RuntimeFeature.IsDynamicCodeSupported ? "yes (JIT)" : "no (Native AOT)")}");
        return Task.CompletedTask;
    }

    public static Task Alloc()
    {
        var lines = OrderParser.SampleLines(100_000);
        Measure("Split", lines, OrderParser.ParseWithSplit);
        Measure("Span ", lines, OrderParser.ParseWithSpan);
        return Task.CompletedTask;

        static void Measure(string name, string[] lines, Func<string, OrderRow> parse)
        {
            parse(lines[0]);                                    // warm up (JIT) before measuring
            var gen0 = GC.CollectionCount(0);
            var before = GC.GetAllocatedBytesForCurrentThread();
            decimal total = 0;
            foreach (var line in lines)
            {
                var row = parse(line);
                total += row.Quantity * row.UnitPrice;
            }
            var bytes = GC.GetAllocatedBytesForCurrentThread() - before;
            Console.WriteLine($"{name}: total {total:N2}");
            Console.WriteLine($"       {bytes / 1024.0 / 1024:N1} MB, {bytes / lines.Length} bytes per line, gen0 GCs {GC.CollectionCount(0) - gen0}");
        }
    }

    public static Task Pool()
    {
        foreach (var (name, work) in new (string, Func<int, int>)[] { ("new byte[]", Buffers.ChecksumNew), ("ArrayPool ", Buffers.ChecksumPooled) })
        {
            work(65_536);
            var gen0 = GC.CollectionCount(0);
            var before = GC.GetAllocatedBytesForCurrentThread();
            for (var i = 0; i < 10_000; i++) work(65_536);
            var bytes = GC.GetAllocatedBytesForCurrentThread() - before;
            Console.WriteLine($"{name}: 10,000 x 64 KB, allocated {bytes / 1024.0 / 1024:N1} MB, gen0 GCs {GC.CollectionCount(0) - gen0}");
        }
        return Task.CompletedTask;
    }

    public static Task Gc()
    {
        Console.WriteLine($"server GC: {GCSettings.IsServerGC}, concurrent: {AppContext.GetData("System.GC.Concurrent") ?? "default"}, " +
                          $"DATAS: {AppContext.GetData("System.GC.DynamicAdaptationMode") ?? "default"}");
        var watch = Stopwatch.StartNew();
        var keep = new List<byte[]>();
        for (var i = 0; i < 200_000; i++)
        {
            var chunk = new byte[1_024];
            if (i % 100 == 0) keep.Add(chunk);              // a few survivors, most die young
        }
        var info = GC.GetGCMemoryInfo();
        Console.WriteLine($"200,000 allocations in {watch.ElapsedMilliseconds} ms: gen0 {GC.CollectionCount(0)}, gen1 {GC.CollectionCount(1)}, " +
                          $"gen2 {GC.CollectionCount(2)}, total pause {GC.GetTotalPauseDuration().TotalMilliseconds:N1} ms, " +
                          $"heap {info.HeapSizeBytes / 1024 / 1024} MB, kept {keep.Count}");
        return Task.CompletedTask;
    }

    public record Sale(string Country, decimal Amount);

    public static Task Linq()
    {
        Sale[] sales = [new("PT", 120m), new("DE", 80m), new("PT", 40m), new("FR", 200m), new("DE", 15m), new("PT", 9.5m)];

        // .NET 9: CountBy and AggregateBy, no GroupBy and no intermediate groups
        foreach (var (country, count) in sales.CountBy(s => s.Country))
            Console.WriteLine($"CountBy      {country}: {count} sales");
        foreach (var (country, revenue) in sales.AggregateBy(s => s.Country, 0m, (sum, s) => sum + s.Amount))
            Console.WriteLine($"AggregateBy  {country}: {revenue}");

        // .NET 9: Index gives the position with the item
        foreach (var (index, sale) in sales.Take(2).Index())
            Console.WriteLine($"Index        #{index}: {sale.Country} {sale.Amount}");

        // .NET 10: LeftJoin keeps countries without sales
        (string Code, string Name)[] countries = [("PT", "Portugal"), ("ES", "Spain")];
        foreach (var row in countries.LeftJoin(sales, c => c.Code, s => s.Country, (c, s) => $"{c.Name}: {s?.Amount.ToString() ?? "no sales"}"))
            Console.WriteLine($"LeftJoin     {row}");
        return Task.CompletedTask;
    }

    public static async Task Hybrid()
    {
        var services = new ServiceCollection();
        services.AddHybridCache();
        await using var provider = services.BuildServiceProvider();
        var cache = provider.GetRequiredService<HybridCache>();
        var calls = 0;

        async ValueTask<decimal> LoadPrice(CancellationToken ct)
        {
            Interlocked.Increment(ref calls);
            await Task.Delay(200, ct);                 // a slow database or service call
            return 49.90m;
        }

        // 20 requests for the same key at the same moment: one factory call, 19 waiters (stampede protection)
        var prices = await Task.WhenAll(Enumerable.Range(0, 20).Select(_ =>
            cache.GetOrCreateAsync("price:SKU-1", LoadPrice, tags: ["prices"]).AsTask()));
        Console.WriteLine($"20 concurrent requests: price {prices.Distinct().Single()}");
        Console.WriteLine($"  factory calls so far: {calls}");

        await cache.GetOrCreateAsync("price:SKU-1", LoadPrice, tags: ["prices"]);
        Console.WriteLine($"21st request (cached): {calls} call(s)");

        await cache.RemoveByTagAsync("prices");
        await cache.GetOrCreateAsync("price:SKU-1", LoadPrice, tags: ["prices"]);
        Console.WriteLine($"after RemoveByTagAsync: {calls} call(s)");
    }

    public static async Task Load()
    {
        var seconds = int.Parse(Environment.GetEnvironmentVariable("LOAD_SECONDS") ?? "8");
        var lines = OrderParser.SampleLines(10_000);
        var until = DateTime.UtcNow.AddSeconds(seconds);
        long parsed = 0;
        while (DateTime.UtcNow < until)
        {
            foreach (var line in lines) OrderParser.ParseWithSplit(line);
            parsed += lines.Length;
            await Task.Yield();
        }
        Console.WriteLine($"parsed {parsed:N0} lines in {seconds} s");
    }
}
