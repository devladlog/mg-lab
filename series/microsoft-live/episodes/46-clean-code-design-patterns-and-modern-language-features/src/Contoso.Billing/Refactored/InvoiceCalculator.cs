namespace Contoso.Billing.Refactored;

// Pure: no clock, no console, no static state. Same input, same output, easy to test.
public sealed class InvoiceCalculator(IVatTable vat, Func<Tier, IDiscountPolicy> discounts)
{
    public const decimal ReviewThreshold = 5000m;
    public const decimal DecemberRebate = 5m;

    public InvoiceResult Calculate(InvoiceRequest request)
    {
        if (request.Lines.Any(l => l < 0))
            throw new ArgumentException("an invoice line cannot be negative", nameof(request));

        var subtotal = request.Lines.Sum();
        var discount = discounts(request.Tier).DiscountFor(subtotal);
        var net = subtotal - discount;
        var vatAmount = net * vat.RateFor(request.Country);
        // Kept from the legacy code on purpose (pinned by the characterization tests): the December rebate is taken
        // off after VAT was calculated on the full net amount.
        if (request.Date.Month == 12 && request.Tier != Tier.Staff)
            net -= DecemberRebate;
        var total = Math.Round(net + vatAmount, 2);
        return new InvoiceResult(subtotal, discount, vatAmount, total, total > ReviewThreshold);
    }
}
