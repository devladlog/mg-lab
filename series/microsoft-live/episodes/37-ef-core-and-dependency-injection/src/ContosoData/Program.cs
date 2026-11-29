using Contoso.Data;
using Contoso.Data.Data;
using Contoso.Data.Services;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

var demos = new Dictionary<string, Func<IServiceProvider, Task>>
{
    ["migrate"] = EfDemos.Migrate,
    ["sql"] = EfDemos.Sql,
    ["nplus1"] = EfDemos.NPlusOne,
    ["tracking"] = EfDemos.Tracking,
    ["split"] = EfDemos.Split,
    ["compiled"] = EfDemos.Compiled,
    ["bulk"] = EfDemos.Bulk,
    ["audit"] = EfDemos.Audit,
    ["factory"] = EfDemos.Factory,
    ["lifetimes"] = DiDemos.Lifetimes,
    ["captive"] = DiDemos.Captive,
    ["keyed"] = DiDemos.Keyed,
    ["options"] = DiDemos.Options,
};

if (args.Length == 0 || !demos.TryGetValue(args[0], out var demo))
{
    Console.WriteLine($"usage: contoso-data <{string.Join("|", demos.Keys)}> [--Section:Key=value ...]");
    return 1;
}

var builder = Host.CreateApplicationBuilder(new HostApplicationBuilderSettings
{
    Args = args[1..],
    ContentRootPath = AppContext.BaseDirectory,   // appsettings.json next to the app; shop.db in the current folder
});
builder.Services.AddShop(builder.Configuration.GetConnectionString("Shop")!);
using var host = builder.Build();
try
{
    await host.StartAsync();     // runs ValidateOnStart for options
}
catch (Microsoft.Extensions.Options.OptionsValidationException ex)
{
    Console.WriteLine($"startup failed: {ex.Message}");
    return 2;
}
await demo(host.Services);
await host.StopAsync();
return 0;
