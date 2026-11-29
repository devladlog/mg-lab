namespace ContosoBilling.NUnitTests;

[TestFixture]
public class InvoiceCalculatorNUnitTests
{
    private InvoiceCalculator _calculator = null!;

    [SetUp]
    public void SetUp() => _calculator = new InvoiceCalculator();

    [Test]
    public void Small_order_in_Portugal()
    {
        var invoice = _calculator.Calculate(new InvoiceRequest("C-042", "PT", [new InvoiceLine("SKU-1", 2, 50m)]));

        Assert.Multiple(() =>
        {
            Assert.That(invoice.Subtotal, Is.EqualTo(100m));
            Assert.That(invoice.Vat, Is.EqualTo(23m));
            Assert.That(invoice.Total, Is.EqualTo(123m));
        });
    }

    [TestCase("PT", 0.23)]
    [TestCase("DE", 0.19)]
    [TestCase("FR", 0.20)]
    [TestCase("ES", 0.21)]
    public void Vat_rate_per_country(string country, double expected) =>
        Assert.That(InvoiceCalculator.VatRate(country), Is.EqualTo((decimal)expected));

    private static IEnumerable<TestCaseData> Thresholds()
    {
        yield return new TestCaseData(999.99m).Returns(0m);
        yield return new TestCaseData(1000m).Returns(0.05m);
    }

    [TestCaseSource(nameof(Thresholds))]
    public decimal Volume_discount_rate(decimal subtotal) => InvoiceCalculator.VolumeDiscountRate(subtotal);

    [Test]
    public void Unknown_country_throws() =>
        Assert.That(() => InvoiceCalculator.VatRate("XX"), Throws.TypeOf<NotSupportedException>().With.Message.Contains("XX"));
}
