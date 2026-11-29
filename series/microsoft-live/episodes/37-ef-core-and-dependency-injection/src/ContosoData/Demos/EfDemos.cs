using System.Diagnostics;
using Contoso.Data.Data;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace Contoso.Data;

public static class EfDemos
{
    private static readonly Func<ShopContext, int, Task<Order?>> OrderById =
        EF.CompileAsyncQuery((ShopContext db, int id) => db.Orders.FirstOrDefault(o => o.Id == id));

    public static async Task Migrate(IServiceProvider sp)
    {
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        await db.Database.MigrateAsync();
        await Seeder.SeedAsync(db);
        Console.WriteLine($"migrations applied: {string.Join(", ", await db.Database.GetAppliedMigrationsAsync())}");
        Console.WriteLine($"customers {await db.Customers.CountAsync()}, products {await db.Products.CountAsync()}, " +
                          $"orders {await db.Orders.CountAsync()}, lines {await db.OrderLines.CountAsync()}");
    }

    public static async Task Sql(IServiceProvider sp)
    {
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        sp.GetRequiredService<QueryCounter>().Echo = true;
        var top = await db.Customers
            .Where(c => c.Country == "PT")
            .Select(c => new { c.Name, Orders = c.Orders.Count(o => o.Status != OrderStatus.Cancelled) })
            .OrderByDescending(x => x.Orders)
            .Take(3)
            .ToListAsync();
        foreach (var row in top) Console.WriteLine($"{row.Name}: {row.Orders} orders");
    }

    public static async Task NPlusOne(IServiceProvider sp)
    {
        var counter = sp.GetRequiredService<QueryCounter>();
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();

        counter.Reset();
        var orders = await db.Orders.Where(o => o.Status == OrderStatus.Shipped).OrderBy(o => o.Id).Take(20).ToListAsync();
        var units = 0;
        foreach (var order in orders)       // one more query per order: N+1
            units += await db.OrderLines.Where(l => l.OrderId == order.Id).SumAsync(l => l.Quantity);
        Console.WriteLine($"loop:       {orders.Count} orders, {units} units, {counter.Count} queries");

        counter.Reset();
        var withLines = await db.Orders.AsNoTracking().Where(o => o.Status == OrderStatus.Shipped).OrderBy(o => o.Id).Take(20)
            .Include(o => o.Lines).ToListAsync();
        Console.WriteLine($"Include:    {withLines.Count} orders, {withLines.Sum(o => o.Lines.Sum(l => l.Quantity))} units, {counter.Count} query");

        counter.Reset();
        var totals = await db.Orders.Where(o => o.Status == OrderStatus.Shipped).OrderBy(o => o.Id).Take(20)
            .Select(o => new { o.Id, Units = o.Lines.Sum(l => l.Quantity) }).ToListAsync();
        Console.WriteLine($"projection: {totals.Count} orders, {totals.Sum(t => t.Units)} units, {counter.Count} query");
    }

    public static async Task Tracking(IServiceProvider sp)
    {
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        var tracked = await db.OrderLines.Include(l => l.Product).ToListAsync();
        Console.WriteLine($"tracked:    {tracked.Count} lines, change tracker holds {db.ChangeTracker.Entries().Count()} entities");
        db.ChangeTracker.Clear();
        var plain = await db.OrderLines.AsNoTracking().Include(l => l.Product).ToListAsync();
        Console.WriteLine($"no-tracking: {plain.Count} lines, change tracker holds {db.ChangeTracker.Entries().Count()} entities");
        Console.WriteLine($"same product object? tracked {ReferenceEquals(tracked[0].Product, tracked.First(l => l != tracked[0] && l.ProductId == tracked[0].ProductId).Product)}, " +
                          $"no-tracking {ReferenceEquals(plain[0].Product, plain.First(l => l != plain[0] && l.ProductId == plain[0].ProductId).Product)}");

        var factory = sp.GetRequiredService<IDbContextFactory<ShopContext>>();
        foreach (var mode in new[] { "tracked", "no-tracking", "tracked", "no-tracking" })
        {
            var watch = Stopwatch.StartNew();
            for (var i = 0; i < 20; i++)
            {
                await using var ctx = await factory.CreateDbContextAsync();
                var query = ctx.OrderLines.Include(l => l.Product);
                _ = mode == "tracked" ? await query.ToListAsync() : await query.AsNoTracking().ToListAsync();
            }
            Console.WriteLine($"20 reads {mode,-11} {watch.ElapsedMilliseconds,5} ms");
        }
    }

    public static async Task Split(IServiceProvider sp)
    {
        var counter = sp.GetRequiredService<QueryCounter>();
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        var single = db.Customers.Include(c => c.Orders).ThenInclude(o => o.Lines);
        var countSql = "SELECT COUNT(*) AS Value FROM (" + single.ToQueryString() + ")";   // generated by EF, no user input
        var rows = await db.Database.SqlQueryRaw<int>(countSql).SingleAsync();

        counter.Reset();
        var a = await single.AsNoTracking().ToListAsync();
        Console.WriteLine($"single query: {counter.Count} SQL statement, {rows} joined rows for {a.Count} customers");

        counter.Reset();
        counter.Echo = true;
        var b = await single.AsNoTracking().AsSplitQuery().ToListAsync();
        counter.Echo = false;
        Console.WriteLine($"split query:  {counter.Count} SQL statements, rows {b.Count} + {b.Sum(c => c.Orders.Count)} + " +
                          $"{b.Sum(c => c.Orders.Sum(o => o.Lines.Count))}");
    }

    public static async Task Compiled(IServiceProvider sp)
    {
        var factory = sp.GetRequiredService<IDbContextFactory<ShopContext>>();
        await using var db = await factory.CreateDbContextAsync();
        foreach (var round in new[] { 1, 2 })
        {
            var watch = Stopwatch.StartNew();
            for (var i = 1; i <= 5000; i++) _ = await db.Orders.AsNoTracking().FirstOrDefaultAsync(o => o.Id == i % 200 + 1);
            var normal = watch.ElapsedMilliseconds;
            watch.Restart();
            for (var i = 1; i <= 5000; i++) _ = await OrderById(db, i % 200 + 1);
            Console.WriteLine($"round {round}: 5000 lookups, LINQ {normal} ms, compiled {watch.ElapsedMilliseconds} ms");
            db.ChangeTracker.Clear();
        }
    }

    public static async Task Bulk(IServiceProvider sp)
    {
        var counter = sp.GetRequiredService<QueryCounter>();
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        var cutoff = new DateOnly(2026, 2, 1);

        counter.Reset();
        var old = await db.Orders.Where(o => o.Status == OrderStatus.Placed && o.Placed < cutoff).ToListAsync();
        foreach (var o in old) o.Status = OrderStatus.Cancelled;
        await db.SaveChangesAsync();
        Console.WriteLine($"SaveChanges:   {old.Count} rows, {counter.Count} commands");

        counter.Reset();
        counter.Echo = true;
        var changed = await db.Orders
            .Where(o => o.Status == OrderStatus.Placed && o.Placed < cutoff.AddMonths(1))
            .ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, OrderStatus.Cancelled));
        counter.Echo = false;
        Console.WriteLine($"ExecuteUpdate: {changed} rows, {counter.Count} command");
    }

    public static async Task Audit(IServiceProvider sp)
    {
        using var scope = sp.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<ShopContext>();
        var order = new Order { CustomerId = 1, Placed = new DateOnly(2026, 11, 24) };
        db.Add(order);
        await db.SaveChangesAsync();
        Console.WriteLine($"new order {order.Id}: created stamped {order.CreatedAt != default}, updated {order.UpdatedAt?.ToString() ?? "null"}");
        order.Status = OrderStatus.Shipped;
        await db.SaveChangesAsync();
        Console.WriteLine($"after SaveChanges: updated stamped {order.UpdatedAt is not null}");
        await db.Orders.Where(o => o.Id == order.Id).ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, OrderStatus.Cancelled));
        var reloaded = await db.Orders.AsNoTracking().SingleAsync(o => o.Id == order.Id);
        Console.WriteLine($"after ExecuteUpdate: status {reloaded.Status}, updated still {(reloaded.UpdatedAt == order.UpdatedAt ? "the old value" : "changed")} (interceptor not called)");
    }

    public static async Task Factory(IServiceProvider sp)
    {
        var factory = sp.GetRequiredService<IDbContextFactory<ShopContext>>();
        var countries = new[] { "PT", "DE", "FR", "ES" };
        var counts = await Task.WhenAll(countries.Select(async country =>
        {
            await using var db = await factory.CreateDbContextAsync();      // one context per task
            return (country, await db.Orders.CountAsync(o => o.Customer.Country == country));
        }));
        Console.WriteLine("one context per task: " + string.Join(", ", counts.Select(c => $"{c.country} {c.Item2}")));
    }
}
