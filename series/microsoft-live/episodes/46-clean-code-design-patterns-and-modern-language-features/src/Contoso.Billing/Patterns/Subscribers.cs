using Contoso.Billing.Refactored;

namespace Contoso.Billing.Patterns;

// Observers: each subscriber does one job. The service does not know they exist.
public sealed class ReviewQueue
{
    public List<string> Items { get; } = [];

    public void OnIssued(object? sender, InvoiceIssued e)
    {
        if (e.Result.NeedsReview)
            Items.Add($"review: {e.Request.Tier} {e.Result.Total:0.00}");
    }
}

public sealed class AuditLog
{
    public List<string> Lines { get; } = [];

    public void OnIssued(object? sender, InvoiceIssued e) =>
        Lines.Add($"{e.At:yyyy-MM-dd} {e.Request.Tier} {e.Request.Country} {e.Result.Total:0.00}");
}
