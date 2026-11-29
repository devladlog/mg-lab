using BenchmarkDotNet.Attributes;
using Contoso.Perf;

[MemoryDiagnoser]
public class ParseBenchmarks
{
    private readonly string _line = "4711;PT;3;24.90";

    [Benchmark(Baseline = true)]
    public OrderRow Split() => OrderParser.ParseWithSplit(_line);

    [Benchmark]
    public OrderRow Span() => OrderParser.ParseWithSpan(_line);
}
