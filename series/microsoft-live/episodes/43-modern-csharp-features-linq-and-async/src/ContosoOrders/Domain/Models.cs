namespace Contoso.Orders;

public enum Tier { Standard, Silver, Gold }

public record Customer(string Id, string Name, Tier Tier, string Country);

public record OrderLine(string Sku, int Quantity, decimal UnitPrice)
{
    public decimal Total => Quantity * UnitPrice;
}

public record Order(string Id, Customer Customer, IReadOnlyList<OrderLine> Lines, DateOnly Placed)
{
    public decimal Subtotal => Lines.Sum(l => l.Total);
}

public readonly record struct Money(decimal Amount, string Currency)
{
    public override string ToString() => $"{Amount:0.00} {Currency}";
}

// C# 14: the field keyword. The setter trims; no hand-written backing field.
public class OrderNote
{
    public string Text
    {
        get;
        set => field = value.Trim();
    } = "";
}

public class Shipment
{
    public OrderNote? Note { get; set; }
    public string Carrier { get; set; } = "Contoso Freight";
}
