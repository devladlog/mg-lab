using System.Globalization;
using System.Text.Json;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Core;
using Microsoft.PowerFx.Core.Utils;
using Microsoft.PowerFx.Functions;
using Microsoft.PowerFx.Types;

namespace ContosoProcure.Canvas.Tests;

/// <summary>
/// Runs Contoso Buy's part 3B formulas (App.Formulas named formulas and UDFs, and every control property) on Microsoft's
/// open-source Power Fx interpreter (1.8.1), the same approach as powerapps/11.
///
/// The Dataverse tables are not hand-written: record types, choices and lookups come from src/schema/contosoprocure.schema.json,
/// a byte-for-byte copy of the shared schema in series/power-platform-build/solution. Added on top, because every Dataverse
/// table has them: the primary key (displayed with the table's name), 'Created On' and 'Created By'; plus the system tables the
/// app reads: Users, Environment Variable Definitions and Environment Variable Values. The system Status (statecode) column is
/// not modelled, which is why the app addresses its own status column as cpr_status.
///
/// Stubbed (the interpreter has none of these): Notify, Navigate, User(). Calls are recorded in Calls. Controls are plain
/// records set by the test. The clock is fixed: Now() = Monday 7 December 2026, 09:00 UTC.
/// This proves the formulas' logic, not delegation, security roles or what Studio renders: see README.
/// </summary>
public sealed class Harness
{
    public static readonly DateTime DefaultNow = new(2026, 12, 7, 9, 0, 0, DateTimeKind.Utc);
    public static readonly RecordType ScreenType = RecordType.Empty().Add("Name", FormulaType.String).Add("Size", FormulaType.Number);
    public static readonly string[] ScreenNames = ["HomeScreen", "CatalogScreen", "RequestScreen"];
    public const string AlexEmail = "alex.demo@contoso.com";
    public const string SamEmail = "sam.demo@contoso.com";

    public CanvasSource App { get; }
    public JsonElement Schema { get; }
    public RecalcEngine Engine { get; }
    public List<string> Calls { get; } = new();
    public DefinitionsCheckResult FunctionsResult { get; private set; } = null!;
    public Dictionary<string, RecordType> Types { get; } = new();
    public Dictionary<string, OptionSet> OptionSets { get; } = new();
    public Dictionary<string, string> PluralNames { get; } = new();
    public RecordType CartLineType { get; private set; } = RecordType.Empty();
    public string UserEmail { get; set; } = AlexEmail;

    private readonly SymbolTable dataSymbols = new();
    private readonly ReadOnlySymbolValues dataValues;
    private readonly Dictionary<string, ISymbolSlot> slots = new();
    private readonly RuntimeConfig runtime;
    private readonly FixedClock clock = new(DefaultNow);
    private static readonly ParserOptions Behavior = new() { AllowsSideEffects = true };

    public static JsonElement LoadSchema() =>
        JsonDocument.Parse(File.ReadAllText(Path.Combine(CanvasSource.EpisodeDir, "src", "schema", "contosoprocure.schema.json"))).RootElement;

    /// <summary>The custom tables the app reads or writes, in the order their lookups need them.</summary>
    public static readonly string[] AppTables = ["cpr_department", "cpr_costcentre", "cpr_catalogitem", "cpr_purchaserequest", "cpr_purchaserequestline"];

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
        config.AddFunction(new NotifyFunction(Calls));
        config.AddFunction(new NavigateFunction(Calls));
        config.AddFunction(new UserFunction(() => UserEmail));
        Engine = new RecalcEngine(config);

        var mutable = new SymbolProperties { CanMutate = true };
        foreach (var (logical, plural) in PluralNames)
            slots[logical] = dataSymbols.AddVariable(plural, Types[logical].ToTable(), mutable);
        slots["cart"] = dataSymbols.AddVariable("cart", CartLineType.ToTable(), mutable);
        dataValues = dataSymbols.CreateValues();
        SeedData();

        runtime = new RuntimeConfig(dataValues);
        runtime.AddService<IClockService>(clock);
        runtime.AddService(TimeZoneInfo.Utc);
        runtime.SetCulture(new CultureInfo("en-GB"));

        Enum("NotificationType", "Success", "Error", "Warning", "Information");
        Enum("FontWeight", "Normal", "Semibold", "Bold", "Lighter");
        Enum("DisplayMode", "Edit", "View", "Disabled");
        Enum("ScreenTransition", "None", "Cover", "UnCover", "Fade");
        Enum("ButtonLayout", "IconBefore", "IconAfter", "IconOnly");
        Enum("ButtonAppearance", "Primary", "Secondary", "Outline", "Subtle", "Transparent");
        Enum("TextInputType", "SingleLine", "Multiline", "Password", "Search");
        Enum("TriggerOutput", "Keypress", "FocusOut", "Delayed");
        Enum("ValidationState", "None", "Error");
        Enum("LayoutDirection", "Horizontal", "Vertical");
        Enum("LayoutAlignItems", "Start", "Center", "End", "Stretch");
        Enum("LayoutOverflow", "Hide", "Scroll");
        Enum("Align", "Left", "Center", "Right", "Justify");
        Enum("OptionLayout", "Vertical", "Horizontal");   // modern Radio (live Studio, 24 Nov 2026)
        Enum("DecimalPrecision", "Auto", "0", "1", "2", "3");
        // Learn (create responsive layouts): Small = 1 (phone), Medium = 2, Large = 3, ExtraLarge = 4.
        Engine.UpdateVariable("ScreenSize", FormulaValue.NewRecordFromFields(
            new NamedValue("Small", FormulaValue.New(1m)), new NamedValue("Medium", FormulaValue.New(2m)),
            new NamedValue("Large", FormulaValue.New(3m)), new NamedValue("ExtraLarge", FormulaValue.New(4m))));
        foreach (var s in ScreenNames) SetScreen(s, 1);

        Engine.UpdateVariable("selectedCategory", FormulaValue.NewBlank(OptionSets["cpr_category"].FormulaType));
        Engine.UpdateVariable("lastRequestNumber", FormulaValue.NewBlank(FormulaType.String));
        Engine.UpdateVariable("showErrors", FormulaValue.New(false));

        SetLayoutRecords();
        SetControls();
        LoadFormulas();
    }

    // ---- schema -> types ------------------------------------------------------------------------------------------------

    private static string Identifier(string label) => new string(label.Where(char.IsLetterOrDigit).ToArray());

    private OptionSet NewOptionSet(PowerFxConfig config, string name, JsonElement options)
    {
        var labels = options.EnumerateArray().Select(o => o[0].GetString()!).ToList();
        var os = new OptionSet(name, DisplayNameUtility.MakeUnique(labels.ToDictionary(Identifier, n => n)));
        config.AddOptionSet(os);
        return os;
    }

    private void BuildTypes(PowerFxConfig config)
    {
        // Users: the systemuser columns the app reads.
        Types["systemuser"] = RecordType.Empty().Add("systemuserid", FormulaType.Guid, "User")
            .Add("fullname", FormulaType.String, "Full Name").Add("internalemailaddress", FormulaType.String, "Primary Email");
        PluralNames["systemuser"] = "Users";

        // Environment variables (Dataverse tables, Learn: environment variables overview / FAQ).
        Types["environmentvariabledefinition"] = RecordType.Empty()
            .Add("environmentvariabledefinitionid", FormulaType.Guid, "Environment Variable Definition")
            .Add("schemaname", FormulaType.String, "Schema Name").Add("displayname", FormulaType.String, "Display Name")
            .Add("defaultvalue", FormulaType.String, "Default Value");
        PluralNames["environmentvariabledefinition"] = "Environment Variable Definitions";
        Types["environmentvariablevalue"] = RecordType.Empty()
            .Add("environmentvariablevalueid", FormulaType.Guid, "Environment Variable Value")
            .Add("value", FormulaType.String, "Value")
            .Add("environmentvariabledefinitionid", Types["environmentvariabledefinition"], "Environment Variable Definition");
        PluralNames["environmentvariablevalue"] = "Environment Variable Values";

        foreach (var g in Schema.GetProperty("globalChoices").EnumerateArray())
            OptionSets[g.GetProperty("name").GetString()!] = NewOptionSet(config, g.GetProperty("displayName").GetString()!, g.GetProperty("options"));

        var tables = Schema.GetProperty("tables").EnumerateArray().ToDictionary(t => t.GetProperty("logicalName").GetString()!);
        var relationships = Schema.GetProperty("relationships").EnumerateArray().ToList();
        foreach (var logical in AppTables)
        {
            var t = tables[logical];
            var plural = t.GetProperty("pluralName").GetString()!;
            var primary = t.GetProperty("primary");
            var rt = RecordType.Empty().Add($"{logical}id", FormulaType.Guid, t.GetProperty("displayName").GetString()!)
                .Add(primary.GetProperty("logicalName").GetString()!, FormulaType.String, primary.GetProperty("displayName").GetString()!)
                .Add("createdon", FormulaType.DateTime, "Created On")
                .Add("createdby", Types["systemuser"], "Created By");
            foreach (var c in t.GetProperty("columns").EnumerateArray())
            {
                var colLogical = c.GetProperty("logicalName").GetString()!;
                var display = c.GetProperty("displayName").GetString()!;
                FormulaType? ft = c.GetProperty("type").GetString() switch
                {
                    "text" or "autonumber" or "multiline" => FormulaType.String,
                    "decimal" or "whole" or "rollup" or "formula" => FormulaType.Number,
                    // Live Studio, 24 Nov 2026: Patch into 'Sole source' demanded 'Sole source (Purchase requests)'.Yes/.No (a
                    // two-option value), while 'Active = true' on catalog items binds as Boolean. Both are Boolean in Dataverse.
                    "boolean" when colLogical != "cpr_solesource" => FormulaType.Boolean,
                    "boolean" => (OptionSets[$"{logical}.{colLogical}"] = NewOptionSet(config, $"{display} ({plural})",
                        JsonDocument.Parse("[[\"No\"],[\"Yes\"]]").RootElement)).FormulaType,
                    "date" => FormulaType.Date,
                    "datetime" => FormulaType.DateTime,
                    "choice" when c.TryGetProperty("globalChoice", out var g) => OptionSets[g.GetString()!].FormulaType,
                    "choice" => (OptionSets[$"{logical}.{colLogical}"] = NewOptionSet(config, $"{display} ({plural})", c.GetProperty("options"))).FormulaType,
                    "file" or "multichoice" => null,
                    var other => throw new NotSupportedException(other),
                };
                if (ft != null) rt = rt.Add(colLogical, ft, display);
            }
            foreach (var r in relationships.Where(r => r.GetProperty("referencing").GetString() == logical))
            {
                var target = r.GetProperty("referenced").GetString()!;
                if (!Types.ContainsKey(target)) continue;   // vendors (account) are not part of the app's model in 3B
                rt = rt.Add(r.GetProperty("lookup").GetString()!, Types[target], r.GetProperty("lookupDisplayName").GetString()!);
            }
            Types[logical] = rt;
            PluralNames[logical] = plural;
        }

        // The cart: a local collection, one row per catalog item.
        CartLineType = RecordType.Empty().Add("ItemId", FormulaType.Guid).Add("SKU", FormulaType.String).Add("Item", FormulaType.String)
            .Add("Unit", FormulaType.String).Add("Category", OptionSets["cpr_category"].FormulaType)
            .Add("UnitPrice", FormulaType.Number).Add("Quantity", FormulaType.Number);
    }

    public TableValue Table(string logical) => (TableValue)dataValues.Get(slots[logical]);
    public TableValue Cart => (TableValue)dataValues.Get(slots["cart"]);

    public static Guid Id(int n) => new($"00000000-0000-0000-0000-{n:D12}");

    public OptionSetValue Option(string optionSet, string label)
    {
        var os = OptionSets[optionSet];
        return os.TryGetValue(new DName(Identifier(label)), out var v) ? v : throw new ArgumentException($"{optionSet}: {label}");
    }

    public RecordValue Row(string logical, params (string Field, FormulaValue Value)[] values)
    {
        var rt = Types[logical];
        var given = values.ToDictionary(v => v.Field, v => v.Value);
        foreach (var k in given.Keys) if (rt.GetFieldTypes().All(f => f.Name != k)) throw new ArgumentException($"{logical} has no column {k}");
        return FormulaValue.NewRecordFromFields(rt, rt.GetFieldTypes().Select(f =>
            new NamedValue(f.Name, given.TryGetValue(f.Name, out var v) ? v : FormulaValue.NewBlank(f.Type))));
    }

    private static FormulaValue S(string s) => FormulaValue.New(s);
    private static FormulaValue N(double d) => FormulaValue.New(d);
    private FormulaValue At(int daysAgo) => FormulaValue.New(DateTime.SpecifyKind(DefaultNow.AddDays(-daysAgo), DateTimeKind.Utc));

    public RecordValue Alex { get; private set; } = null!;
    public RecordValue Sam { get; private set; } = null!;

    /// <summary>
    /// A small, fictional slice of the part 1B seed: two departments, three cost centres, six catalog items, the two
    /// thresholds, and Alex's recent history (one line 10 days ago, one 20 days ago) plus one line of Sam's.
    /// </summary>
    private void SeedData()
    {
        Alex = Row("systemuser", ("systemuserid", FormulaValue.New(Id(1))), ("fullname", S("Alex Demo")), ("internalemailaddress", S(AlexEmail)));
        Sam = Row("systemuser", ("systemuserid", FormulaValue.New(Id(2))), ("fullname", S("Sam Demo")), ("internalemailaddress", S(SamEmail)));
        Set("systemuser", [Alex, Sam], "systemuserid");

        var finance = Row("environmentvariabledefinition", ("environmentvariabledefinitionid", FormulaValue.New(Id(11))),
            ("schemaname", S("cpr_FinanceThreshold")), ("displayname", S("Finance threshold")), ("defaultvalue", S("10000")));
        var threeQuote = Row("environmentvariabledefinition", ("environmentvariabledefinitionid", FormulaValue.New(Id(12))),
            ("schemaname", S("cpr_ThreeQuoteThreshold")), ("displayname", S("Three quote threshold")), ("defaultvalue", S("2500")));
        Set("environmentvariabledefinition", [finance, threeQuote], "environmentvariabledefinitionid");
        Set("environmentvariablevalue", [], "environmentvariablevalueid");

        var ops = Row("cpr_department", ("cpr_departmentid", FormulaValue.New(Id(21))), ("cpr_name", S("Operations")), ("cpr_code", S("OPS")));
        var it = Row("cpr_department", ("cpr_departmentid", FormulaValue.New(Id(22))), ("cpr_name", S("IT")), ("cpr_code", S("IT")));
        Set("cpr_department", [ops, it], "cpr_departmentid");

        RecordValue Centre(int n, string code, string name, RecordValue dept, string site, double budget, double remaining) =>
            Row("cpr_costcentre", ("cpr_costcentreid", FormulaValue.New(Id(n))), ("cpr_code", S(code)), ("cpr_name", S(name)),
                ("cpr_departmentid", dept), ("cpr_site", Option("cpr_site", site)), ("cpr_annualbudget", N(budget)),
                ("cpr_committed", N(budget - remaining)), ("cpr_remaining", N(remaining)));
        Set("cpr_costcentre", [
            Centre(31, "OPS-LIS-01", "Operations Lisbon", ops, "Lisbon", 180000, 42000),
            Centre(32, "OPS-POR-01", "Operations Porto", ops, "Porto", 120000, 3100),
            Centre(33, "IT-CEN-01", "IT Central", it, "Central", 250000, 90000),
        ], "cpr_costcentreid");

        RecordValue Item(int n, string sku, string name, string category, double price, string unit, bool active = true) =>
            Row("cpr_catalogitem", ("cpr_catalogitemid", FormulaValue.New(Id(n))), ("cpr_sku", S(sku)), ("cpr_name", S(name)),
                ("cpr_category", Option("cpr_category", category)), ("cpr_unitprice", N(price)), ("cpr_unit", S(unit)), ("cpr_active", FormulaValue.New(active)));
        var helmet = Item(41, "PPE-0001", "Safety helmet, class E", "Safety and PPE", 18.5, "each");
        var gloves = Item(42, "PPE-0002", "Cut-resistant gloves", "Safety and PPE", 6.2, "pair");
        var detector = Item(43, "PPE-0014", "Four-gas detector", "Safety and PPE", 1550, "each");
        var dock = Item(44, "ITH-0007", "USB-C docking station", "IT hardware", 285, "each");
        var drill = Item(45, "TLS-0003", "Cordless drill 18 V", "Tools and equipment", 189, "each");
        var retired = Item(46, "TLS-0099", "Corded drill (retired)", "Tools and equipment", 75, "each", active: false);
        Set("cpr_catalogitem", [helmet, gloves, detector, dock, drill, retired], "cpr_catalogitemid");

        RecordValue Request(int n, string number, string title, RecordValue owner, int daysAgo, string status) =>
            Row("cpr_purchaserequest", ("cpr_purchaserequestid", FormulaValue.New(Id(n))), ("cpr_requestnumber", S(number)), ("cpr_title", S(title)),
                ("cpr_status", Option("cpr_purchaserequest.cpr_status", status)), ("createdon", At(daysAgo)), ("createdby", owner));
        var r1 = Request(51, "PR-01493", "Safety helmets for the Porto crew", Alex, 10, "Approved");
        var r2 = Request(52, "PR-01410", "Cordless drill", Alex, 20, "Received");
        var r3 = Request(53, "PR-01495", "Helmets for the Lisbon crew", Sam, 3, "Submitted");
        Set("cpr_purchaserequest", [r1, r2, r3], "cpr_purchaserequestid");

        RecordValue Line(int n, RecordValue request, RecordValue item, double qty, RecordValue owner, int daysAgo) =>
            Row("cpr_purchaserequestline", ("cpr_purchaserequestlineid", FormulaValue.New(Id(n))), ("cpr_name", S(((StringValue)item.GetField("cpr_name")).Value)),
                ("cpr_purchaserequestid", request), ("cpr_catalogitemid", item), ("cpr_quantity", N(qty)),
                ("cpr_unitprice", item.GetField("cpr_unitprice")), ("createdon", At(daysAgo)), ("createdby", owner));
        Set("cpr_purchaserequestline", [
            Line(61, r1, helmet, 6, Alex, 10),
            Line(62, r2, drill, 1, Alex, 20),
            Line(63, r3, gloves, 12, Sam, 3),
        ], "cpr_purchaserequestlineid");

        dataValues.Set(slots["cart"], new CollectionTable(CartLineType, []));
    }

    private void Set(string logical, IEnumerable<RecordValue> rows, string key)
    {
        string? autoNumber = logical == "cpr_purchaserequest" ? "cpr_requestnumber" : null;
        var table = new DataverseTable(Types[logical], rows, key, () => clock.UtcNow,
            () => Table("systemuser").Rows.Select(r => r.Value).First(u => ((StringValue)u.GetField("internalemailaddress")).Value == UserEmail),
            autoNumber, 1500);
        if (logical == "cpr_purchaserequest")
            table.AfterRemove = () => (Table("cpr_purchaserequestline") as DataverseTable)?.RemoveOrphans("cpr_purchaserequestid", Table("cpr_purchaserequest"), "cpr_purchaserequestid");
        dataValues.Set(slots[logical], table);
    }

    /// <summary>Gives an environment variable a current value (an Environment Variable Values row), as an admin would in DEV.</summary>
    public void SetCurrentValue(string schemaName, string value)
    {
        Do($"Collect('Environment Variable Values', {{ Value: \"{value}\", 'Environment Variable Definition': LookUp('Environment Variable Definitions', 'Schema Name' = \"{schemaName}\") }})");
    }

    public void MakePartlyFailing(string logical, int allow) => ((DataverseTable)Table(logical)).AcceptOnly = allow;

    public void MakeFailing(string logical, string message) =>
        dataValues.Set(slots[logical], new FailingTable(Table(logical), message));

    // ---- screens, layout, controls --------------------------------------------------------------------------------------

    private void SetScreen(string name, int size) =>
        Engine.UpdateVariable(name, FormulaValue.NewRecordFromFields(ScreenType, new NamedValue("Name", S(name)), new NamedValue("Size", FormulaValue.New((double)size))));

    public void SetScreenSize(int size) { foreach (var s in ScreenNames) SetScreen(s, size); }

    private void SetLayoutRecords()
    {
        Engine.UpdateVariable("ParentRec", FormulaValue.NewRecordFromFields(
            new NamedValue("Width", FormulaValue.New(390m)), new NamedValue("Height", FormulaValue.New(844m)),
            new NamedValue("TemplateWidth", FormulaValue.New(390m)), new NamedValue("TemplateHeight", FormulaValue.New(132m))));
        SetSelf();
    }

    public void SetSelf(string text = "", double value = 0) =>
        Engine.UpdateVariable("SelfRec", FormulaValue.NewRecordFromFields(
            new NamedValue("Text", S(text)), new NamedValue("Value", FormulaValue.New(value)), new NamedValue("Visible", FormulaValue.New(true))));

    private void SetControls()
    {
        SetControl("txtCatalogSearch", ("Text", S("")));
        SetControl("txtJustification", ("Text", S("")));
        SetControl("cmbCostCentre", ("Selected", FormulaValue.NewBlank(Types["cpr_costcentre"])));
        SetControl("dpNeededBy", ("SelectedDate", FormulaValue.NewDateOnly(new DateTime(2026, 12, 21))));
        SetControl("radPriority", ("Selected", FormulaValue.NewRecordFromFields(new NamedValue("Value", S("Normal")))));
        SetControl("tglSoleSource", ("Checked", FormulaValue.New(false)));
        SetControl("galCatalog", ("AllItems", FormulaValue.NewTable(Types["cpr_catalogitem"])));
    }

    public void SetControl(string name, params (string Property, FormulaValue Value)[] props) =>
        Engine.UpdateVariable(name, FormulaValue.NewRecordFromFields(props.Select(p => new NamedValue(p.Property, p.Value))));

    public void PickCostCentre(string code) => SetControl("cmbCostCentre", ("Selected", CostCentre(code)));
    public RecordValue CostCentre(string code) => Table("cpr_costcentre").Rows.Select(r => r.Value).First(r => ((StringValue)r.GetField("cpr_code")).Value == code);
    public RecordValue CatalogItem(string sku) => Table("cpr_catalogitem").Rows.Select(r => r.Value).First(r => ((StringValue)r.GetField("cpr_sku")).Value == sku);
    /// <summary>ThisItem for the next formulas: a gallery row, scoped per call so each gallery can have its own row type.</summary>
    public void SetThisItem(RecordValue? row) => thisItem = row;
    private RecordValue? thisItem;

    private (ReadOnlySymbolTable Symbols, RuntimeConfig Runtime) Scope()
    {
        if (thisItem == null) return (dataSymbols, runtime);
        var table = new SymbolTable();
        var slot = table.AddVariable("ThisItem", thisItem.Type);
        var values = table.CreateValues();
        values.Set(slot, thisItem);
        var rc = new RuntimeConfig(ReadOnlySymbolValues.Compose(dataValues, values));
        rc.AddService<IClockService>(clock);
        rc.AddService(TimeZoneInfo.Utc);
        rc.SetCulture(new CultureInfo("en-GB"));
        return (ReadOnlySymbolTable.Compose(table, dataSymbols), rc);
    }
    public void SetVariable(string name, FormulaValue value) => Engine.UpdateVariable(name, value);

    /// <summary>Taps Add on a catalog card: the real btnAddToCart.OnSelect with ThisItem = that catalog item.</summary>
    public void AddToCart(string sku, int times = 1)
    {
        for (var i = 0; i < times; i++) { SetThisItem(CatalogItem(sku)); Run("btnAddToCart", "OnSelect"); }
        SetThisItem(null);
    }

    // ---- formulas -------------------------------------------------------------------------------------------------------

    private void LoadFormulas()
    {
        // Named formulas first (UDFs read them), then the UDFs, then named formulas that call UDFs.
        Recalc(allowPending: true);
        var udfs = string.Join("\n", App.Definitions().Where(d => d.Kind != CanvasSource.DefinitionKind.NamedFormula).Select(d => Rewrite(d.Text) + ";"));
        FunctionsResult = Engine.AddUserDefinedFunction(udfs, CultureInfo.InvariantCulture,
            ReadOnlySymbolTable.Compose(Engine.EngineSymbols, dataSymbols), allowSideEffects: true);
        if (!FunctionsResult.IsSuccess) return;   // SourceTests reports the errors
        Recalc();
    }

    /// <summary>Evaluates the named formulas in dependency order; Power Apps does this on its own, tests call it after a write.</summary>
    public void Recalc(bool allowPending = false)
    {
        var pending = App.Definitions().Where(d => d.Kind == CanvasSource.DefinitionKind.NamedFormula).ToList();
        while (pending.Count > 0)
        {
            var done = pending.Where(d => Engine.Check(Rewrite(d.Expression), Behavior, dataSymbols).IsSuccess).ToList();
            if (done.Count == 0)
            {
                if (allowPending) return;
                throw new InvalidOperationException("named formulas that don't bind: " + string.Join("; ", pending.Select(p => p.Name + ": " + string.Join(" | ", Check(p.Expression).Errors.Select(e => e.Message)))));
            }
            var saved = thisItem; thisItem = null;
            foreach (var d in done) Engine.UpdateVariable(d.Name, Eval(d.Expression));
            thisItem = saved;
            pending = pending.Except(done).ToList();
        }
    }

    /// <summary>
    /// Two rewrites. The engine has no Parent or Self, so Parent.X and Self.X read two plain records (as in powerapps/11).
    /// And the interpreter (1.8.1) has no Defaults ("recognized but not supported"), so Patch(T, Defaults(T), record), the
    /// create pattern the live app needs, is read as Collect(T, record): the same result, one new row, returned.
    /// </summary>
    public static string Rewrite(string formula) =>
        System.Text.RegularExpressions.Regex.Replace(
            System.Text.RegularExpressions.Regex.Replace(formula, @"Patch\(('[^']+'), Defaults\(\1\), ", "Collect($1, "),
            @"\b(Parent|Self)\.", m => $"{m.Groups[1].Value}Rec.");

    public FormulaValue Eval(string formula)
    {
        var (symbols, rc) = Scope();
        var result = Engine.EvalAsync(Rewrite(formula), CancellationToken.None, Behavior, symbols, rc).GetAwaiter().GetResult();
        return result is ErrorValue e ? throw new InvalidOperationException(string.Join("; ", e.Errors.Select(x => x.Message))) : result;
    }

    public CheckResult Check(string formula) => Engine.Check(Rewrite(formula), Behavior, Scope().Symbols);

    public string Text(string formula) => Eval(formula) switch { StringValue s => s.Value, BlankValue => "", var v => v.ToObject()?.ToString() ?? "" };
    public bool Bool(string formula) => Eval(formula) switch { BooleanValue b => b.Value, BlankValue => false, var v => throw new InvalidCastException(v.GetType().Name) };
    public decimal Number(string formula) => Eval(formula) switch
    {
        DecimalValue d => d.Value, NumberValue n => (decimal)n.Value, BlankValue => 0m, var v => throw new InvalidCastException(v.GetType().Name)
    };

    public FormulaValue Run(string control, string property)
    {
        var result = Eval(App.Formula(control, property));
        Recalc();
        return result;
    }

    public FormulaValue Do(string formula)
    {
        var result = Eval(formula);
        Recalc();
        return result;
    }

    public static string Field(RecordValue r, string name) => r.GetField(name) switch
    {
        StringValue s => s.Value,
        BlankValue => "",
        OptionSetValue o => o.DisplayName,
        DateValue d => d.GetConvertedValue(TimeZoneInfo.Utc).ToString("yyyy-MM-dd"),
        DateTimeValue dt => dt.GetConvertedValue(TimeZoneInfo.Utc).ToString("yyyy-MM-dd HH:mm"),
        BooleanValue b => b.Value ? "true" : "false",
        RecordValue rec => rec.Fields.Select(f => f.Value).OfType<StringValue>().Skip(0).FirstOrDefault()?.Value ?? "",
        var v => Convert.ToString(v.ToObject(), CultureInfo.InvariantCulture) ?? "",
    };

    public IReadOnlyList<RecordValue> Rows(string logical) => Table(logical).Rows.Select(r => r.Value).ToList();
    public IReadOnlyList<RecordValue> CartRows => Cart.Rows.Select(r => r.Value).ToList();

    private void Enum(string name, params string[] members) =>
        Engine.UpdateVariable(name, FormulaValue.NewRecordFromFields(members.Select(m => new NamedValue(m, S(m)))));

    private sealed class FixedClock(DateTime now) : IClockService
    {
        public DateTime UtcNow { get; set; } = now;
    }

    private sealed class NotifyFunction(List<string> calls) : ReflectionFunction("Notify", FormulaType.Boolean, FormulaType.String, FormulaType.String)
    {
        public BooleanValue Execute(StringValue message, StringValue type) { calls.Add($"Notify({type.Value}): {message.Value}"); return FormulaValue.New(true); }
    }

    private sealed class NavigateFunction(List<string> calls) : ReflectionFunction("Navigate", FormulaType.Boolean, ScreenType, FormulaType.String)
    {
        public BooleanValue Execute(RecordValue screen, StringValue transition)
        {
            calls.Add($"Navigate({((StringValue)screen.GetField("Name")).Value}, {transition.Value})");
            return FormulaValue.New(true);
        }
    }

    private sealed class UserFunction(Func<string> email) : ReflectionFunction("User", RecordType.Empty().Add("Email", FormulaType.String).Add("FullName", FormulaType.String))
    {
        public RecordValue Execute() => FormulaValue.NewRecordFromFields(new NamedValue("Email", S(email())), new NamedValue("FullName", S("Alex Demo")));
    }
}
