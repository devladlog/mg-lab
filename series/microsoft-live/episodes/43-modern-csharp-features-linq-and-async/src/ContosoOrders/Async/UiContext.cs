using System.Collections.Concurrent;

namespace Contoso.Orders;

/// <summary>A one-thread SynchronizationContext, like a desktop UI thread:
/// continuations queue back to that one thread.</summary>
public sealed class UiContext : SynchronizationContext, IDisposable
{
    private readonly BlockingCollection<(SendOrPostCallback, object?)> _queue = new();
    private readonly Thread _thread;

    public UiContext()
    {
        _thread = new Thread(() =>
        {
            SetSynchronizationContext(this);
            foreach (var (callback, state) in _queue.GetConsumingEnumerable())
                callback(state);
        }) { IsBackground = true, Name = "ui" };
        _thread.Start();
    }

    public override void Post(SendOrPostCallback d, object? state) => _queue.Add((d, state));

    /// <summary>Runs a function on the UI thread and returns its result.</summary>
    public Task<T> Run<T>(Func<T> func)
    {
        var tcs = new TaskCompletionSource<T>();
        Post(_ =>
        {
            try { tcs.SetResult(func()); }
            catch (Exception e) { tcs.SetException(e); }
        }, null);
        return tcs.Task;
    }

    public void Dispose() => _queue.CompleteAdding();
}
