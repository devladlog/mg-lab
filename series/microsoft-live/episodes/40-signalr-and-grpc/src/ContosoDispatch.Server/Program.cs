using Contoso.Dispatch.Services;
using Microsoft.AspNetCore.Server.Kestrel.Core;
using Microsoft.AspNetCore.SignalR;

var builder = WebApplication.CreateBuilder(args);

builder.WebHost.ConfigureKestrel(k =>
{
    k.ListenLocalhost(5040, o => o.Protocols = HttpProtocols.Http1);   // SignalR, JSON transcoding, gRPC-Web
    k.ListenLocalhost(5041, o => o.Protocols = HttpProtocols.Http2);   // gRPC over HTTP/2 without TLS (h2c), lab only
});

builder.Services.AddSingleton<TicketBoard>();
builder.Services.AddSignalR();
builder.Services.AddGrpc(o => o.Interceptors.Add<LoggingInterceptor>()).AddJsonTranscoding();

var app = builder.Build();

app.UseGrpcWeb();
app.MapHub<DispatchHub>("/hubs/dispatch");
app.MapGrpcService<DispatchService>().EnableGrpcWeb();

// Push from outside the hub: any service can send to a group through IHubContext
app.MapPost("/dispatch/{region}", async (string region, Assignment assignment, IHubContext<DispatchHub, IDispatchClient> hub) =>
{
    await hub.Clients.Group(region).Assigned(assignment with { Region = region });
    return TypedResults.Accepted($"/dispatch/{region}");
});
app.MapGet("/", () => "Contoso Dispatch");

app.Run();

public partial class Program;
