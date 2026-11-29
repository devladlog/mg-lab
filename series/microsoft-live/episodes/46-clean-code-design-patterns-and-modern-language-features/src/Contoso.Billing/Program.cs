using Contoso.Billing.Demos;

var demos = new Dictionary<string, Action<string[]>>
{
    ["legacy"] = Demos.LegacyRun,
    ["golden"] = Demos.GoldenMaster,
    ["strategy"] = Demos.Strategy,
    ["observer"] = Demos.Observer,
    ["results"] = Demos.Results,
    ["logging"] = Demos.Logging,
    ["regex"] = Demos.RegexDemo,
    ["redos"] = Demos.RedosDemo,
};

if (args.Length == 0 || !demos.TryGetValue(args[0], out var run))
{
    Console.WriteLine($"usage: billing <{string.Join('|', demos.Keys)}>");
    return 1;
}
run(args[1..]);
return 0;
