namespace Contoso.Data.Services;

/// <summary>Each instance takes the next number for its type, so the output shows when a new instance was created.</summary>
public abstract class Numbered
{
    private static readonly Dictionary<Type, int> Counters = [];
    protected Numbered()
    {
        lock (Counters)
        {
            Counters[GetType()] = Number = Counters.GetValueOrDefault(GetType()) + 1;
        }
    }
    public int Number { get; }
    public override string ToString() => $"{GetType().Name} #{Number}";
}

public class RequestClock : Numbered;        // transient
public class UnitOfWork : Numbered;          // scoped
public class PriceList : Numbered;           // singleton

/// <summary>A singleton that captures a scoped service: the captive dependency bug.</summary>
public class PriceCache(UnitOfWork unitOfWork) : Numbered
{
    public UnitOfWork UnitOfWork { get; } = unitOfWork;
}
