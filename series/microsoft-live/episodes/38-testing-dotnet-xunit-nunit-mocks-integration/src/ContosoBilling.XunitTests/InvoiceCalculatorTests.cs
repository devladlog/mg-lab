namespace ContosoBilling.XunitTests;

public class InvoiceCalculatorTests
{
    private readonly InvoiceCalculator _calculator = new();

    private static InvoiceRequest Request(string country, params InvoiceLine[] lines) => new("C-042", country, lines);

    [Fact]
    public void Small_order_in_Portugal_has_no_discount_and_23_percent_vat()
    {
        var invoice = _calculator.Calculate(Request("PT", new InvoiceLine("SKU-1", 2, 50m)));

        Assert.Equal(100m, invoice.Subtotal);
        Assert.Equal(0m, invoice.Discount);
        Assert.Equal(23m, invoice.Vat);
        Assert.Equal(123m, invoice.Total);
    }

    [Theory]
    [InlineData("PT", "0.23")]
    [InlineData("DE", "0.19")]
    [InlineData("FR", "0.20")]
    [InlineData("ES", "0.21")]
    public void Vat_rate_per_country(string country, string expected) =>
        Assert.Equal(decimal.Parse(expected), InvoiceCalculator.VatRate(country));

    public static TheoryData<int, decimal, decimal> LargeOrders => new()
    {
        { 30, 50m, 75m },        // 1,500 -> 5 % discount
        { 100, 20m, 100m },      // 2,000 -> 5 % discount
    };

    [Theory]
    [MemberData(nameof(LargeOrders))]
    public void Large_orders_get_the_volume_discount(int quantity, decimal unitPrice, decimal expectedDiscount)
    {
        var invoice = _calculator.Calculate(Request("DE", new InvoiceLine("SKU-2", quantity, unitPrice)));
        Assert.Equal(expectedDiscount, invoice.Discount);
    }

    [Fact]
    public void Rounding_is_to_cents_away_from_zero()
    {
        var invoice = _calculator.Calculate(Request("PT", new InvoiceLine("SKU-3", 1, 0.5m)));
        Assert.Equal(0.12m, invoice.Vat);      // 0.115 -> 0.12
    }

    [Fact]
    public void Empty_invoice_is_rejected()
    {
        var ex = Assert.Throws<ArgumentException>(() => _calculator.Calculate(Request("PT")));
        Assert.StartsWith("An invoice needs at least one line.", ex.Message);
    }

    [Fact]
    public void Unknown_country_is_not_supported() =>
        Assert.Throws<NotSupportedException>(() => InvoiceCalculator.VatRate("XX"));

    [Fact]
    public void Zero_quantity_is_rejected() =>
        Assert.Throws<ArgumentOutOfRangeException>(() => _calculator.Calculate(Request("PT", new InvoiceLine("SKU-4", 0, 10m))));
}
