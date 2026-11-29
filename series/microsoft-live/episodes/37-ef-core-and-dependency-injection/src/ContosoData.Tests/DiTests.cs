using Contoso.Data;
using Contoso.Data.Data;
using Contoso.Data.Services;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Options;

namespace ContosoData.Tests;

public class DiTests(ShopFixture shop) : IClassFixture<ShopFixture>
{
    [Fact]
    public void Transient_is_new_every_time()
    {
        using var scope = shop.Services.CreateScope();
        Assert.NotSame(scope.ServiceProvider.GetRequiredService<RequestClock>(), scope.ServiceProvider.GetRequiredService<RequestClock>());
    }

    [Fact]
    public void Scoped_is_shared_inside_a_scope_and_new_in_the_next()
    {
        using var a = shop.Services.CreateScope();
        using var b = shop.Services.CreateScope();
        Assert.Same(a.ServiceProvider.GetRequiredService<UnitOfWork>(), a.ServiceProvider.GetRequiredService<UnitOfWork>());
        Assert.NotSame(a.ServiceProvider.GetRequiredService<UnitOfWork>(), b.ServiceProvider.GetRequiredService<UnitOfWork>());
    }

    [Fact]
    public void Singleton_is_shared_across_scopes()
    {
        using var a = shop.Services.CreateScope();
        using var b = shop.Services.CreateScope();
        Assert.Same(a.ServiceProvider.GetRequiredService<PriceList>(), b.ServiceProvider.GetRequiredService<PriceList>());
    }

    [Fact]
    public void DbContext_is_scoped()
    {
        using var a = shop.Services.CreateScope();
        using var b = shop.Services.CreateScope();
        Assert.Same(a.ServiceProvider.GetRequiredService<ShopContext>(), a.ServiceProvider.GetRequiredService<ShopContext>());
        Assert.NotSame(a.ServiceProvider.GetRequiredService<ShopContext>(), b.ServiceProvider.GetRequiredService<ShopContext>());
    }

    [Fact]
    public void Captive_dependency_without_validation_keeps_one_scoped_instance_forever()
    {
        var services = new ServiceCollection().AddScoped<UnitOfWork>().AddSingleton<PriceCache>();
        using var provider = services.BuildServiceProvider();
        using var a = provider.CreateScope();
        using var b = provider.CreateScope();
        var captured = a.ServiceProvider.GetRequiredService<PriceCache>().UnitOfWork;
        Assert.Same(captured, b.ServiceProvider.GetRequiredService<PriceCache>().UnitOfWork);
        Assert.NotSame(captured, b.ServiceProvider.GetRequiredService<UnitOfWork>());
    }

    [Fact]
    public void Captive_dependency_is_rejected_by_ValidateOnBuild()
    {
        var services = new ServiceCollection().AddScoped<UnitOfWork>().AddSingleton<PriceCache>();
        var ex = Assert.Throws<AggregateException>(() =>
            services.BuildServiceProvider(new ServiceProviderOptions { ValidateScopes = true, ValidateOnBuild = true }));
        Assert.Contains("Cannot consume scoped service", ex.InnerExceptions[0].Message);
    }

    [Fact]
    public void Keyed_services_resolve_by_key_and_by_attribute()
    {
        Assert.IsType<ExpressShipping>(shop.Services.GetRequiredKeyedService<IShippingCalculator>("express"));
        Assert.IsType<StandardShipping>(shop.Services.GetRequiredService<IShippingCalculator>());
        var quote = shop.Services.GetRequiredService<Checkout>().Quote(150m);
        Assert.Equal("subtotal 150.00: standard 0.00, express 12.50", quote);
    }

    [Theory]
    [InlineData("60", "4.90")]
    [InlineData("100", "0")]
    [InlineData("99.99", "4.90")]
    public void Standard_shipping_is_free_from_the_threshold(string subtotal, string expected)
    {
        var shipping = shop.Services.GetRequiredService<IShippingCalculator>();
        Assert.Equal(decimal.Parse(expected), shipping.Cost(decimal.Parse(subtotal)));
    }

    [Fact]
    public void Options_validation_rejects_a_negative_fee()
    {
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string, string?>
        {
            ["Shipping:StandardFee"] = "-1",
        }).Build();
        var services = new ServiceCollection().AddSingleton<IConfiguration>(config);
        services.AddShop("Data Source=:memory:");
        using var provider = services.BuildServiceProvider();
        var ex = Assert.Throws<OptionsValidationException>(() => provider.GetRequiredService<IOptions<ShippingOptions>>().Value);
        Assert.Contains("StandardFee", ex.Message);
    }
}
