namespace Contoso.Orders;

public static class Pricing
{
    // Property patterns, nested members and relational patterns: the first matching arm wins.
    public static decimal DiscountRate(Order order) => order switch
    {
        { Customer.Tier: Tier.Gold, Subtotal: >= 1000m } => 0.15m,
        { Customer.Tier: Tier.Gold } => 0.10m,
        { Customer.Tier: Tier.Silver, Lines.Count: >= 5 } => 0.07m,
        { Subtotal: > 5000m } => 0.05m,
        _ => 0m,
    };

    // List patterns: match on the shape of the lines, not only on their values.
    public static string Shipping(Order order) => order.Lines switch
    {
        [] => "nothing to ship",
        [{ Sku: var sku }] => $"single parcel ({sku})",
        [.., { Quantity: > 100 }] => "pallet",
        { Count: > 4 } => "freight",
        _ => "standard parcel",
    };

    public static decimal VatRate(Customer customer) => customer.Country switch
    {
        "PT" => 0.23m,
        "ES" => 0.21m,
        "DE" => 0.19m,
        _ => throw new ArgumentOutOfRangeException(nameof(customer), customer.Country, "no VAT"),
    };

    public static Money Total(Order order)
    {
        var net = order.Subtotal * (1 - DiscountRate(order));
        return new Money(Math.Round(net * (1 + VatRate(order.Customer)), 2), "EUR");
    }
}
