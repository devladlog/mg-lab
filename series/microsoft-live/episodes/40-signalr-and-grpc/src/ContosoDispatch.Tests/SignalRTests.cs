using System.Net.Http.Json;
using Microsoft.AspNetCore.Http.Connections;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.SignalR.Client;

namespace ContosoDispatch.Tests;

public record Assignment(int TicketId, string Region, string Technician, string Note);

public record QueueUpdate(int Position, int Waiting);

/// <summary>SignalR clients connected to the in-memory server with long polling (TestServer has no WebSockets client).</summary>
public class SignalRTests(WebApplicationFactory<Program> factory) : IClassFixture<WebApplicationFactory<Program>>
{
    private HubConnection Connect() => new HubConnectionBuilder()
        .WithUrl(new Uri(factory.Server.BaseAddress, "/hubs/dispatch"), o =>
        {
            o.Transports = HttpTransportType.LongPolling;
            o.HttpMessageHandlerFactory = _ => factory.Server.CreateHandler();
        })
        .Build();

    [Fact]
    public async Task Group_member_receives_an_assignment_posted_to_its_region()
    {
        await using var north = Connect();
        var received = new TaskCompletionSource<Assignment>();
        north.On<Assignment>("Assigned", a => received.TrySetResult(a));
        await north.StartAsync();
        await north.InvokeAsync("JoinRegion", "north");

        var response = await factory.CreateClient().PostAsJsonAsync("/dispatch/north",
            new { ticketId = 42, technician = "alex", note = "router down, bring a spare" });
        var assignment = await received.Task.WaitAsync(TimeSpan.FromSeconds(10));

        Assert.Equal(System.Net.HttpStatusCode.Accepted, response.StatusCode);
        Assert.Equal("north", assignment.Region);
        Assert.Equal("alex", assignment.Technician);
    }

    [Fact]
    public async Task Other_regions_receive_nothing()
    {
        await using var south = Connect();
        var count = 0;
        south.On<Assignment>("Assigned", _ => Interlocked.Increment(ref count));
        await south.StartAsync();
        await south.InvokeAsync("JoinRegion", "south");

        await factory.CreateClient().PostAsJsonAsync("/dispatch/north", new { ticketId = 41, technician = "sam", note = "badge reader" });
        await Task.Delay(1000);
        Assert.Equal(0, count);
    }

    [Fact]
    public async Task Caller_gets_a_notice_after_joining()
    {
        await using var connection = Connect();
        var notice = new TaskCompletionSource<string>();
        connection.On<string>("Notice", text => notice.TrySetResult(text));
        await connection.StartAsync();
        await connection.InvokeAsync("JoinRegion", "south");
        Assert.Equal("joined south", await notice.Task.WaitAsync(TimeSpan.FromSeconds(10)));
    }

    [Fact]
    public async Task Stream_counts_down_and_can_be_cancelled()
    {
        await using var connection = Connect();
        await connection.StartAsync();
        using var cts = new CancellationTokenSource();
        var positions = new List<int>();
        await foreach (var update in connection.StreamAsync<QueueUpdate>("QueueUpdates", 5, cts.Token))
        {
            positions.Add(update.Position);
            if (update.Position == 3) break;
        }
        Assert.Equal([5, 4, 3], positions);
    }
}
