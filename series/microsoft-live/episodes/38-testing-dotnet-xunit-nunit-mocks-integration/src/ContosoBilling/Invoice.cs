namespace Contoso.Billing;

public record InvoiceLine(string Sku, int Quantity, decimal UnitPrice)
{
    public decimal Total => Quantity * UnitPrice;
}

public record InvoiceRequest(string CustomerId, string Country, IReadOnlyList<InvoiceLine> Lines);

public record Invoice(string CustomerId, string Country, decimal Subtotal, decimal Discount, decimal Vat, decimal Total);

public class InvoiceEntity
{
    public int Id { get; set; }
    public required string CustomerId { get; set; }
    public required string Country { get; set; }
    public decimal Total { get; set; }
    public DateTimeOffset IssuedAt { get; set; }
}
