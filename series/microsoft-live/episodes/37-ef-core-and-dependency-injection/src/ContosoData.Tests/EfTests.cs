using Contoso.Data.Data;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace ContosoData.Tests;

public class EfTests : IClassFixture<ShopFixture>
{
    private readonly ShopFixture _shop;
    private readonly QueryCounter _counter;

    public EfTests(ShopFixture shop)
    {
        _shop = shop;
        _counter = shop.Services.GetRequiredService<QueryCounter>();
    }

    [Fact]
    public async Task Migration_and_seed_create_the_expected_rows()
    {
        await using var db = _shop.NewContext();
        Assert.Equal(20, await db.Customers.CountAsync());
        Assert.Equal(10, await db.Products.CountAsync());
        Assert.True(await db.Orders.CountAsync() >= 200);
        Assert.Contains("Initial", string.Join(",", await db.Database.GetAppliedMigrationsAsync()));
    }

    [Fact]
    public async Task Model_has_no_pending_changes_against_the_migrations()
    {
        await using var db = _shop.NewContext();
        Assert.False(db.Database.HasPendingModelChanges());
    }

    [Fact]
    public async Task Projection_answers_in_one_query_where_a_loop_needs_n_plus_one()
    {
        await using var db = _shop.NewContext();
        var ids = await db.Orders.Where(o => o.Status == OrderStatus.Shipped).OrderBy(o => o.Id).Take(20).Select(o => o.Id).ToListAsync();

        _counter.Reset();
        var loop = 0;
        foreach (var id in ids) loop += await db.OrderLines.Where(l => l.OrderId == id).SumAsync(l => l.Quantity);
        var loopQueries = _counter.Count;

        _counter.Reset();
        var projected = await db.Orders.Where(o => ids.Contains(o.Id)).Select(o => o.Lines.Sum(l => l.Quantity)).ToListAsync();
        Assert.Equal(20, loopQueries);
        Assert.Equal(1, _counter.Count);
        Assert.Equal(loop, projected.Sum());
    }

    [Fact]
    public async Task NoTracking_leaves_the_change_tracker_empty_and_skips_identity_resolution()
    {
        await using var db = _shop.NewContext();
        var plain = await db.OrderLines.AsNoTracking().Include(l => l.Product).Where(l => l.ProductId == 1).ToListAsync();
        Assert.Empty(db.ChangeTracker.Entries());
        Assert.False(ReferenceEquals(plain[0].Product, plain[1].Product));
        var tracked = await db.OrderLines.Include(l => l.Product).Where(l => l.ProductId == 1).ToListAsync();
        Assert.Same(tracked[0].Product, tracked[1].Product);
    }

    [Fact]
    public async Task Split_query_sends_three_statements_and_returns_the_same_graph()
    {
        await using var db = _shop.NewContext();
        var query = db.Customers.AsNoTracking().Include(c => c.Orders).ThenInclude(o => o.Lines).OrderBy(c => c.Id);
        _counter.Reset();
        var single = await query.ToListAsync();
        Assert.Equal(1, _counter.Count);
        _counter.Reset();
        var split = await query.AsSplitQuery().ToListAsync();
        Assert.Equal(3, _counter.Count);
        Assert.Equal(single.Sum(c => c.Orders.Sum(o => o.Lines.Count)), split.Sum(c => c.Orders.Sum(o => o.Lines.Count)));
    }

    [Fact]
    public async Task Compiled_query_returns_the_same_entity_as_linq()
    {
        var compiled = EF.CompileAsyncQuery((ShopContext db, int id) => db.Orders.FirstOrDefault(o => o.Id == id));
        await using var db = _shop.NewContext();
        var a = await compiled(db, 42);
        var b = await db.Orders.FirstOrDefaultAsync(o => o.Id == 42);
        Assert.Same(a, b);   // same context, identity resolution
    }

    [Fact]
    public async Task ExecuteUpdate_is_one_command_and_bypasses_the_change_tracker()
    {
        await using var db = _shop.NewContext();
        var target = await db.Products.AsNoTracking().SingleAsync(p => p.Sku == "SKU-010");
        _counter.Reset();
        var rows = await db.Products.Where(p => p.Sku == "SKU-010")
            .ExecuteUpdateAsync(s => s.SetProperty(p => p.Name, "Contoso part 10 (renamed)"));
        Assert.Equal(1, rows);
        Assert.Equal(1, _counter.Count);
        Assert.Empty(db.ChangeTracker.Entries());
        Assert.Equal("Contoso part 10 (renamed)", (await db.Products.AsNoTracking().SingleAsync(p => p.Id == target.Id)).Name);
    }

    [Fact]
    public async Task Audit_interceptor_stamps_on_SaveChanges_but_not_on_ExecuteUpdate()
    {
        await using var db = _shop.NewContext();
        var order = new Order { CustomerId = 2, Placed = new DateOnly(2026, 11, 24) };
        db.Add(order);
        await db.SaveChangesAsync();
        Assert.NotEqual(default, order.CreatedAt);
        Assert.Null(order.UpdatedAt);

        order.Status = OrderStatus.Shipped;
        await db.SaveChangesAsync();
        var stamped = order.UpdatedAt;
        Assert.NotNull(stamped);

        await db.Orders.Where(o => o.Id == order.Id).ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, OrderStatus.Cancelled));
        var reloaded = await db.Orders.AsNoTracking().SingleAsync(o => o.Id == order.Id);
        Assert.Equal(OrderStatus.Cancelled, reloaded.Status);
        Assert.Equal(stamped, reloaded.UpdatedAt);
    }

    [Fact]
    public async Task Enum_is_stored_as_text()
    {
        await using var db = _shop.NewContext();
        var sql = db.Orders.Where(o => o.Status == OrderStatus.Shipped).ToQueryString();
        Assert.Contains("'Shipped'", sql);
    }

    [Fact]
    public async Task Sku_is_unique()
    {
        await using var db = _shop.NewContext();
        db.Add(new Product { Sku = "SKU-001", Name = "duplicate", Price = 1m });
        await Assert.ThrowsAsync<DbUpdateException>(() => db.SaveChangesAsync());
    }

    [Fact]
    public async Task Factory_gives_each_parallel_task_its_own_context()
    {
        var factory = _shop.Services.GetRequiredService<IDbContextFactory<ShopContext>>();
        var counts = await Task.WhenAll(new[] { "PT", "DE", "FR", "ES", "NL" }.Select(async country =>
        {
            await using var db = await factory.CreateDbContextAsync();
            return await db.Customers.CountAsync(c => c.Country == country);
        }));
        Assert.Equal(20, counts.Sum());
    }
}
