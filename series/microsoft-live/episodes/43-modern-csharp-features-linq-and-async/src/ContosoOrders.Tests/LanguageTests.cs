using System.Globalization;

namespace Contoso.Orders.Tests;

public class LanguageTests
{
    static Order Get(string id) => SampleData.Orders.Single(o => o.Id == id);

    [Theory]
    [InlineData("SO-1001", "0.15")]
    [InlineData("SO-1002", "0")]
    [InlineData("SO-1004", "0.10")]
    [InlineData("SO-1005", "0.07")]
    public void Discount_follows_the_first_matching_arm(string id, string expected) =>
        Assert.Equal(decimal.Parse(expected, CultureInfo.InvariantCulture), Pricing.DiscountRate(Get(id)));

    [Theory]
    [InlineData("SO-1006", "nothing to ship")]
    [InlineData("SO-1002", "single parcel (LAMP-03)")]
    [InlineData("SO-1003", "pallet")]
    [InlineData("SO-1005", "freight")]
    [InlineData("SO-1001", "standard parcel")]
    public void Shipping_uses_list_patterns(string id, string expected) =>
        Assert.Equal(expected, Pricing.Shipping(Get(id)));

    [Fact]
    public void Unknown_country_has_no_vat_rule() =>
        Assert.Throws<ArgumentOutOfRangeException>(() =>
            Pricing.VatRate(new("C-9", "Nobody", Tier.Standard, "XX")));

    [Fact]
    public void Records_compare_by_value_but_lists_inside_compare_by_reference()
    {
        var line = new OrderLine("CHAIR-01", 4, 189.00m);
        Assert.Equal(line, line with { });
        var o1 = new Order("SO-9", SampleData.Alex, [line], new(2026, 11, 9));
        var o2 = new Order("SO-9", SampleData.Alex, [line], new(2026, 11, 9));
        Assert.NotEqual(o1, o2);
        Assert.Equal(o1, o1 with { });
    }

    [Fact]
    public void Extension_members_and_field_keyword()
    {
        Assert.True(Get("SO-1001").IsLarge);
        Assert.False(Get("SO-1002").IsLarge);
        Assert.Equal(1356.60m, Get("SO-1001").NetTotal());
        Assert.Equal("trimmed", new OrderNote { Text = "  trimmed  " }.Text);
    }

    [Fact]
    public void Null_conditional_assignment_skips_the_right_side_when_the_target_is_null()
    {
        Shipment? missing = null;
        var calls = 0;
        missing?.Carrier = $"carrier {++calls}";
        Assert.Equal(0, calls);
    }

    [Fact]
    public void Primary_constructor_service_uses_the_injected_clock()
    {
        var store = new InMemoryOrderStore(SampleData.Orders);
        var clock = new FixedClock(new(2026, 11, 6, 9, 0, 0, TimeSpan.Zero));
        var service = new OrderService(store, clock);
        Assert.Equal(["SO-1004", "SO-1005", "SO-1006"],
            service.PlacedInLastDays(3).Select(o => o.Id));
    }

    [Fact]
    public void Total_includes_discount_and_vat() =>
        Assert.Equal(new Money(1668.62m, "EUR"), Pricing.Total(Get("SO-1001")));
}
