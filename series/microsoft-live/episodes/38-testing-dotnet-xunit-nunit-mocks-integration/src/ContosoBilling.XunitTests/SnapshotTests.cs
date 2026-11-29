namespace ContosoBilling.XunitTests;

public class SnapshotTests
{
    [Fact]
    public void Invoice_for_a_mixed_basket_matches_the_approved_snapshot()
    {
        var request = new InvoiceRequest("C-007", "FR",
        [
            new InvoiceLine("SKU-1", 12, 49.90m),
            new InvoiceLine("SKU-7", 3, 129.00m),
            new InvoiceLine("SKU-9", 40, 2.25m),
        ]);
        var invoice = new InvoiceCalculator().Calculate(request, extraDiscountRate: 0.02m);
        Snapshot.Match(invoice, "mixed-basket");
    }
}
