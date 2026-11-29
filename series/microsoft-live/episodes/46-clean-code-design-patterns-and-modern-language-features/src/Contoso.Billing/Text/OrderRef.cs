using System.Text.RegularExpressions;

namespace Contoso.Billing.Text;

// A regex you can read: verbose mode, named groups, generated at compile time, with a timeout.
public static partial class OrderRef
{
    [GeneratedRegex("""
        ^(?<prefix>CNT|FAB)      # company code
        -(?<year>20\d{2})        # four-digit year, 2000 to 2099
        -(?<number>\d{6})$       # six-digit order number
        """, RegexOptions.IgnorePatternWhitespace, matchTimeoutMilliseconds: 100)]
    private static partial Regex Pattern();

    public static Result<(string Prefix, int Year, int Number)> Parse(string text)
    {
        var m = Pattern().Match(text);
        if (!m.Success)
            return Result<(string, int, int)>.Fail($"not an order reference: '{text}'");
        return Result<(string, int, int)>.Ok((m.Groups["prefix"].Value, int.Parse(m.Groups["year"].Value),
            int.Parse(m.Groups["number"].Value)));
    }
}

// Gotcha: catastrophic backtracking. Nested quantifiers explode on input that almost matches.
public static class Redos
{
    public const string Evil = @"^(\w+\s?)*$";

    // A long run of word characters with one bad character at the end: almost a match, the worst case.
    public static string Input(int length) => new string('7', length) + "!";

    public static string Try(RegexOptions options, int length, TimeSpan timeout)
    {
        var sw = System.Diagnostics.Stopwatch.StartNew();
        try
        {
            var ok = new Regex(Evil, options, timeout).IsMatch(Input(length));
            return $"{options}: match={ok} in {sw.ElapsedMilliseconds} ms";
        }
        catch (RegexMatchTimeoutException)
        {
            return $"{options}: RegexMatchTimeoutException after {sw.ElapsedMilliseconds} ms";
        }
    }
}
