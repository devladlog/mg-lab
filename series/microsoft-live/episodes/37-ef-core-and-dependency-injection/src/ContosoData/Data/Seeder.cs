using Microsoft.EntityFrameworkCore;

namespace Contoso.Data.Data;

public static class Seeder
{
    private static readonly string[] Countries = ["PT", "DE", "FR", "ES", "NL"];

    /// <summary>Deterministic data: 20 customers, 10 products, 200 orders with 1 to 4 lines each.</summary>
    public static async Task SeedAsync(ShopContext db)
    {
        if (await db.Customers.AnyAsync()) return;
        var products = Enumerable.Range(1, 10)
            .Select(i => new Product { Sku = $"SKU-{i:D3}", Name = $"Contoso part {i}", Price = 5m * i })
            .ToList();
        var customers = Enumerable.Range(1, 20)
            .Select(i => new Customer { Name = $"Contoso customer {i:D2}", Country = Countries[i % Countries.Length] })
            .ToList();
        db.AddRange(products);
        db.AddRange(customers);
        for (var i = 0; i < 200; i++)
        {
            var order = new Order
            {
                Customer = customers[i % customers.Count],
                Placed = new DateOnly(2026, 1, 1).AddDays(i),
                Status = i % 10 == 0 ? OrderStatus.Cancelled : i % 3 == 0 ? OrderStatus.Shipped : OrderStatus.Placed,
            };
            for (var l = 0; l <= i % 4; l++)
            {
                var product = products[(i + l) % products.Count];
                order.Lines.Add(new OrderLine { Product = product, Quantity = 1 + (i + l) % 5, UnitPrice = product.Price });
            }
            db.Add(order);
        }
        await db.SaveChangesAsync();
    }
}
