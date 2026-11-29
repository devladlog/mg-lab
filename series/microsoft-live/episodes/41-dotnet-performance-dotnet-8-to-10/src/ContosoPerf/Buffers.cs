using System.Buffers;

namespace Contoso.Perf;

public static class Buffers
{
    /// <summary>Simulates reading a 64 KB payload: a new array every time.</summary>
    public static int ChecksumNew(int size)
    {
        var buffer = new byte[size];
        return Fill(buffer);
    }

    /// <summary>Same work with a buffer rented from the shared pool and returned afterwards.</summary>
    public static int ChecksumPooled(int size)
    {
        var buffer = ArrayPool<byte>.Shared.Rent(size);
        try
        {
            return Fill(buffer.AsSpan(0, size));
        }
        finally
        {
            ArrayPool<byte>.Shared.Return(buffer);
        }
    }

    private static int Fill(Span<byte> buffer)
    {
        for (var i = 0; i < buffer.Length; i++) buffer[i] = (byte)i;
        var sum = 0;
        foreach (var b in buffer) sum += b;
        return sum;
    }
}
