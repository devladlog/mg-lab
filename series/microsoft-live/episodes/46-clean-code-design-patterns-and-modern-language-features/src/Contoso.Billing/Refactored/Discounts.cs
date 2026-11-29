namespace Contoso.Billing.Refactored;

// Strategy: one small class per rule, chosen at runtime. Open for new tiers, closed for modification.
public interface IDiscountPolicy
{
    decimal DiscountFor(decimal subtotal);
}

public sealed class GoldDiscount : IDiscountPolicy
{
    public decimal DiscountFor(decimal subtotal) => subtotal * (subtotal > 1000m ? 0.15m : 0.10m);
}

public sealed class SilverDiscount : IDiscountPolicy
{
    public decimal DiscountFor(decimal subtotal) => subtotal > 1000m ? subtotal * 0.05m : 0m;
}

public sealed class StaffDiscount : IDiscountPolicy
{
    public decimal DiscountFor(decimal subtotal) => subtotal * 0.30m;
}

public sealed class NoDiscount : IDiscountPolicy
{
    public decimal DiscountFor(decimal subtotal) => 0m;
}

// Factory: the only place that knows which class belongs to which tier.
public static class DiscountPolicies
{
    public static IDiscountPolicy For(Tier tier) => tier switch
    {
        Tier.Gold => new GoldDiscount(),
        Tier.Silver => new SilverDiscount(),
        Tier.Staff => new StaffDiscount(),
        Tier.Standard => new NoDiscount(),
        _ => throw new ArgumentOutOfRangeException(nameof(tier), tier, "unknown tier"),
    };
}
