using System.Diagnostics;
using System.Net;
using Contoso.Dispatch.Grpc;
using Grpc.Core;
using Grpc.Net.Client;
using Grpc.Net.Client.Web;
using Microsoft.AspNetCore.SignalR.Client;

namespace Contoso.Dispatch.Cli;

public record Assignment(int TicketId, string Region, string Technician, string Note);

public record QueueUpdate(int Position, int Waiting);

public static class Commands
{
    private const string Http1 = "http://localhost:5040";
    private const string Http2 = "http://localhost:5041";

    public static async Task<int> Watch(string[] args)
    {
        var region = args.ElementAtOrDefault(0) ?? "north";
        var seconds = int.Parse(args.ElementAtOrDefault(1) ?? "5");
        await using var connection = new HubConnectionBuilder()
            .WithUrl($"{Http1}/hubs/dispatch")
            .WithAutomaticReconnect()
            .Build();
        connection.On<Assignment>("Assigned", a =>
            Console.WriteLine($"[{region}] ticket {a.TicketId} -> {a.Technician}: {a.Note}"));
        connection.On<string>("Notice", text => Console.WriteLine($"[{region}] {text}"));
        await connection.StartAsync();
        await connection.InvokeAsync("JoinRegion", region);
        await Task.Delay(TimeSpan.FromSeconds(seconds));
        Console.WriteLine($"[{region}] done after {seconds} s");
        return 0;
    }

    public static async Task<int> Queue(string[] args)
    {
        var waiting = int.Parse(args.ElementAtOrDefault(0) ?? "5");
        var stopAt = int.Parse(args.ElementAtOrDefault(1) ?? "0");
        await using var connection = new HubConnectionBuilder().WithUrl($"{Http1}/hubs/dispatch").Build();
        await connection.StartAsync();
        using var cts = new CancellationTokenSource();
        await foreach (var update in connection.StreamAsync<QueueUpdate>("QueueUpdates", waiting, cts.Token))
        {
            Console.WriteLine($"position {update.Position} of {update.Waiting}");
            if (update.Position == stopAt)
            {
                Console.WriteLine("cancelling the stream");
                cts.Cancel();
                break;
            }
        }
        return 0;
    }

    private static Grpc.Dispatch.DispatchClient Client() =>
        new(GrpcChannel.ForAddress(Http2));

    public static async Task<int> Get(string[] args)
    {
        var id = int.Parse(args.ElementAtOrDefault(0) ?? "42");
        try
        {
            var ticket = await Client().GetTicketAsync(new TicketRequest { Id = id });
            Console.WriteLine($"ticket {ticket.Id}: {ticket.Title} ({ticket.Region}, {ticket.Technician}, {ticket.Priority})");
            return 0;
        }
        catch (RpcException ex)
        {
            Console.WriteLine($"gRPC status {ex.StatusCode}: {ex.Status.Detail}");
            return 3;
        }
    }

    public static async Task<int> Track(string[] args)
    {
        var count = int.Parse(args.ElementAtOrDefault(0) ?? "4");
        using var call = Client().WatchRegion(new RegionRequest { Region = "north", Count = count });
        await foreach (var e in call.ResponseStream.ReadAllAsync())
            Console.WriteLine($"event {e.Sequence}: ticket {e.TicketId} {e.Status}");
        return 0;
    }

    public static async Task<int> Report(string[] args)
    {
        var workMs = int.Parse(args.ElementAtOrDefault(0) ?? "200");
        var deadlineMs = int.Parse(args.ElementAtOrDefault(1) ?? "1000");
        var client = Client();
        await client.GetTicketAsync(new TicketRequest { Id = 42 });     // warm-up: opens the HTTP/2 connection first
        var watch = Stopwatch.StartNew();
        try
        {
            var report = await client.BuildReportAsync(new ReportRequest { Region = "north", WorkMs = workMs },
                deadline: DateTime.UtcNow.AddMilliseconds(deadlineMs));
            Console.WriteLine($"report: {report.OpenTickets} open tickets in {report.Region} ({watch.ElapsedMilliseconds} ms)");
            return 0;
        }
        catch (RpcException ex) when (ex.StatusCode == StatusCode.DeadlineExceeded)
        {
            Console.WriteLine($"gRPC status {ex.StatusCode} after {watch.ElapsedMilliseconds} ms (deadline {deadlineMs} ms)");
            return 4;
        }
    }

    public static async Task<int> GrpcWeb(string[] args)
    {
        var id = int.Parse(args.ElementAtOrDefault(0) ?? "42");
        var channel = GrpcChannel.ForAddress(Http1, new GrpcChannelOptions
        {
            HttpHandler = new GrpcWebHandler(GrpcWebMode.GrpcWebText, new HttpClientHandler()),
            HttpVersion = HttpVersion.Version11,
            HttpVersionPolicy = HttpVersionPolicy.RequestVersionExact,
        });
        var ticket = await new Grpc.Dispatch.DispatchClient(channel).GetTicketAsync(new TicketRequest { Id = id });
        Console.WriteLine($"gRPC-Web over HTTP/1.1: ticket {ticket.Id}: {ticket.Title}");
        return 0;
    }
}
