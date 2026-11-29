using System.Threading.Channels;

namespace Contoso.Orders;

public static class Importer
{
    // Cancellation is cooperative: pass the token down and let the awaited calls throw.
    public static async Task<int> ImportAsync(IEnumerable<Order> orders, Action<string> log,
                                              CancellationToken ct)
    {
        var done = 0;
        foreach (var order in orders)
        {
            ct.ThrowIfCancellationRequested();
            await Task.Delay(400, ct);
            log($"imported {order.Id}");
            done++;
        }
        return done;
    }

    // A bounded channel: the producer waits when 3 orders are queued, so memory stays flat.
    public static async Task<int> PipelineAsync(IEnumerable<Order> orders, int consumers,
                                                Action<string> log,
                                                CancellationToken ct = default)
    {
        var channel = Channel.CreateBounded<Order>(new BoundedChannelOptions(3)
        {
            FullMode = BoundedChannelFullMode.Wait,
        });
        var processed = 0;
        var workers = Enumerable.Range(1, consumers).Select(id => Task.Run(async () =>
        {
            await foreach (var order in channel.Reader.ReadAllAsync(ct))
            {
                await Task.Delay(150, ct);
                Interlocked.Increment(ref processed);
                log($"  worker {id} packed {order.Id}");
            }
        }, ct)).ToArray();

        foreach (var order in orders)
        {
            if (!channel.Writer.TryWrite(order))
            {
                log($"queue full, producer waits before {order.Id}");
                await channel.Writer.WriteAsync(order, ct);
            }
        }
        channel.Writer.Complete();
        await Task.WhenAll(workers);
        return processed;
    }

    // .NET 9 Task.WhenEach: handle each quote as soon as it arrives.
    public static async Task<List<string>> QuotesAsync(Action<string> log)
    {
        Task<string> Quote(string warehouse, int ms) =>
            Task.Delay(ms).ContinueWith(_ => $"{warehouse} ({ms} ms)");
        var arrived = new List<string>();
        var quotes = new[] { Quote("Lisbon", 900), Quote("Madrid", 300), Quote("Berlin", 600) };
        await foreach (var t in Task.WhenEach(quotes))
        {
            var quote = await t;
            arrived.Add(quote);
            log($"quote from {quote}");
        }
        return arrived;
    }
}
