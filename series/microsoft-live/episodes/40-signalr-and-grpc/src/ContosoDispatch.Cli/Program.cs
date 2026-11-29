using Contoso.Dispatch.Cli;

var commands = new Dictionary<string, Func<string[], Task<int>>>
{
    ["watch"] = Commands.Watch,          // SignalR: join a region group and print what arrives
    ["queue"] = Commands.Queue,          // SignalR: server-to-client stream
    ["get"] = Commands.Get,              // gRPC unary over HTTP/2
    ["track"] = Commands.Track,          // gRPC server streaming
    ["report"] = Commands.Report,        // gRPC with a deadline
    ["grpcweb"] = Commands.GrpcWeb,      // gRPC-Web over HTTP/1.1
};

if (args.Length == 0 || !commands.TryGetValue(args[0], out var command))
{
    Console.WriteLine($"usage: dispatch <{string.Join("|", commands.Keys)}> [args]");
    return 1;
}
return await command(args[1..]);
