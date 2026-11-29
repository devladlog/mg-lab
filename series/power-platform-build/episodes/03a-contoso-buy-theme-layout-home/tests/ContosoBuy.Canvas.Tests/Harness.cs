using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Core;
using Microsoft.PowerFx.Core.Utils;
using Microsoft.PowerFx.Types;

namespace ContosoBuy.Canvas.Tests;

/// <summary>
/// Runs the Contoso Buy formulas (App.Formulas named formulas and UDFs, and the HomeScreen control properties) on Microsoft's
/// open-source Power Fx interpreter. The Dataverse tables are not hand-written: record types, choices and lookups come from
/// src/schema/contosoprocure.schema.json (a byte-identical copy of the shared ContosoProcure schema of parts 1A and 1B), so a formula that names a column
/// the schema doesn't have fails to bind. The Users table is the minimal system table (User, Full Name, Primary Email).
///
/// Stubbed, because the interpreter has none of them: User(), Refresh(), Reset() (calls recorded in Calls). Screens and controls
/// are plain records set by the test (HomeScreen.Size, txtSearch.Text, tabStatus.Selected, galRequests.AllItems). Parent.X and
/// Self.X are read from the records ParentRec and SelfRec. This proves the formulas, not delegation, layout or the theme: see README.
/// </summary>
public sealed class Harness
{
    public CanvasSource App { get; }
    public JsonElement Schema { get; }
    public RecalcEngine Engine { get; }
    public List<string> Calls { get; } = new();
    public DefinitionsCheckResult FunctionsResult { get; private set; } = null!;
    public Dictionary<string, RecordType> Types { get; } = new();
    public Dictionary<string, OptionSet> OptionSets { get; } = new();
    public string UserEmail { get; set; } = "alex.demo@contoso.com";

    private readonly SymbolTable dataSymbols = new();
    private readonly ReadOnlySymbolValues dataValues;
    private readonly Dictionary<string, ISymbolSlot> slots = new();
    private readonly Dictionary<string, string> plural = new();
    private readonly RuntimeConfig runtime;
    private static readonly ParserOptions Behavior = new() { AllowsSideEffects = true };

    public static JsonElement LoadSchema() => JsonDocument.Parse(File.ReadAllText(
        Path.Combine(CanvasSource.EpisodeDir, "src", "schema", "contosoprocure.schema.json"))).RootElement;

    public Harness(CanvasSource app)
    {
        App = app;
        Schema = LoadSchema();
        var config = new PowerFxConfig();
        var symbols = new SymbolTable();
        symbols.EnableMutationFunctions();
        config.SymbolTable = symbols;
        config.EnableSetFunction();
        BuildTypes(config);
        config.AddFunction(new UserFunction(() => UserEmail));
        config.AddFunction(new RefreshFunction(Calls, Types["cpr_purchaserequest"].ToTable()));
        config.AddFunction(new ResetFunction(Calls));
        Engine = new RecalcEngine(config);

        var mutable = new SymbolProperties { CanMutate = true };
        foreach (var (logical, type) in Types)
            slots[logical] = dataSymbols.AddVariable(plural[logical], type.ToTable(), mutable);
        dataValues = dataSymbols.CreateValues();
        Seed();

        runtime = new RuntimeConfig(dataValues);
        runtime.AddService(TimeZoneInfo.Utc);
        runtime.SetCulture(new CultureInfo("en-GB"));

        Enum("FontWeight", "Normal", "Semibold", "Bold", "Lighter");
        Enum("LayoutDirection", "Horizontal", "Vertical");
        Enum("LayoutAlignItems", "Start", "Center", "End", "Stretch");
        Enum("ButtonLayout", "IconBefore", "IconAfter", "IconOnly");
        Enum("ButtonAppearance", "Primary", "Secondary", "Outline", "Subtle", "Transparent");
        Enum("TabListAppearance", "Transparent", "Subtle", "Underline", "Filled");
        Enum("TabListAlignment", "Start", "Center", "End");
        Enum("TextInputType", "SingleLine", "Multiline", "Password", "Search");
        Enum("TriggerOutput", "Keypress", "FocusOut", "Delayed");
        Enum("BadgeShape", "Circular", "Rounded", "Square");
        // Learn (responsive layouts): Small = 1, Medium = 2, Large = 3, ExtraLarge = 4.
        Engine.UpdateVariable("ScreenSize", FormulaValue.NewRecordFromFields(
            new NamedValue("Small", FormulaValue.New(1m)), new NamedValue("Medium", FormulaValue.New(2m)),
            new NamedValue("Large", FormulaValue.New(3m)), new NamedValue("ExtraLarge", FormulaValue.New(4m))));
        SetScreenSize(1);
        Engine.UpdateVariable("isRefreshing", FormulaValue.New(false));
        Engine.UpdateVariable("showAll", FormulaValue.New(false));
        Engine.UpdateVariable("ParentRec", FormulaValue.NewRecordFromFields(
            new NamedValue("TemplateWidth", FormulaValue.New(600m)), new NamedValue("Width", FormulaValue.New(390m)),
            new NamedValue("Height", FormulaValue.New(844m))));
        Engine.UpdateVariable("SelfRec", FormulaValue.NewRecordFromFields(new NamedValue("Visible", FormulaValue.New(true)),
            new NamedValue("AllItems", Table("cpr_purchaserequest"))));
        SetSearch("");
        SetTab("Open");
        LoadFormulas();
        formulasLoaded = true;
        RefreshGallery();
    }

    // ---- schema -> types ----------------------------------------------------------------------------------------------

    private static string Identifier(string label) => new string(label.Where(char.IsLetterOrDigit).ToArray());

    /// <summary>
    /// Record types from the shared schema: the primary key (shown with the table's name), the primary column, the system
    /// columns the app reads (Created On, Created By), every column of a type canvas formulas use, and one lookup per
    /// relationship on the referencing table. File and multi-select choice columns are left out (the home screen reads neither).
    /// </summary>
    private void BuildTypes(PowerFxConfig config)
    {
        Types["systemuser"] = RecordType.Empty()
            .Add("systemuserid", FormulaType.Guid, "User")
            .Add("fullname", FormulaType.String, "Full Name")
            .Add("internalemailaddress", FormulaType.String, "Primary Email");
        plural["systemuser"] = "Users";

        var globals = Schema.GetProperty("globalChoices").EnumerateArray()
            .ToDictionary(g => g.GetProperty("name").GetString()!, g => g);
        var relationships = Schema.GetProperty("relationships").EnumerateArray().ToList();
        var pending = Schema.GetProperty("tables").EnumerateArray().Where(t => t.TryGetProperty("pluralName", out _)).ToList();
        while (pending.Count > 0)
        {
            var ready = pending.Where(t => relationships
                .Where(r => r.GetProperty("referencing").GetString() == t.GetProperty("logicalName").GetString())
                .All(r => Types.ContainsKey(r.GetProperty("referenced").GetString()!) || IsStandard(r.GetProperty("referenced").GetString()!))).ToList();
            if (ready.Count == 0) throw new InvalidOperationException("lookup cycle in the schema");
            foreach (var t in ready) BuildTable(config, t, globals, relationships);
            pending = pending.Except(ready).ToList();
        }
    }

    private static bool IsStandard(string table) => table is "account" or "contact";

    private void BuildTable(PowerFxConfig config, JsonElement t, Dictionary<string, JsonElement> globals, List<JsonElement> relationships)
    {
        var logical = t.GetProperty("logicalName").GetString()!;
        var pl = t.GetProperty("pluralName").GetString()!;
        var primary = t.GetProperty("primary");
        var rt = RecordType.Empty()
            .Add($"{logical}id", FormulaType.Guid, t.GetProperty("displayName").GetString()!)
            .Add(primary.GetProperty("logicalName").GetString()!, FormulaType.String, primary.GetProperty("displayName").GetString()!)
            .Add("createdon", FormulaType.DateTime, "Created On")
            .Add("createdby", Types["systemuser"], "Created By");
        foreach (var c in t.GetProperty("columns").EnumerateArray())
        {
            var col = c.GetProperty("logicalName").GetString()!;
            var display = c.GetProperty("displayName").GetString()!;
            FormulaType? ft = c.GetProperty("type").GetString() switch
            {
                "text" or "multiline" or "autonumber" => FormulaType.String,
                "date" => FormulaType.Date,
                "datetime" => FormulaType.DateTime,
                "boolean" => FormulaType.Boolean,
                "whole" or "decimal" or "rollup" or "formula" => FormulaType.Decimal,
                "choice" => Choice(config, logical, col, display, pl, c, globals),
                "file" or "multichoice" => null,
                var other => throw new NotSupportedException(other),
            };
            if (ft != null) rt = rt.Add(col, ft, display);
        }
        foreach (var r in relationships.Where(r => r.GetProperty("referencing").GetString() == logical))
        {
            var target = r.GetProperty("referenced").GetString()!;
            if (Types.TryGetValue(target, out var targetType))
                rt = rt.Add(r.GetProperty("lookup").GetString()!, targetType, r.GetProperty("lookupDisplayName").GetString()!);
        }
        Types[logical] = rt;
        plural[logical] = pl;
    }

    private FormulaType Choice(PowerFxConfig config, string table, string col, string display, string pl, JsonElement c,
        Dictionary<string, JsonElement> globals)
    {
        // A local choice appears in Power Fx as 'Column (Table plural)', e.g. 'Status (Purchase requests)'; a global
        // choice by its own display name, e.g. 'Purchase category'. One option set per global choice.
        var global = c.TryGetProperty("globalChoice", out var g) ? globals[g.GetString()!] : (JsonElement?)null;
        var name = global is { } gc ? gc.GetProperty("displayName").GetString()! : $"{display} ({pl})";
        var key = global is { } gk ? "global:" + gk.GetProperty("name").GetString() : $"{table}.{col}";
        if (!OptionSets.TryGetValue(key, out var os))
        {
            var labels = (global ?? c).GetProperty("options").EnumerateArray().Select(o => o[0].GetString()!).ToList();
            os = new OptionSet(name, DisplayNameUtility.MakeUnique(labels.ToDictionary(Identifier, n => n)));
            config.AddOptionSet(os);
            OptionSets[key] = os;
        }
        OptionSets[$"{table}.{col}"] = os;
        return os.FormulaType;
    }

    public List<string> Labels(string column) => OptionSets[column].Options.Select(o => o.Value.Value).ToList();

    public TableValue Table(string logical) => (TableValue)dataValues.Get(slots[logical]);

    public static Guid Id(int n) => new($"00000000-0000-0000-0000-{n:D12}");

    public OptionSetValue Option(string column, string label) =>
        OptionSets[column].TryGetValue(new DName(Identifier(label)), out var v) ? v : throw new ArgumentException($"{column}: {label}");

    private RecordValue Row(string logical, params (string Field, FormulaValue Value)[] values)
    {
        var rt = Types[logical];
        var given = values.ToDictionary(v => v.Field, v => v.Value);
        return FormulaValue.NewRecordFromFields(rt, rt.GetFieldTypes().Select(f =>
            new NamedValue(f.Name, given.TryGetValue(f.Name, out var v) ? v : FormulaValue.NewBlank(f.Type))));
    }

    private static FormulaValue S(string s) => FormulaValue.New(s);
    private static FormulaValue M(decimal d) => FormulaValue.New(d);

    // ---- sample data (fictional, Contoso Facilities Group) --------------------------------------------------------------

    public RecordValue CostCentre { get; private set; } = null!;

    private void Seed()
    {
        var alex = Row("systemuser", ("systemuserid", FormulaValue.New(Id(1))), ("fullname", S("Alex Demo")),
            ("internalemailaddress", S("alex.demo@contoso.com")));
        var sam = Row("systemuser", ("systemuserid", FormulaValue.New(Id(2))), ("fullname", S("Sam Demo")),
            ("internalemailaddress", S("sam.demo@contoso.com")));
        var ops = Row("cpr_department", ("cpr_departmentid", FormulaValue.New(Id(10))), ("cpr_name", S("Operations")), ("cpr_code", S("OPS")));
        CostCentre = Row("cpr_costcentre", ("cpr_costcentreid", FormulaValue.New(Id(20))), ("cpr_name", S("Operations Lisbon")),
            ("cpr_code", S("OPS-LIS-01")), ("cpr_departmentid", ops), ("cpr_annualbudget", M(180000m)),
            ("cpr_site", Option("cpr_costcentre.cpr_site", "Lisbon")),
            ("cpr_committed", M(167600m)), ("cpr_remaining", M(12400m)));

        var n = 100;
        RecordValue Request(string number, RecordValue who, string status, decimal total, string title, DateTime created, DateTime neededBy) =>
            Row("cpr_purchaserequest", ("cpr_purchaserequestid", FormulaValue.New(Id(++n))), ("cpr_requestnumber", S(number)),
                ("cpr_title", S(title)), ("createdby", who), ("cpr_requestedby", who.GetField("fullname")),
                ("cpr_departmentid", ops), ("cpr_costcentreid", CostCentre),
                ("cpr_status", Option("cpr_purchaserequest.cpr_status", status)), ("cpr_total", M(total)),
                ("createdon", FormulaValue.New(created)), ("cpr_neededby", FormulaValue.NewDateOnly(neededBy)), ("cpr_revision", M(1m)));

        // Alex's rows come from src/data/alex-demo-requests.json, the file the lab prep script creates them from. Created On
        // follows the file order (oldest first), as it does when the script creates them one after another.
        var data = JsonDocument.Parse(File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "data", "alex-demo-requests.json"))).RootElement;
        var created = new DateTime(2026, 9, 1, 9, 0, 0);
        var rows = data.GetProperty("requests").EnumerateArray().Select((r, i) => Request(r.GetProperty("key").GetString()!, alex,
            r.GetProperty("status").GetString()!, r.GetProperty("quantity").GetDecimal() * r.GetProperty("unitPrice").GetDecimal(),
            r.GetProperty("title").GetString()!, created.AddDays(8 * i),
            DateTime.ParseExact(r.GetProperty("neededBy").GetString()!, "yyyy-MM-dd", CultureInfo.InvariantCulture))).ToList();
        // Alex's 38 historical requests come from part 1B's seed (created as Alex by its import, in CSV order, before the ten
        // recent ones). Totals are the sum of their lines, as the Total rollup computes them in Dataverse.
        rows.InsertRange(0, HistoricalRequests(alex, ops));
        // Two of Sam's, newer than all of Alex's: they must never show up on Alex's screen.
        rows.Add(Request("PR-01485", sam, "Submitted", 5200m, "Meeting room screens, laptop adapters", new(2026, 11, 21, 9, 0, 0), new(2026, 12, 20)));
        rows.Add(Request("PR-01486", sam, "Draft", 140m, "Whiteboard markers", new(2026, 11, 22, 13, 0, 0), new(2026, 12, 22)));

        Set("systemuser", new[] { alex, sam }, "systemuserid");
        Set("cpr_department", new[] { ops }, "cpr_departmentid");
        Set("cpr_costcentre", new[] { CostCentre }, "cpr_costcentreid");
        Set("cpr_purchaserequest", rows, "cpr_purchaserequestid");
    }


    /// <summary>The seed CSV of part 1B (the episode that owns the seed data); the test fails if it is missing.</summary>
    public static string SeedDir => Path.Combine(CanvasSource.EpisodeDir, "..", "01b-dataverse-model-real-data", "src", "seed", "data");

    private static List<Dictionary<string, string>> Csv(string file)
    {
        var lines = File.ReadAllLines(Path.Combine(SeedDir, file));
        string[] Split(string line)
        {
            var cells = new List<string>(); var cur = new System.Text.StringBuilder(); var quoted = false;
            for (var i = 0; i < line.Length; i++)
            {
                var c = line[i];
                if (c == '"') { if (quoted && i + 1 < line.Length && line[i + 1] == '"') { cur.Append('"'); i++; } else quoted = !quoted; }
                else if (c == ',' && !quoted) { cells.Add(cur.ToString()); cur.Clear(); }
                else cur.Append(c);
            }
            cells.Add(cur.ToString());
            return cells.ToArray();
        }
        var head = Split(lines[0]);
        return lines.Skip(1).Where(l => l.Length > 0).Select(l => head.Zip(Split(l)).ToDictionary(x => x.First, x => x.Second)).ToList();
    }

    private List<RecordValue> HistoricalRequests(RecordValue alex, RecordValue ops)
    {
        var labels = Schema.GetProperty("tables").EnumerateArray().First(t => t.GetProperty("logicalName").GetString() == "cpr_purchaserequest")
            .GetProperty("columns").EnumerateArray().First(c => c.GetProperty("logicalName").GetString() == "cpr_status")
            .GetProperty("options").EnumerateArray().ToDictionary(o => o[1].GetInt32().ToString(), o => o[0].GetString()!);
        var totals = Csv("07_request_lines.csv").GroupBy(l => l["cpr_PurchaseRequestId@cpr_purchaserequest.cpr_legacyref"])
            .ToDictionary(g => g.Key, g => g.Sum(l => decimal.Parse(l["cpr_quantity"], CultureInfo.InvariantCulture) * decimal.Parse(l["cpr_unitprice"], CultureInfo.InvariantCulture)));
        var mine = Csv("06_requests.csv").Where(r => r["cpr_requestedby"] == "Alex Demo").ToList();
        var start = new DateTime(2026, 8, 1, 9, 0, 0);
        return mine.Select((r, i) => Row("cpr_purchaserequest", ("cpr_purchaserequestid", FormulaValue.New(Id(5000 + i))),
            ("cpr_requestnumber", S($"PR-{100 + i:D5}")), ("cpr_title", S(r["cpr_title"])), ("createdby", alex),
            ("cpr_requestedby", S("Alex Demo")), ("cpr_departmentid", ops), ("cpr_costcentreid", CostCentre),
            ("cpr_status", Option("cpr_purchaserequest.cpr_status", labels[r["cpr_status"]])),
            ("cpr_total", M(Math.Round(totals.GetValueOrDefault(r["cpr_legacyref"]), 2))),
            ("createdon", FormulaValue.New(start.AddHours(i))),
            ("cpr_neededby", FormulaValue.NewDateOnly(DateTime.ParseExact(r["cpr_neededby"], "yyyy-MM-dd", CultureInfo.InvariantCulture))),
            ("cpr_revision", M(1m)))).ToList();
    }

    private void Set(string logical, IEnumerable<RecordValue> rows, string key) =>
        dataValues.Set(slots[logical], new InMemoryTable(Types[logical], rows, key));

    /// <summary>Replaces one cost centre value, the way a new committed amount would change the formula column.</summary>
    public void SetRemaining(decimal remaining)
    {
        var cc = Row("cpr_costcentre", Types["cpr_costcentre"].GetFieldTypes()
            .Select(f => (f.Name.Value, f.Name == "cpr_remaining" ? M(remaining) : CostCentre.GetField(f.Name))).ToArray());
        CostCentre = cc;
        var requests = Table("cpr_purchaserequest").Rows.Select(r => r.Value).Select(r => Row("cpr_purchaserequest",
            Types["cpr_purchaserequest"].GetFieldTypes().Select(f => (f.Name.Value, f.Name == "cpr_costcentreid" ? (FormulaValue)cc : r.GetField(f.Name))).ToArray()))
            .ToList();
        Set("cpr_costcentre", new[] { cc }, "cpr_costcentreid");
        Set("cpr_purchaserequest", requests, "cpr_purchaserequestid");
        Recalc();
        RefreshGallery();
    }

    // ---- controls ------------------------------------------------------------------------------------------------------

    public void SetScreenSize(decimal size) => Engine.UpdateVariable("HomeScreen", FormulaValue.NewRecordFromFields(
        new NamedValue("Size", FormulaValue.New(size)), new NamedValue("Width", FormulaValue.New(size >= 2 ? 1280m : 390m)),
        new NamedValue("Height", FormulaValue.New(844m))));

    public void SetSearch(string text) => Engine.UpdateVariable("txtSearch", FormulaValue.NewRecordFromFields(new NamedValue("Text", S(text))));

    public void SetTab(string value)
    {
        Engine.UpdateVariable("tabStatus", FormulaValue.NewRecordFromFields(
            new NamedValue("Selected", FormulaValue.NewRecordFromFields(new NamedValue("Value", S(value))))));
        if (formulasLoaded) Recalc();   // TabStatuses (part 3B) is a named formula over tabStatus; Power Apps recalculates it
    }
    private bool formulasLoaded;

    /// <summary>Evaluates galRequests.Items and exposes the result as galRequests.AllItems, as the gallery does.</summary>
    public TableValue RefreshGallery()
    {
        var items = (TableValue)Eval(App.Formula("galRequests", "Items"));
        Engine.UpdateVariable("galRequests", FormulaValue.NewRecordFromFields(new NamedValue("AllItems", items)));
        return items;
    }

    public List<string> GalleryNumbers(string tab, string search = "")
    {
        SetTab(tab);
        SetSearch(search);
        return RefreshGallery().Rows.Select(r => Field(r.Value, "cpr_requestnumber")).ToList();
    }

    public void SetThisItem(string number) => Engine.UpdateVariable("ThisItem",
        Table("cpr_purchaserequest").Rows.Select(r => r.Value).First(r => Field(r, "cpr_requestnumber") == number));

    // ---- formulas ------------------------------------------------------------------------------------------------------

    private void LoadFormulas()
    {
        Recalc();
        var udfs = string.Join("\n", App.Definitions().Where(d => d.Kind != CanvasSource.DefinitionKind.NamedFormula).Select(d => d.Text + ";"));
        FunctionsResult = Engine.AddUserDefinedFunction(udfs, CultureInfo.InvariantCulture,
            ReadOnlySymbolTable.Compose(Engine.EngineSymbols, dataSymbols), allowSideEffects: true);
        Recalc();
    }

    /// <summary>Evaluates the named formulas in dependency order (Power Apps keeps them up to date on its own).</summary>
    public void Recalc()
    {
        var pending = App.Definitions().Where(d => d.Kind == CanvasSource.DefinitionKind.NamedFormula).ToList();
        while (pending.Count > 0)
        {
            var done = pending.Where(d => Check(d.Expression).IsSuccess).ToList();
            if (done.Count == 0)
                throw new InvalidOperationException("named formulas that don't bind: " + string.Join(", ", pending.Select(p =>
                    p.Name + " (" + string.Join("; ", Check(p.Expression).Errors.Select(e => e.Message)) + ")")));
            foreach (var d in done) Engine.UpdateVariable(d.Name, Eval(d.Expression));
            pending = pending.Except(done).ToList();
        }
    }

    /// <summary>
    /// The two liberties taken with the source formulas: Parent.X / Self.X read the records ParentRec / SelfRec (the engine has no
    /// Parent or Self), and Refresh( calls the episode stub RefreshData( (the engine's own Refresh only accepts its managed
    /// connections).
    /// </summary>
    public static string Rewrite(string formula) =>
        Regex.Replace(Regex.Replace(formula, @"\b(Parent|Self)\.", m => $"{m.Groups[1].Value}Rec."), @"\bRefresh\(", "RefreshData(");

    public FormulaValue Eval(string formula)
    {
        var result = Engine.EvalAsync(Rewrite(formula), CancellationToken.None, Behavior, dataSymbols, runtime).GetAwaiter().GetResult();
        return result is ErrorValue e ? throw new InvalidOperationException(string.Join("; ", e.Errors.Select(x => x.Message))) : result;
    }

    public CheckResult Check(string formula) => Engine.Check(Rewrite(formula), Behavior, dataSymbols);

    public string Text(string formula) => Eval(formula) switch { StringValue s => s.Value, BlankValue => "", var v => v.ToObject()?.ToString() ?? "" };
    public bool Bool(string formula) => Eval(formula) switch { BooleanValue b => b.Value, BlankValue => false, var v => throw new InvalidCastException(v.GetType().Name) };
    public decimal Number(string formula) => Eval(formula) switch { DecimalValue d => d.Value, NumberValue n => (decimal)n.Value, var v => throw new InvalidCastException(v.GetType().Name) };

    /// <summary>A Color value as #RRGGBB (alpha dropped: every colour in the app is opaque).</summary>
    public string Hex(string formula) => Eval(formula) is ColorValue c ? $"#{c.Value.R:X2}{c.Value.G:X2}{c.Value.B:X2}" : throw new InvalidCastException(formula);

    public string Prop(string control, string property) => Text(App.Formula(control, property));

    public FormulaValue Run(string control, string property)
    {
        var result = Eval(App.Formula(control, property));
        Recalc();
        return result;
    }

    public static string Field(RecordValue r, string name) => r.GetField(name) switch
    {
        StringValue s => s.Value,
        BlankValue => "",
        OptionSetValue o => o.DisplayName,
        var v => v.ToObject()?.ToString() ?? "",
    };

    private void Enum(string name, params string[] members) =>
        Engine.UpdateVariable(name, FormulaValue.NewRecordFromFields(members.Select(m => new NamedValue(m, S(m)))));

    private sealed class UserFunction(Func<string> email) : ReflectionFunction("User", RecordType.Empty().Add("Email", FormulaType.String).Add("FullName", FormulaType.String))
    {
        public RecordValue Execute() => FormulaValue.NewRecordFromFields(new NamedValue("Email", S(email())), new NamedValue("FullName", S("Alex Demo")));
    }

    /// <summary>Refresh(table) and Reset(control): recorded, nothing else (Power Apps reloads the data / restores Default).</summary>
    private sealed class RefreshFunction(List<string> calls, TableType table) : ReflectionFunction("RefreshData", FormulaType.Boolean, table)
    {
        public BooleanValue Execute(TableValue target) { calls.Add("Refresh()"); return FormulaValue.New(true); }
    }

    private sealed class ResetFunction(List<string> calls) : ReflectionFunction("Reset", FormulaType.Boolean, RecordType.Empty())
    {
        public BooleanValue Execute(RecordValue control) { calls.Add("Reset()"); return FormulaValue.New(true); }
    }
}

/// <summary>An in-memory table: Dataverse rows as the tests seed them (no writes happen on the home screen).</summary>
public sealed class InMemoryTable(RecordType recordType, IEnumerable<RecordValue> seed, string key) : TableValue(recordType.ToTable())
{
    private readonly List<RecordValue> rows = seed.ToList();
    public string Key { get; } = key;
    public override IEnumerable<DValue<RecordValue>> Rows => rows.ToList().Select(DValue<RecordValue>.Of);
}
