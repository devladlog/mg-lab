namespace ContosoBilling.XunitTests;

/// <summary>The tests that kill the boundary mutant: exactly at the threshold, and one cent below.</summary>
public class BoundaryTests
{
    [Theory]
    [InlineData("999.99", "0")]
    [InlineData("1000.00", "0.05")]
    [InlineData("1000.01", "0.05")]
    public void Volume_discount_starts_exactly_at_the_threshold(string subtotal, string expectedRate) =>
        Assert.Equal(decimal.Parse(expectedRate), InvoiceCalculator.VolumeDiscountRate(decimal.Parse(subtotal)));
}
