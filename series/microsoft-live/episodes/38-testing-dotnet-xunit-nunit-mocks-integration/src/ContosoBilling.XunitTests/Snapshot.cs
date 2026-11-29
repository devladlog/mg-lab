using System.Runtime.CompilerServices;
using System.Text.Json;

namespace ContosoBilling.XunitTests;

/// <summary>A minimal snapshot (approval) helper: the value as indented JSON must equal Snapshots/name.approved.json.
/// On a mismatch it writes name.received.json next to it, so a reviewer can diff and approve by renaming.</summary>
public static class Snapshot
{
    private static readonly JsonSerializerOptions Json = new() { WriteIndented = true };

    public static void Match(object value, string name, [CallerFilePath] string sourceFile = "")
    {
        var folder = Path.Combine(Path.GetDirectoryName(sourceFile)!, "Snapshots");
        var approved = Path.Combine(folder, $"{name}.approved.json");
        var received = Path.Combine(folder, $"{name}.received.json");
        var actual = JsonSerializer.Serialize(value, Json) + "\n";

        if (File.Exists(approved) && File.ReadAllText(approved) == actual)
        {
            File.Delete(received);
            return;
        }
        File.WriteAllText(received, actual);
        Assert.Fail($"Snapshot {name} differs from the approved file. Compare {name}.received.json with {name}.approved.json.");
    }
}
