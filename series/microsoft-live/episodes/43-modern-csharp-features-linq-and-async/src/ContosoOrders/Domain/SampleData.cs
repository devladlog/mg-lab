namespace Contoso.Orders;

/// <summary>Fictional Contoso customers and orders used by every demo and test.</summary>
public static class SampleData
{
    public static readonly Customer Alex = new("C-001", "Alex Demo", Tier.Gold, "PT");
    public static readonly Customer Sam = new("C-002", "Sam Demo", Tier.Silver, "ES");
    public static readonly Customer Jordan = new("C-003", "Jordan Demo", Tier.Standard, "DE");
    public static readonly Customer Riley = new("C-004", "Riley Demo", Tier.Gold, "PT");

    public static IReadOnlyList<Order> Orders { get; } =
    [
        new("SO-1001", Alex, [new("CHAIR-01", 4, 189.00m), new("DESK-02", 2, 420.00m)],
            new(2026, 11, 2)),
        new("SO-1002", Sam, [new("LAMP-03", 1, 39.90m)], new(2026, 11, 3)),
        new("SO-1003", Jordan, [new("CABLE-04", 250, 2.50m), new("HUB-05", 120, 24.00m)],
            new(2026, 11, 3)),
        new("SO-1004", Riley, [new("SCREEN-06", 1, 649.00m)], new(2026, 11, 4)),
        new("SO-1005", Sam, [new("CHAIR-01", 1, 189.00m), new("LAMP-03", 2, 39.90m),
            new("MAT-07", 1, 25.00m), new("DESK-02", 1, 420.00m), new("HUB-05", 1, 24.00m)],
            new(2026, 11, 5)),
        new("SO-1006", Jordan, [], new(2026, 11, 6)),
    ];
}
