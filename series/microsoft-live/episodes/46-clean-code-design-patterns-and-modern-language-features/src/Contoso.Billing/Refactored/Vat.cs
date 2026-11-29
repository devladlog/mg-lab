namespace Contoso.Billing.Refactored;

public interface IVatTable
{
    decimal RateFor(string country);
}

public sealed class VatTable : IVatTable
{
    private static readonly Dictionary<string, decimal> Rates = new(StringComparer.OrdinalIgnoreCase)
    {
        ["PT"] = 0.23m,
        ["DE"] = 0.19m,
        ["FR"] = 0.20m,
    };

    public decimal RateFor(string country) => Rates.GetValueOrDefault(country, 0m);
}
