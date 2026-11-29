using Contoso.Orders;

var demos = new Dictionary<string, Func<Task>>
{
    ["records"] = Demos.Records,
    ["patterns"] = Demos.Patterns,
    ["primary"] = Demos.Primary,
    ["collections"] = Demos.Collections,
    ["csharp14"] = Demos.CSharp14,
    ["deferred"] = Demos.Deferred,
    ["linq9"] = Demos.Linq9,
    ["operators"] = Demos.Operators,
    ["deadlock"] = Demos.Deadlock,
    ["valuetask"] = Demos.ValueTasks,
    ["cancel"] = Demos.Cancel,
    ["channels"] = Demos.Channels,
    ["wheneach"] = Demos.WhenEach,
    ["functional"] = Demos.Functional,
};

if (args.Length == 0 || !demos.TryGetValue(args[0], out var demo))
{
    Console.WriteLine($"usage: orders <{string.Join("|", demos.Keys)}>");
    return 1;
}
await demo();
return 0;
