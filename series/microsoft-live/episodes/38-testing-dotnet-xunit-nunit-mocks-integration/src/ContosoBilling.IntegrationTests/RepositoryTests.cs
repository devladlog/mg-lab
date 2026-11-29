using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;

namespace ContosoBilling.IntegrationTests;

/// <summary>Real EF Core, real SQL, SQLite in memory: one database per test class, deleted with the connection.</summary>
public sealed class RepositoryTests : IAsyncLifetime
{
    private readonly SqliteConnection _connection = new("Data Source=:memory:");
    private BillingDb _db = null!;

    public async ValueTask InitializeAsync()
    {
        await _connection.OpenAsync();
        _db = new BillingDb(new DbContextOptionsBuilder<BillingDb>().UseSqlite(_connection).Options);
        await _db.Database.EnsureCreatedAsync();
    }

    public async ValueTask DisposeAsync()
    {
        await _db.DisposeAsync();
        await _connection.DisposeAsync();
    }

    [Fact]
    public async Task Saved_invoice_can_be_found_again()
    {
        var repository = new EfInvoiceRepository(_db);
        var id = await repository.SaveAsync(new InvoiceEntity { CustomerId = "C-001", Country = "PT", Total = 123m },
            TestContext.Current.CancellationToken);
        var found = await repository.FindAsync(id, TestContext.Current.CancellationToken);
        Assert.Equal(123m, found!.Total);
    }

    [Fact]
    public async Task ForCustomer_returns_only_that_customers_invoices_in_order()
    {
        var repository = new EfInvoiceRepository(_db);
        foreach (var (customer, total) in new[] { ("C-001", 10m), ("C-002", 20m), ("C-001", 30m) })
            await repository.SaveAsync(new InvoiceEntity { CustomerId = customer, Country = "DE", Total = total },
                TestContext.Current.CancellationToken);
        var invoices = await repository.ForCustomerAsync("C-001", TestContext.Current.CancellationToken);
        Assert.Equal([10m, 30m], invoices.Select(i => i.Total));
    }
}
