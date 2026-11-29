using Contoso.Data.Services;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Options;

namespace Contoso.Data;

public static class DiDemos
{
    public static Task Lifetimes(IServiceProvider sp)
    {
        foreach (var name in new[] { "scope A", "scope B" })
        {
            using var scope = sp.CreateScope();
            var s = scope.ServiceProvider;
            Console.WriteLine($"{name}: transient #{s.GetRequiredService<RequestClock>().Number} #{s.GetRequiredService<RequestClock>().Number}" +
                              $" | scoped #{s.GetRequiredService<UnitOfWork>().Number} #{s.GetRequiredService<UnitOfWork>().Number}" +
                              $" | singleton #{s.GetRequiredService<PriceList>().Number} #{s.GetRequiredService<PriceList>().Number}");
        }
        return Task.CompletedTask;
    }

    public static Task Captive(IServiceProvider _)
    {
        var services = new ServiceCollection();
        services.AddScoped<UnitOfWork>();
        services.AddSingleton<PriceCache>();      // singleton -> scoped: captive dependency

        using (var provider = services.BuildServiceProvider())
        {
            foreach (var name in new[] { "scope A", "scope B" })
            {
                using var scope = provider.CreateScope();
                Console.WriteLine($"{name}: own UnitOfWork #{scope.ServiceProvider.GetRequiredService<UnitOfWork>().Number}, " +
                                  $"cache holds #{scope.ServiceProvider.GetRequiredService<PriceCache>().UnitOfWork.Number}");
            }
        }

        try
        {
            using var validated = services.BuildServiceProvider(new ServiceProviderOptions { ValidateScopes = true, ValidateOnBuild = true });
        }
        catch (AggregateException ex)
        {
            var message = ex.InnerExceptions[0].Message;
            Console.WriteLine($"ValidateOnBuild: {message[message.IndexOf("Cannot consume")..]}");
        }
        return Task.CompletedTask;
    }

    public static Task Keyed(IServiceProvider sp)
    {
        var checkout = sp.GetRequiredService<Checkout>();
        Console.WriteLine(checkout.Quote(60m));
        Console.WriteLine(checkout.Quote(150m));
        var express = sp.GetRequiredKeyedService<IShippingCalculator>("express");
        Console.WriteLine($"resolved by key 'express': {express.GetType().Name}");
        return Task.CompletedTask;
    }

    public static Task Options(IServiceProvider sp)
    {
        var o = sp.GetRequiredService<IOptions<ShippingOptions>>().Value;
        Console.WriteLine($"free shipping from {o.FreeShippingThreshold}, standard {o.StandardFee}, express {o.ExpressFee}");
        return Task.CompletedTask;
    }
}
