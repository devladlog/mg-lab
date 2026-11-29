using System.Diagnostics;
using System.Runtime.CompilerServices;
using Contoso.Perf;

// A small command-line tool: start, parse 100,000 order lines, print the total, exit. Startup time dominates.
var watch = Stopwatch.StartNew();
var lines = OrderParser.SampleLines(100_000);
decimal total = 0;
foreach (var line in lines)
{
    var row = OrderParser.ParseWithSpan(line);
    total += row.Quantity * row.UnitPrice;
}
Console.WriteLine($"total {total:N2} in {watch.ElapsedMilliseconds} ms");
Console.WriteLine($"{(RuntimeFeature.IsDynamicCodeSupported ? "JIT" : "Native AOT")}, working set {Environment.WorkingSet / 1024 / 1024} MB");
