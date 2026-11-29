namespace Contoso.Orders;

public static class Reports
{
    // .NET 9: CountBy and AggregateBy aggregate per key without building groups first.
    public static IEnumerable<KeyValuePair<string, int>> OrdersPerCountry(IEnumerable<Order> o) =>
        o.CountBy(x => x.Customer.Country);

    public static IEnumerable<KeyValuePair<Tier, decimal>> RevenuePerTier(IEnumerable<Order> o) =>
        o.AggregateBy(x => x.Customer.Tier, seed: 0m, (sum, x) => sum + x.Subtotal);

    public static IEnumerable<string> Numbered(IEnumerable<Order> orders) =>
        orders.Index().Select(x => $"{x.Index + 1}. {x.Item.Id}");

    // Functional style: a pure pipeline from orders to an immutable summary.
    public static OrderSummary Summarize(IEnumerable<Order> orders) =>
        orders.Where(o => o.Lines.Count > 0)
              .Aggregate(OrderSummary.Empty, (s, o) => s with
              {
                  Count = s.Count + 1,
                  Net = s.Net + o.NetTotal(),
                  Largest = o.Subtotal > s.Largest ? o.Subtotal : s.Largest,
              });
}

public sealed record OrderSummary(int Count, decimal Net, decimal Largest)
{
    public static OrderSummary Empty { get; } = new(0, 0m, 0m);
}
