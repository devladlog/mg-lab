using Contoso.Perf;

var demos = new Dictionary<string, Func<Task>>
{
    ["version"] = Demos.Version,
    ["alloc"] = Demos.Alloc,
    ["pool"] = Demos.Pool,
    ["gc"] = Demos.Gc,
    ["linq"] = Demos.Linq,
    ["hybrid"] = Demos.Hybrid,
    ["load"] = Demos.Load,
};

if (args.Length == 0 || !demos.TryGetValue(args[0], out var demo))
{
    Console.WriteLine($"usage: perf <{string.Join("|", demos.Keys)}>");
    return 1;
}
await demo();
return 0;
