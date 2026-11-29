using System.Diagnostics;
using System.Globalization;

namespace Contoso.Billing.Errors;

// Exceptions versus results for an expected failure: one bad amount in ten.
public static class AmountParsing
{
    public static decimal ParseOrThrow(string text) =>
        decimal.TryParse(text, NumberStyles.Number, CultureInfo.InvariantCulture, out var d) && d >= 0
            ? d
            : throw new FormatException($"not an amount: '{text}'");

    public static Result<decimal> Parse(string text) =>
        decimal.TryParse(text, NumberStyles.Number, CultureInfo.InvariantCulture, out var d) && d >= 0
            ? Result<decimal>.Ok(d)
            : Result<decimal>.Fail($"not an amount: '{text}'");

    public static string[] Sample(int n) =>
        Enumerable.Range(0, n).Select(i => i % 10 == 9 ? "n/a" : (i * 1.25m).ToString(CultureInfo.InvariantCulture)).ToArray();

    public static (int Failures, double Ms) WithExceptions(string[] input)
    {
        var sw = Stopwatch.StartNew();
        var failures = 0;
        foreach (var s in input)
        {
            try { ParseOrThrow(s); }
            catch (FormatException) { failures++; }
        }
        return (failures, sw.Elapsed.TotalMilliseconds);
    }

    public static (int Failures, double Ms) WithResults(string[] input)
    {
        var sw = Stopwatch.StartNew();
        var failures = input.Select(Parse).Count(r => !r.IsSuccess);
        return (failures, sw.Elapsed.TotalMilliseconds);
    }
}
