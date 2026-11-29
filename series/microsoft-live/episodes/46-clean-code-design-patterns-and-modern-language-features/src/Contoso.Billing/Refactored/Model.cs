namespace Contoso.Billing.Refactored;

public enum Tier { Standard, Silver, Gold, Staff }

public sealed record InvoiceRequest(Tier Tier, string Country, IReadOnlyList<decimal> Lines, DateOnly Date);

public sealed record InvoiceResult(decimal Subtotal, decimal Discount, decimal Vat, decimal Total, bool NeedsReview);

public sealed record InvoiceIssued(InvoiceRequest Request, InvoiceResult Result, DateTimeOffset At);
