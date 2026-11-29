using System.Text.RegularExpressions;
using Contoso.Billing.Errors;
using Contoso.Billing.Legacy;
using Contoso.Billing.Patterns;
using Contoso.Billing.Refactored;
using Contoso.Billing.Text;
using Microsoft.Extensions.Logging;

namespace Contoso.Billing.Demos;

public static class Demos
{
    public static void LegacyRun(string[] _)
    {
        var p = new InvoiceProcessor();
        p.Process("gold", "PT", [800m, 450m], new DateTime(2026, 11, 20));
        p.Process("silver", "DE", [300m], new DateTime(2026, 12, 15));
        p.Process("gold", "FR", [5200m, 900m], new DateTime(2026, 11, 20));
        Console.WriteLine($"outbox: {string.Join(" | ", InvoiceProcessor.Outbox)}");
    }

    public static void GoldenMaster(string[] args)
    {
        var n = args.Length > 0 ? int.Parse(args[0]) : 2000;
        var mismatches = Golden.Compare(n);
        foreach (var m in mismatches.Take(5)) Console.WriteLine(m);
        Console.WriteLine($"{n} cases, {mismatches.Count} mismatches");
    }

    public static void Strategy(string[] _)
    {
        foreach (var tier in Enum.GetValues<Tier>())
        {
            var policy = DiscountPolicies.For(tier);
            Console.WriteLine($"{tier,-8} {policy.GetType().Name,-15} 800 -> {policy.DiscountFor(800m),6:0.00}   1200 -> {policy.DiscountFor(1200m),6:0.00}");
        }
    }

    public static void Observer(string[] _)
    {
        var clock = new FixedClock(new DateTimeOffset(2026, 11, 24, 9, 0, 0, TimeSpan.Zero));
        var service = new InvoiceService(new InvoiceCalculator(new VatTable(), DiscountPolicies.For), clock);
        var review = new ReviewQueue();
        var audit = new AuditLog();
        service.Issued += review.OnIssued;
        service.Issued += audit.OnIssued;
        service.Issue("gold", "PT", [800m, 450m]);
        service.Issue("gold", "FR", [5200m, 900m]);
        var rejected = service.Issue("platinum", "PT", [10m]);
        Console.WriteLine($"audit:  {string.Join(" | ", audit.Lines)}");
        Console.WriteLine($"review: {string.Join(" | ", review.Items)}");
        Console.WriteLine($"rejected: {rejected.Error}");
    }

    public static void Results(string[] args)
    {
        var input = AmountParsing.Sample(args.Length > 0 ? int.Parse(args[0]) : 20000);
        AmountParsing.WithExceptions(input);                 // warm up both paths once
        AmountParsing.WithResults(input);
        var (fx, msx) = AmountParsing.WithExceptions(input);
        var (fr, msr) = AmountParsing.WithResults(input);
        Console.WriteLine($"exceptions: {fx} failures in {msx,7:0.0} ms");
        Console.WriteLine($"results:    {fr} failures in {msr,7:0.0} ms");
        Console.WriteLine($"exceptions are about {msx / Math.Max(msr, 0.01):0}x slower for this expected failure");
    }

    public static void Logging(string[] _)
    {
        using var factory = LoggerFactory.Create(b => b.AddJsonConsole(o => { o.IncludeScopes = true; o.JsonWriterOptions = new() { Indented = false }; }));
        var logger = factory.CreateLogger("Contoso.Billing");
        using (logger.BeginScope("batch {BatchId}", "B-1124"))
        {
            Log.InvoiceIssued(logger, "Gold", "PT", 1388.60m);
            Log.InvoiceRejected(logger, "unknown tier 'platinum'");
            Log.NotifierFailed(logger, new TimeoutException("smtp relay did not answer in 5 s"), "INV-2042");
        }
    }

    public static void RegexDemo(string[] _)
    {
        foreach (var text in new[] { "CNT-2026-000123", "FAB-2025-004711", "CNT-26-000123", "cnt-2026-000123", "CNT-2026-0001234" })
        {
            var r = OrderRef.Parse(text);
            Console.WriteLine(r.IsSuccess ? $"{text,-18} prefix={r.Value.Prefix} year={r.Value.Year} number={r.Value.Number}" : $"{text,-18} {r.Error}");
        }
    }

    public static void RedosDemo(string[] args)
    {
        var length = args.Length > 0 ? int.Parse(args[0]) : 26;
        Console.WriteLine($"pattern {Redos.Evil} on {length} characters and a '!'");
        foreach (var n in new[] { length - 8, length - 6, length - 4 })
            Console.WriteLine($"  {n} chars: {Redos.Try(RegexOptions.None, n, TimeSpan.FromSeconds(1))}");
        Console.WriteLine($"  {length} chars: {Redos.Try(RegexOptions.None, length, TimeSpan.FromSeconds(1))}");
        Console.WriteLine($"  {length} chars: {Redos.Try(RegexOptions.NonBacktracking, length, TimeSpan.FromSeconds(1))}");
    }
}

public sealed class FixedClock(DateTimeOffset now) : TimeProvider
{
    public override DateTimeOffset GetUtcNow() => now;
    public override TimeZoneInfo LocalTimeZone => TimeZoneInfo.Utc;
}
