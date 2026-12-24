Formulas typed during the demo and then replaced. They are here so the walkthrough shows real text and the tests can prove the
shipped app never contains them (tests/ContosoProcure.Canvas.Tests/LintTests.cs).

- `duplicate-check-not-delegable.fx`: the first version of the duplicate check. DateDiff on a column is not in the
  Dataverse delegable list, so Studio underlines it and only the first rows (Data row limit, 500 by default) are checked.
- `lines-loop-patch.fx`: one Patch per cart line inside ForAll. Planned as the comparison only; after the test runs of
  24 Nov 2026 it is what SaveRequest ships (src/app/Src/App.pa.yaml): the single Collect plus a count of the lines that
  was typed during the demo rolled back every save in the published app.
