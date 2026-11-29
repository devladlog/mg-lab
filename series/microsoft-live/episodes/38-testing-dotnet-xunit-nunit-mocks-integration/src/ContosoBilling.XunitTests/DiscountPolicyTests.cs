using Microsoft.Extensions.Time.Testing;
using Moq;
using NSubstitute;

namespace ContosoBilling.XunitTests;

public class DiscountPolicyTests
{
    private static readonly DateTimeOffset October = new(2026, 10, 15, 9, 0, 0, TimeSpan.Zero);
    private static readonly DateTimeOffset November = new(2026, 11, 24, 9, 0, 0, TimeSpan.Zero);

    [Fact]
    public async Task Loyal_customer_in_October_gets_2_percent_with_Moq()
    {
        var customers = new Mock<ICustomerDirectory>();
        customers.Setup(c => c.IsLoyalAsync("C-001", It.IsAny<CancellationToken>())).ReturnsAsync(true);
        var policy = new DiscountPolicy(customers.Object, new FakeTimeProvider(October));

        Assert.Equal(0.02m, await policy.ExtraRateAsync("C-001", TestContext.Current.CancellationToken));
        customers.Verify(c => c.IsLoyalAsync("C-001", It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task Loyal_customer_in_October_gets_2_percent_with_NSubstitute()
    {
        var customers = Substitute.For<ICustomerDirectory>();
        customers.IsLoyalAsync("C-001", Arg.Any<CancellationToken>()).Returns(true);
        var policy = new DiscountPolicy(customers, new FakeTimeProvider(October));

        Assert.Equal(0.02m, await policy.ExtraRateAsync("C-001", TestContext.Current.CancellationToken));
        await customers.Received(1).IsLoyalAsync("C-001", Arg.Any<CancellationToken>());
    }

    [Fact]
    public async Task November_adds_3_percent_with_a_fake_clock_instead_of_a_mock()
    {
        var clock = new FakeTimeProvider(October);
        var policy = new DiscountPolicy(new StaticCustomerDirectory(), clock);
        Assert.Equal(0m, await policy.ExtraRateAsync("C-042", TestContext.Current.CancellationToken));

        clock.SetUtcNow(November);
        Assert.Equal(0.03m, await policy.ExtraRateAsync("C-042", TestContext.Current.CancellationToken));
        Assert.Equal(0.05m, await policy.ExtraRateAsync("C-007", TestContext.Current.CancellationToken));
    }
}
