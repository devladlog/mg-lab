using System.Diagnostics;

namespace Contoso.Orders;

public static partial class Demos
{
    static readonly IReadOnlyList<Order> Orders = SampleData.Orders;

    public static Task Records()
    {
        var a = new OrderLine("CHAIR-01", 4, 189.00m);
        var b = new OrderLine("CHAIR-01", 4, 189.00m);
        Console.WriteLine(a);
        Console.WriteLine($"a == b             : {a == b}");
        Console.WriteLine($"same object        : {ReferenceEquals(a, b)}");
        var more = a with { Quantity = 6 };
        Console.WriteLine($"with Quantity = 6  : {more.Total:0.00} (a is still {a.Quantity})");
        var (sku, qty, price) = more;
        Console.WriteLine($"deconstructed      : {sku} x{qty} at {price}");
        // the trap: a list inside a record is compared by reference, not by content
        var o1 = new Order("SO-9", SampleData.Alex, [a], new(2026, 11, 9));
        var o2 = new Order("SO-9", SampleData.Alex, [b], new(2026, 11, 9));
        Console.WriteLine($"orders equal       : {o1 == o2}   <- two different lists");
        Console.WriteLine($"lines equal        : {o1.Lines.SequenceEqual(o2.Lines)}");
        return Task.CompletedTask;
    }

    public static Task Patterns()
    {
        foreach (var o in Orders)
            Console.WriteLine($"{o.Id} {o.Customer.Tier,-8} " +
                              $"{Pricing.DiscountRate(o),4:P0}  {Pricing.Shipping(o)}");
        return Task.CompletedTask;
    }

    public static Task Primary()
    {
        var store = new InMemoryOrderStore(Orders);
        var clock = new FixedClock(new(2026, 11, 6, 9, 0, 0, TimeSpan.Zero));
        var service = new OrderService(store, clock);
        Console.WriteLine(service.Describe());
        foreach (var o in service.PlacedInLastDays(3))
            Console.WriteLine($"  {o.Id} placed {o.Placed:yyyy-MM-dd}");
        Console.WriteLine($"store reads: {store.Reads}");
        return Task.CompletedTask;
    }

    public static Task Collections()
    {
        int[] quantities = [4, 1, 250];
        List<string> skus = ["CHAIR-01", "LAMP-03"];
        string[] all = [.. skus, "DESK-02", .. Orders[2].Lines.Select(l => l.Sku)];
        ReadOnlySpan<decimal> prices = [189.00m, 39.90m];
        Console.WriteLine($"quantities : {string.Join(", ", quantities)}");
        Console.WriteLine($"all skus   : {string.Join(", ", all)}");
        Console.WriteLine($"prices     : {prices.Length} on the stack, first {prices[0]}");
        Console.WriteLine($"Log(...)   : {Log("created", "SO-1001", "SO-1002")}");
        return Task.CompletedTask;
    }

    // C# 13 params collections: params works with spans, lists and other collection types.
    static string Log(string action, params ReadOnlySpan<string> ids) =>
        $"{action} {ids.Length} orders";

    public static Task CSharp14()
    {
        foreach (var o in Orders.Where(o => o.IsLarge))
            Console.WriteLine($"{o.Id} is large: {o.Subtotal:0.00}, net {o.NetTotal():0.00}");
        var note = new OrderNote { Text = "   leave at reception   " };
        Console.WriteLine($"note text: [{note.Text}]");
        Shipment? shipment = new() { Note = note };
        Shipment? missing = null;
        shipment?.Carrier = "Contoso Express";
        missing?.Carrier = Expensive();
        Console.WriteLine($"carrier: {shipment?.Carrier}; missing: {missing?.Carrier ?? "null"}");
        Console.WriteLine($"nameof(List<>) = {nameof(List<>)}");
        return Task.CompletedTask;
    }

    static string Expensive()
    {
        Console.WriteLine("never printed: the right side runs only when the target is not null");
        return "x";
    }

    public static Task Deferred()
    {
        var store = new InMemoryOrderStore(Orders);
        var large = store.All().Where(o => o.Subtotal >= 1000m);
        Console.WriteLine($"query built, reads: {store.Reads}");
        Console.WriteLine($"Count()   = {large.Count()}");
        Console.WriteLine($"Sum()     = {large.Sum(o => o.Subtotal):0.00}");
        Console.WriteLine($"Any()     = {large.Any()}");
        Console.WriteLine($"reads now: {store.Reads}");
        var snapshot = large.ToList();
        var before = store.Reads;
        _ = snapshot.Count; _ = snapshot.Sum(o => o.Subtotal);
        Console.WriteLine($"ToList, then 2 uses: +{store.Reads - before}");
        return Task.CompletedTask;
    }

    public static Task Linq9()
    {
        foreach (var (country, count) in Reports.OrdersPerCountry(Orders))
            Console.WriteLine($"CountBy     {country}: {count} orders");
        foreach (var (tier, revenue) in Reports.RevenuePerTier(Orders))
            Console.WriteLine($"AggregateBy {tier,-8}: {revenue,9:0.00}");
        foreach (var line in Reports.Numbered(Orders.Take(3)))
            Console.WriteLine($"Index       {line}");
        return Task.CompletedTask;
    }

    public static Task Operators()
    {
        var query = Orders
            .Tap(o => Console.WriteLine($"  read   {o.Id}"))
            .WhereIf(true, o => o.Lines.Count > 0)
            .Tap(o => Console.WriteLine($"  kept   {o.Id}"))
            .Select(o => o.Id);
        Console.WriteLine("query built: nothing read yet");
        Console.WriteLine($"First() = {query.First()}");
        Console.WriteLine("Take(2):");
        foreach (var id in query.Take(2))
            Console.WriteLine($"  -> {id}");
        return Task.CompletedTask;
    }
}
