namespace Contoso.Orders;

public static class PriceClient
{
    // Without ConfigureAwait(false) the continuation wants to come back to the caller's context.
    public static async Task<decimal> GetPriceAsync(string sku)
    {
        await Task.Delay(100);
        return sku.Length * 10m;
    }

    // Library code that never needs the caller's context says so.
    public static async Task<decimal> GetPriceLibraryAsync(string sku)
    {
        await Task.Delay(100).ConfigureAwait(false);
        return sku.Length * 10m;
    }

    /// <summary>Blocks like old code does, but gives up after `timeout`
    /// so the demo can report the deadlock.</summary>
    public static string BlockOn(Task<decimal> task, TimeSpan timeout) =>
        task.Wait(timeout)
            ? $"price {task.Result:0.00}"
            : $"deadlocked (no result after {timeout.TotalSeconds:0} s)";
}
