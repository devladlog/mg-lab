using Contoso.Dispatch.Grpc;
using Grpc.Core;
using Grpc.Net.Client;
using Grpc.Net.Client.Web;
using Microsoft.AspNetCore.Mvc.Testing;

namespace ContosoDispatch.Tests;

/// <summary>gRPC calls against the real server in memory (TestServer handler instead of a network port).</summary>
public class GrpcTests(WebApplicationFactory<Program> factory) : IClassFixture<WebApplicationFactory<Program>>
{
    private Dispatch.DispatchClient Client()
    {
        var channel = GrpcChannel.ForAddress(factory.Server.BaseAddress, new GrpcChannelOptions { HttpHandler = factory.Server.CreateHandler() });
        return new Dispatch.DispatchClient(channel);
    }

    [Fact]
    public async Task Unary_call_returns_the_ticket()
    {
        var ticket = await Client().GetTicketAsync(new TicketRequest { Id = 42 });
        Assert.Equal("Router down at Porto office", ticket.Title);
        Assert.Equal(Priority.High, ticket.Priority);
    }

    [Fact]
    public async Task Unknown_ticket_is_status_NotFound()
    {
        var ex = await Assert.ThrowsAsync<RpcException>(() => Client().GetTicketAsync(new TicketRequest { Id = 7 }).ResponseAsync);
        Assert.Equal(StatusCode.NotFound, ex.StatusCode);
    }

    [Fact]
    public async Task Server_streaming_sends_one_event_per_status()
    {
        using var call = Client().WatchRegion(new RegionRequest { Region = "north", Count = 4 });
        var statuses = new List<string>();
        await foreach (var e in call.ResponseStream.ReadAllAsync()) statuses.Add(e.Status);
        Assert.Equal(["assigned", "en route", "on site", "fixed"], statuses);
    }

    [Fact]
    public async Task Deadline_shorter_than_the_work_is_DeadlineExceeded()
    {
        var client = Client();
        // Warm up first: on a cold, busy machine the first call can take longer than a short deadline.
        await client.BuildReportAsync(new ReportRequest { Region = "north", WorkMs = 10 }, deadline: DateTime.UtcNow.AddSeconds(30));
        var ex = await Assert.ThrowsAsync<RpcException>(() => client
            .BuildReportAsync(new ReportRequest { Region = "north", WorkMs = 5000 }, deadline: DateTime.UtcNow.AddMilliseconds(1000)).ResponseAsync);
        Assert.True(ex.StatusCode == StatusCode.DeadlineExceeded, ex.Status.ToString());
    }

    [Fact]
    public async Task Deadline_longer_than_the_work_returns_the_report()
    {
        var report = await Client().BuildReportAsync(new ReportRequest { Region = "north", WorkMs = 50 }, deadline: DateTime.UtcNow.AddSeconds(10));
        Assert.Equal(2, report.OpenTickets);
    }

    [Fact]
    public async Task Json_transcoding_serves_the_same_method_as_REST()
    {
        var json = await factory.CreateClient().GetStringAsync("/v1/tickets/42");
        Assert.Contains("\"title\":\"Router down at Porto office\"", json);
        Assert.Contains("\"priority\":\"PRIORITY_HIGH\"", json);
    }

    [Fact]
    public async Task Grpc_web_works_over_http1()
    {
        var channel = GrpcChannel.ForAddress(factory.Server.BaseAddress, new GrpcChannelOptions
        {
            HttpHandler = new GrpcWebHandler(GrpcWebMode.GrpcWebText, factory.Server.CreateHandler()),
        });
        var ticket = await new Dispatch.DispatchClient(channel).GetTicketAsync(new TicketRequest { Id = 41 });
        Assert.Equal("Replace badge reader", ticket.Title);
    }
}
