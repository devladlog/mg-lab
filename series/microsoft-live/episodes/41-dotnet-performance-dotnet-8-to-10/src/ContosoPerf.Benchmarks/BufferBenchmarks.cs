using BenchmarkDotNet.Attributes;
using Contoso.Perf;

[MemoryDiagnoser]
public class BufferBenchmarks
{
    [Params(1_024, 65_536)]
    public int Size { get; set; }

    [Benchmark(Baseline = true)]
    public int NewArray() => Buffers.ChecksumNew(Size);

    [Benchmark]
    public int Pooled() => Buffers.ChecksumPooled(Size);
}
