namespace Contoso.Billing.Refactored;

// Orchestration: parse, calculate, publish. The clock is injected; subscribers react to the event (observer).
public sealed class InvoiceService(InvoiceCalculator calculator, TimeProvider clock)
{
    public event EventHandler<InvoiceIssued>? Issued;

    public Result<InvoiceResult> Issue(string tier, string country, IReadOnlyList<decimal> lines)
    {
        var parsed = TierParser.Parse(tier);
        if (!parsed.IsSuccess)
            return Result<InvoiceResult>.Fail(parsed.Error!);
        var now = clock.GetLocalNow();
        var request = new InvoiceRequest(parsed.Value, country, lines, DateOnly.FromDateTime(now.DateTime));
        var result = calculator.Calculate(request);
        Issued?.Invoke(this, new InvoiceIssued(request, result, now));
        return Result<InvoiceResult>.Ok(result);
    }
}

public static class TierParser
{
    public static Result<Tier> Parse(string text) => text.Trim().ToLowerInvariant() switch
    {
        "gold" => Result<Tier>.Ok(Tier.Gold),
        "silver" => Result<Tier>.Ok(Tier.Silver),
        "staff" => Result<Tier>.Ok(Tier.Staff),
        "" or "standard" => Result<Tier>.Ok(Tier.Standard),
        var other => Result<Tier>.Fail($"unknown tier '{other}'"),
    };

    // The legacy code treats any unknown text as a standard customer; the adapter keeps that for the golden master.
    public static Tier LegacyCompatible(string text) => Parse(text) is { IsSuccess: true } r ? r.Value : Tier.Standard;
}
