using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

namespace ContosoProcure.Canvas.Tests;

/// <summary>
/// An in-memory table that behaves like a Dataverse table for Collect, Patch and Remove: on append it assigns the primary key,
/// Created On (the fixed clock), Created By (the signed-in user) and, for Purchase requests, the autonumber (PR-01501, ...);
/// Patch replaces the matching row (by reference, else by key) with the base plus the changes; Remove deletes by key and,
/// like the parental relationship in the schema, the caller removes children (see RemoveCascade).
/// </summary>
public sealed class DataverseTable : TableValue
{
    private readonly List<RecordValue> rows;
    private readonly RecordType recordType;
    private readonly string key;
    private readonly Func<DateTime> now;
    private readonly Func<RecordValue> currentUser;
    private readonly string? autoNumberColumn;
    private int nextNumber;
    /// <summary>Runs after a Remove: the harness uses it for the Parental relationship (removing a request removes its lines).</summary>
    public Action? AfterRemove { get; set; }
    /// <summary>When set, appends after this many fail (a write of many rows that partly succeeds).</summary>
    public int? AcceptOnly { get; set; }

    public DataverseTable(RecordType recordType, IEnumerable<RecordValue> seed, string key, Func<DateTime> now, Func<RecordValue> currentUser,
        string? autoNumberColumn, int lastNumber) : base(recordType.ToTable())
    {
        this.recordType = recordType;
        this.key = key;
        this.now = now;
        this.currentUser = currentUser;
        this.autoNumberColumn = autoNumberColumn;
        nextNumber = lastNumber + 1;
        rows = seed.ToList();
    }

    public override IEnumerable<DValue<RecordValue>> Rows => rows.ToList().Select(DValue<RecordValue>.Of);

    private bool Has(string field) => recordType.GetFieldTypes().Any(f => f.Name == field);

    private RecordValue Full(Func<string, FormulaValue?> value) =>
        FormulaValue.NewRecordFromFields(recordType, recordType.GetFieldTypes().Select(f =>
            new NamedValue(f.Name, value(f.Name) ?? FormulaValue.NewBlank(f.Type))));

    public override Task<DValue<RecordValue>> AppendAsync(RecordValue record, CancellationToken cancellationToken)
    {
        if (AcceptOnly is { } n && n <= 0)
            return Task.FromResult(DValue<RecordValue>.Of(FormulaValue.NewError(new ExpressionError { Message = "Refused by the test", Kind = ErrorKind.CreatePermission })));
        if (AcceptOnly != null) AcceptOnly--;
        var given = record.Fields.ToDictionary(f => f.Name, f => f.Value);
        given[key] = FormulaValue.New(Guid.NewGuid());
        if (Has("createdon")) given["createdon"] = FormulaValue.New(now());
        if (Has("createdby")) given["createdby"] = currentUser();
        if (autoNumberColumn != null) given[autoNumberColumn] = FormulaValue.New($"PR-{nextNumber++:D5}");
        var full = Full(n => given.GetValueOrDefault(n));
        rows.Add(full);
        return Task.FromResult(DValue<RecordValue>.Of(full));
    }

    private int IndexOf(RecordValue r)
    {
        var at = rows.FindIndex(x => ReferenceEquals(x, r));
        return at >= 0 ? at : rows.FindIndex(x => x.GetField(key).ToObject()?.ToString() == r.GetField(key).ToObject()?.ToString());
    }

    protected override Task<DValue<RecordValue>> PatchCoreAsync(RecordValue baseRecord, RecordValue changeRecord, CancellationToken cancellationToken)
    {
        var at = IndexOf(baseRecord);
        if (at < 0) return Task.FromResult(DValue<RecordValue>.Of(FormulaValue.NewError(new ExpressionError { Message = "The record isn't in the table", Kind = ErrorKind.NotFound })));
        var changed = changeRecord.Fields.ToDictionary(f => f.Name, f => f.Value);
        var merged = Full(n => changed.TryGetValue(n, out var v) ? v : rows[at].GetField(n));
        rows[at] = merged;
        return Task.FromResult(DValue<RecordValue>.Of(merged));
    }

    public override Task<DValue<BooleanValue>> RemoveAsync(IEnumerable<FormulaValue> recordsToRemove, bool all, CancellationToken cancellationToken)
    {
        foreach (var r in recordsToRemove.OfType<RecordValue>())
        {
            var at = IndexOf(r);
            if (at >= 0) rows.RemoveAt(at);
        }
        AfterRemove?.Invoke();
        return Task.FromResult(DValue<BooleanValue>.Of(FormulaValue.New(true)));
    }

    /// <summary>Removes children whose lookup points at a row that no longer exists (Parental relationship: cascade delete).</summary>
    public void RemoveOrphans(string lookup, TableValue parent, string parentKey)
    {
        var alive = parent.Rows.Select(r => r.Value.GetField(parentKey).ToObject()?.ToString()).ToHashSet();
        rows.RemoveAll(r => r.GetField(lookup) is RecordValue p && !alive.Contains(p.GetField(parentKey).ToObject()?.ToString()));
    }
}

/// <summary>A collection: Collect appends as given, Patch and Remove find the row by value, Clear empties it.</summary>
public sealed class CollectionTable(RecordType recordType, IEnumerable<RecordValue> seed) : TableValue(recordType.ToTable())
{
    private readonly List<RecordValue> rows = seed.ToList();

    public override IEnumerable<DValue<RecordValue>> Rows => rows.ToList().Select(DValue<RecordValue>.Of);

    private RecordValue Full(Func<string, FormulaValue?> value) =>
        FormulaValue.NewRecordFromFields(recordType, recordType.GetFieldTypes().Select(f => new NamedValue(f.Name, value(f.Name) ?? FormulaValue.NewBlank(f.Type))));

    private int IndexOf(RecordValue r)
    {
        var at = rows.FindIndex(x => ReferenceEquals(x, r));
        return at >= 0 ? at : rows.FindIndex(x => x.Fields.All(f => Equals(f.Value.ToObject(), r.GetField(f.Name).ToObject())));
    }

    public override Task<DValue<RecordValue>> AppendAsync(RecordValue record, CancellationToken cancellationToken)
    {
        var given = record.Fields.ToDictionary(f => f.Name, f => f.Value);
        var full = Full(n => given.GetValueOrDefault(n));
        rows.Add(full);
        return Task.FromResult(DValue<RecordValue>.Of(full));
    }

    protected override Task<DValue<RecordValue>> PatchCoreAsync(RecordValue baseRecord, RecordValue changeRecord, CancellationToken cancellationToken)
    {
        var at = IndexOf(baseRecord);
        if (at < 0) return Task.FromResult(DValue<RecordValue>.Of(FormulaValue.NewError(new ExpressionError { Message = "Not in the collection", Kind = ErrorKind.NotFound })));
        var changed = changeRecord.Fields.ToDictionary(f => f.Name, f => f.Value);
        rows[at] = Full(n => changed.TryGetValue(n, out var v) ? v : rows[at].GetField(n));
        return Task.FromResult(DValue<RecordValue>.Of(rows[at]));
    }

    public override Task<DValue<BooleanValue>> RemoveAsync(IEnumerable<FormulaValue> recordsToRemove, bool all, CancellationToken cancellationToken)
    {
        foreach (var r in recordsToRemove.OfType<RecordValue>()) { var at = IndexOf(r); if (at >= 0) rows.RemoveAt(at); }
        return Task.FromResult(DValue<BooleanValue>.Of(FormulaValue.New(true)));
    }

    public override Task<DValue<BooleanValue>> ClearAsync(CancellationToken cancellationToken)
    {
        rows.Clear();
        return Task.FromResult(DValue<BooleanValue>.Of(FormulaValue.New(true)));
    }
}

/// <summary>A table whose writes fail, like a Dataverse table the user can read but not create in (no Create privilege).</summary>
public sealed class FailingTable(TableValue inner, string message) : TableValue(inner.Type)
{
    public override IEnumerable<DValue<RecordValue>> Rows => inner.Rows;

    public override Task<DValue<RecordValue>> AppendAsync(RecordValue record, CancellationToken cancellationToken) =>
        Task.FromResult(DValue<RecordValue>.Of(FormulaValue.NewError(new ExpressionError { Message = message, Kind = ErrorKind.CreatePermission })));

    protected override Task<DValue<RecordValue>> PatchCoreAsync(RecordValue baseRecord, RecordValue changeRecord, CancellationToken cancellationToken) =>
        Task.FromResult(DValue<RecordValue>.Of(FormulaValue.NewError(new ExpressionError { Message = message, Kind = ErrorKind.EditPermissions })));
}
