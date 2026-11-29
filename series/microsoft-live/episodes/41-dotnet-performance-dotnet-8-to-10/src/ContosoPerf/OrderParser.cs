using System.Globalization;

namespace Contoso.Perf;

public readonly record struct OrderRow(int Id, string Country, int Quantity, decimal UnitPrice);

/// <summary>Two ways to parse "id;country;quantity;price" lines. Same result, very different allocations.</summary>
public static class OrderParser
{
    public static OrderRow ParseWithSplit(string line)
    {
        var parts = line.Split(';');          // a new array and four new strings per line
        return new OrderRow(int.Parse(parts[0]), parts[1], int.Parse(parts[2]),
            decimal.Parse(parts[3], CultureInfo.InvariantCulture));
    }

    public static OrderRow ParseWithSpan(string line)
    {
        ReadOnlySpan<char> rest = line;       // slices of the original string: no copies
        var id = int.Parse(Next(ref rest));
        var country = Country(Next(ref rest));
        var quantity = int.Parse(Next(ref rest));
        var price = decimal.Parse(rest, CultureInfo.InvariantCulture);
        return new OrderRow(id, country, quantity, price);
    }

    private static ReadOnlySpan<char> Next(ref ReadOnlySpan<char> rest)
    {
        var i = rest.IndexOf(';');
        var field = rest[..i];
        rest = rest[(i + 1)..];
        return field;
    }

    // a handful of known values: return cached strings instead of allocating a new one per line
    private static string Country(ReadOnlySpan<char> code) => code switch
    {
        "PT" => "PT",
        "DE" => "DE",
        "FR" => "FR",
        "ES" => "ES",
        _ => code.ToString(),
    };

    public static string[] SampleLines(int count)
    {
        string[] countries = ["PT", "DE", "FR", "ES"];
        return Enumerable.Range(1, count)
            .Select(i => $"{i};{countries[i % 4]};{1 + i % 9};{(5 + i % 50).ToString(CultureInfo.InvariantCulture)}.90")
            .ToArray();
    }
}
