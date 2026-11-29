namespace Contoso.Orders;

public sealed class PriceCache
{
    private readonly Dictionary<string, decimal> _prices =
        new() { ["CHAIR-01"] = 189.00m, ["LAMP-03"] = 39.90m };

    public int Misses { get; private set; }

    // Task<T>: every call allocates a Task, even when the answer is already in the dictionary.
    public async Task<decimal> GetWithTaskAsync(string sku)
    {
        if (_prices.TryGetValue(sku, out var price))
            return price;
        return await LoadAsync(sku);
    }

    // ValueTask<T>: a hit completes synchronously, no allocation; only a miss pays for a Task.
    public ValueTask<decimal> GetAsync(string sku)
    {
        if (_prices.TryGetValue(sku, out var price))
            return ValueTask.FromResult(price);
        return new ValueTask<decimal>(LoadAsync(sku));
    }

    private async Task<decimal> LoadAsync(string sku)
    {
        Misses++;
        await Task.Delay(10);
        return _prices[sku] = 99.00m;
    }
}
