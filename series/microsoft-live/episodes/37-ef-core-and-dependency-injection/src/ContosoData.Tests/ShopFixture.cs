using Contoso.Data;
using Contoso.Data.Data;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace ContosoData.Tests;

/// <summary>The app's real registrations on a private SQLite in-memory database (kept alive by one open connection).</summary>
public sealed class ShopFixture : IAsyncLifetime
{
    private readonly SqliteConnection _connection = new($"Data Source=shop-{Guid.NewGuid():N};Mode=Memory;Cache=Shared");
    public ServiceProvider Services { get; private set; } = null!;

    public async Task InitializeAsync()
    {
        await _connection.OpenAsync();
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string, string?>
        {
            ["Shipping:FreeShippingThreshold"] = "100",
            ["Shipping:StandardFee"] = "4.90",
            ["Shipping:ExpressFee"] = "12.50",
        }).Build();
        var services = new ServiceCollection().AddSingleton<IConfiguration>(config);
        services.AddShop(_connection.ConnectionString);
        Services = services.BuildServiceProvider(new ServiceProviderOptions { ValidateScopes = true, ValidateOnBuild = true });
        using var scope = Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        await db.Database.MigrateAsync();
        await Seeder.SeedAsync(db);
    }

    public async Task DisposeAsync()
    {
        await Services.DisposeAsync();
        await _connection.DisposeAsync();
    }

    public ShopContext NewContext() => Services.GetRequiredService<IDbContextFactory<ShopContext>>().CreateDbContext();
}
