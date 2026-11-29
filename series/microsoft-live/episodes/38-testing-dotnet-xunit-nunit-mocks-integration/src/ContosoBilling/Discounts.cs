namespace Contoso.Billing;

public interface ICustomerDirectory
{
    Task<bool> IsLoyalAsync(string customerId, CancellationToken cancellationToken = default);
}

public interface IInvoiceRepository
{
    Task<int> SaveAsync(InvoiceEntity invoice, CancellationToken cancellationToken = default);
    Task<InvoiceEntity?> FindAsync(int id, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<InvoiceEntity>> ForCustomerAsync(string customerId, CancellationToken cancellationToken = default);
}

/// <summary>Extra discount: 2 % for loyal customers, plus 3 % in November (Contoso's anniversary month).</summary>
public class DiscountPolicy(ICustomerDirectory customers, TimeProvider clock)
{
    public async Task<decimal> ExtraRateAsync(string customerId, CancellationToken cancellationToken = default)
    {
        var rate = await customers.IsLoyalAsync(customerId, cancellationToken) ? 0.02m : 0m;
        if (clock.GetUtcNow().Month == 11) rate += 0.03m;
        return rate;
    }
}

/// <summary>Calculates, applies the policy and stores the invoice.</summary>
public class BillingService(InvoiceCalculator calculator, DiscountPolicy policy, IInvoiceRepository repository, TimeProvider clock)
{
    public async Task<(int Id, Invoice Invoice)> IssueAsync(InvoiceRequest request, CancellationToken cancellationToken = default)
    {
        var extra = await policy.ExtraRateAsync(request.CustomerId, cancellationToken);
        var invoice = calculator.Calculate(request, extra);
        var id = await repository.SaveAsync(new InvoiceEntity
        {
            CustomerId = invoice.CustomerId,
            Country = invoice.Country,
            Total = invoice.Total,
            IssuedAt = clock.GetUtcNow(),
        }, cancellationToken);
        return (id, invoice);
    }
}
