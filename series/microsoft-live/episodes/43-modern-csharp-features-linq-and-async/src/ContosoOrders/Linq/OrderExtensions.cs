namespace Contoso.Orders;

// C# 14 extension members: extension properties and methods grouped by receiver.
public static class OrderExtensions
{
    extension(Order order)
    {
        public bool IsLarge => order.Subtotal >= 1000m;

        public decimal NetTotal() =>
            Math.Round(order.Subtotal * (1 - Pricing.DiscountRate(order)), 2);
    }

    extension<T>(IEnumerable<T> source)
    {
        // A custom LINQ operator: lazy like the built-in ones; runs an action as each item flows past.
        public IEnumerable<T> Tap(Action<T> action)
        {
            foreach (var item in source)
            {
                action(item);
                yield return item;
            }
        }

        public IEnumerable<T> WhereIf(bool condition, Func<T, bool> predicate) =>
            condition ? source.Where(predicate) : source;
    }
}
