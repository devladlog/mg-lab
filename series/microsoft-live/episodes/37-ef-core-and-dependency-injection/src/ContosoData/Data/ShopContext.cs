using Microsoft.EntityFrameworkCore;

namespace Contoso.Data.Data;

public class ShopContext(DbContextOptions<ShopContext> options) : DbContext(options)
{
    public DbSet<Customer> Customers => Set<Customer>();
    public DbSet<Product> Products => Set<Product>();
    public DbSet<Order> Orders => Set<Order>();
    public DbSet<OrderLine> OrderLines => Set<OrderLine>();

    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<Customer>().Property(c => c.Name).HasMaxLength(100);
        model.Entity<Product>().HasIndex(p => p.Sku).IsUnique();
        model.Entity<Product>().Property(p => p.Price).HasPrecision(10, 2);
        model.Entity<Order>().Property(o => o.Status).HasConversion<string>().HasMaxLength(20);
        model.Entity<Order>()
            .HasOne(o => o.Customer).WithMany(c => c.Orders)
            .HasForeignKey(o => o.CustomerId);
        model.Entity<OrderLine>().Property(l => l.UnitPrice).HasPrecision(10, 2);
    }
}
