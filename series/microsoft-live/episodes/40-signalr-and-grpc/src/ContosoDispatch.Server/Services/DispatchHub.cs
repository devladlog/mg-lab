using System.Runtime.CompilerServices;
using Microsoft.AspNetCore.SignalR;

namespace Contoso.Dispatch.Services;

public record Assignment(int TicketId, string Region, string Technician, string Note);

public record QueueUpdate(int Position, int Waiting);

/// <summary>What the server can call on connected clients (strongly typed hub).</summary>
public interface IDispatchClient
{
    Task Assigned(Assignment assignment);
    Task Notice(string text);
}

public class DispatchHub(ILogger<DispatchHub> logger) : Hub<IDispatchClient>
{
    public async Task JoinRegion(string region)
    {
        await Groups.AddToGroupAsync(Context.ConnectionId, region);
        logger.LogInformation("connection joined {Region}", region);
        await Clients.Caller.Notice($"joined {region}");
    }

    public Task LeaveRegion(string region) => Groups.RemoveFromGroupAsync(Context.ConnectionId, region);

    /// <summary>Server-to-client stream: the client reads items as they are produced and can cancel.</summary>
    public async IAsyncEnumerable<QueueUpdate> QueueUpdates(int waiting, [EnumeratorCancellation] CancellationToken cancellationToken)
    {
        for (var position = waiting; position >= 1; position--)
        {
            yield return new QueueUpdate(position, waiting);
            await Task.Delay(300, cancellationToken);
        }
    }
}
