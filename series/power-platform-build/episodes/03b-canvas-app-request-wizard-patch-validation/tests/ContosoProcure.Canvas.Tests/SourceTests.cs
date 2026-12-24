namespace ContosoProcure.Canvas.Tests;

/// <summary>What FlowTests, FormulaTests and LintTests share: the app source (src/app/Src), read once, and a new
/// harness over it for every test.</summary>
public static class SourceTests
{
    public static readonly CanvasSource AppSource = new(CanvasSource.AppDir);

    public static Harness NewHarness() => new(AppSource);
}
