using Contoso.Data.Data;
using Contoso.Data.Services;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace Contoso.Data;

public static class Registration
{
    public static IServiceCollection AddShop(this IServiceCollection services, string connectionString)
    {
        services.AddSingleton(TimeProvider.System);
        services.AddSingleton<QueryCounter>();
        services.AddSingleton<AuditInterceptor>();

        // registers IDbContextFactory<ShopContext> (singleton) and ShopContext itself (scoped)
        services.AddDbContextFactory<ShopContext>((sp, options) => options
            .UseSqlite(connectionString)
            .AddInterceptors(sp.GetRequiredService<QueryCounter>(), sp.GetRequiredService<AuditInterceptor>()));

        services.AddOptions<ShippingOptions>()
            .BindConfiguration(ShippingOptions.Section)
            .ValidateDataAnnotations()
            .ValidateOnStart();

        services.AddSingleton<IShippingCalculator, StandardShipping>();
        services.AddKeyedSingleton<IShippingCalculator, StandardShipping>("standard");
        services.AddKeyedSingleton<IShippingCalculator, ExpressShipping>("express");
        services.AddTransient<Checkout>();

        services.AddTransient<RequestClock>();
        services.AddScoped<UnitOfWork>();
        services.AddSingleton<PriceList>();
        return services;
    }
}
