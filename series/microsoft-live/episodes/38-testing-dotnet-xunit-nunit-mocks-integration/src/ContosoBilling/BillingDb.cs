using Microsoft.EntityFrameworkCore;

namespace Contoso.Billing;

public class BillingDb(DbContextOptions<BillingDb> options) : DbContext(options)
{
    public DbSet<InvoiceEntity> Invoices => Set<InvoiceEntity>();

    protected override void OnModelCreating(ModelBuilder model) =>
        model.Entity<InvoiceEntity>().Property(i => i.Total).HasConversion<double>();   // SQLite: store as REAL
}

public class EfInvoiceRepository(BillingDb db) : IInvoiceRepository
{
    public async Task<int> SaveAsync(InvoiceEntity invoice, CancellationToken cancellationToken = default)
    {
        db.Invoices.Add(invoice);
        await db.SaveChangesAsync(cancellationToken);
        return invoice.Id;
    }

    public Task<InvoiceEntity?> FindAsync(int id, CancellationToken cancellationToken = default) =>
        db.Invoices.AsNoTracking().FirstOrDefaultAsync(i => i.Id == id, cancellationToken);

    public async Task<IReadOnlyList<InvoiceEntity>> ForCustomerAsync(string customerId, CancellationToken cancellationToken = default) =>
        await db.Invoices.AsNoTracking().Where(i => i.CustomerId == customerId).OrderBy(i => i.Id).ToListAsync(cancellationToken);
}

public class StaticCustomerDirectory : ICustomerDirectory
{
    private static readonly HashSet<string> Loyal = ["C-001", "C-007"];
    public Task<bool> IsLoyalAsync(string customerId, CancellationToken cancellationToken = default) =>
        Task.FromResult(Loyal.Contains(customerId));
}
