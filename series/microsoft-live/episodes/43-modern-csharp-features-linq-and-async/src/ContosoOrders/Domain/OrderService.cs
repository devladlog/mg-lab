namespace Contoso.Orders;

public interface IOrderStore
{
    IEnumerable<Order> All();
}

public sealed class InMemoryOrderStore(IEnumerable<Order> orders) : IOrderStore
{
    public int Reads { get; private set; }

    public IEnumerable<Order> All()
    {
        foreach (var order in orders)
        {
            Reads++;
            yield return order;
        }
    }
}

// C# 12 primary constructor: store and clock are parameters in scope in the whole class.
public sealed class OrderService(IOrderStore store, TimeProvider clock)
{
    public IEnumerable<Order> PlacedInLastDays(int days)
    {
        var today = DateOnly.FromDateTime(clock.GetUtcNow().UtcDateTime);
        return store.All().Where(o => o.Placed > today.AddDays(-days));
    }

    public string Describe() => $"{nameof(OrderService)} over {store.GetType().Name}";
}

public sealed class FixedClock(DateTimeOffset now) : TimeProvider
{
    public override DateTimeOffset GetUtcNow() => now;
}
