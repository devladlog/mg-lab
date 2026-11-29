namespace Contoso.Billing;

/// <summary>Pure pricing rules: volume discount, VAT by country, rounding to cents.</summary>
public class InvoiceCalculator
{
    public const decimal VolumeThreshold = 1000m;

    public Invoice Calculate(InvoiceRequest request, decimal extraDiscountRate = 0m)
    {
        if (request.Lines.Count == 0) throw new ArgumentException("An invoice needs at least one line.", nameof(request));
        if (request.Lines.Any(l => l.Quantity <= 0)) throw new ArgumentOutOfRangeException(nameof(request), "Quantities must be positive.");

        var subtotal = request.Lines.Sum(l => l.Total);
        var rate = VolumeDiscountRate(subtotal) + extraDiscountRate;
        var discount = Math.Round(subtotal * rate, 2, MidpointRounding.AwayFromZero);
        var net = subtotal - discount;
        var vat = Math.Round(net * VatRate(request.Country), 2, MidpointRounding.AwayFromZero);
        return new Invoice(request.CustomerId, request.Country, subtotal, discount, vat, net + vat);
    }

    public static decimal VolumeDiscountRate(decimal subtotal) => subtotal >= VolumeThreshold ? 0.05m : 0m;

    public static decimal VatRate(string country) => country switch
    {
        "PT" => 0.23m,
        "DE" => 0.19m,
        "FR" => 0.20m,
        "ES" => 0.21m,
        _ => throw new NotSupportedException($"No VAT rule for {country}."),
    };
}
