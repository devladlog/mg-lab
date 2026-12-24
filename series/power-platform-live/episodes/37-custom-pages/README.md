# Custom Pages in Model-Driven Apps

Power Platform Live, episode 37. Three custom pages in one model-driven app: a requests board in the site map that leaves through `Navigate`, a *Quick approve* dialog opened from a command with the record passed in, and a *Budget* page in the side pane that follows the record you're on. Plus the publish order that catches everyone, the limits against canvas apps, and a check that the solution really contains every page the command script opens.

- **Related guide on devladlog.com:** [Model-driven apps from code: Dataverse tables and a form script](https://www.devladlog.com/articles/powerapps/2026-02-10-model-driven-apps-complete-guide-2026/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/pages/` | The three pages in Power Apps YAML: `RequestsBoard`, `QuickApprove` (reads the record from `Param("recordId")`), `BudgetPane` |
| `src/webresources/cpr_ppl37_commands.js` | The command script: `openQuickApprove` (a centered dialog with `Xrm.Navigation.navigateTo`) and `openBudgetPane` (one side pane with `Xrm.App.sidePanes`, created once and navigated every time) |
| `tests/js/commands.test.js` | Ten tests for the command script with a fake `Xrm`: Node's built-in test runner, no packages, no tenant |
| `src/tools/pagecheck.py` | The solution checker: reads `CanvasApps/*.meta.xml` of an unpacked solution and fails when a page the script opens is missing or isn't a custom page |
| `tests/python/` | Tests for the checker, with a small unpacked-solution fixture |

## Goal

Add canvas pages to a model-driven app as a full page, a dialog and a side pane, pass the record to them, publish them in the right order, and prove before deployment that the solution ships every page the script opens.

## Prerequisites

- A Power Platform environment with Dataverse, a solution, and the purchase request table of the build-along ([Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/)); a model-driven app on it.
- Node.js 18 or later for the script tests; Python 3.10 or later for the checker; the Power Platform CLI (`pac`) to unpack your solution.

## Tasks

1. In your solution, create a model-driven app, then **Add page > Custom page** and build the requests board: containers and a gallery, with `Navigate(ThisItem)`, `Navigate(Defaults('Purchase requests'))` and `Navigate('Purchase requests (Views)'.Overdue)`. Save and publish the page, then publish the app, and test in the running app (`Navigate` does nothing in Studio).
2. Create the *Quick approve* page. In `App.OnStart`, read the record: `LookUp('Purchase requests', 'Purchase request' = GUID(Param("recordId")))`, with a fallback when `recordId` is blank.
3. Add the command script as a web resource, then copy the logical **Name** of each page from the solution (the platform adds a random suffix) into the `PAGES` block of the script.
4. In the command designer, add two commands on the main form that run JavaScript with the parameter `PrimaryControl`: *Quick approve* calls `Cpr.Ppl37.openQuickApprove`, *Budget* calls `Cpr.Ppl37.openBudgetPane`. Publish the app and test both.
5. **The gotcha.** Change a label on *Quick approve*, then save and publish the page only, and open the dialog in the app: it still shows the old version. Publish the model-driven app as well, and check again. The order is fixed: publish the page, then publish every app that uses it.
6. Test the script offline: `node --test tests/js/commands.test.js`.
7. Export the solution, unpack it with `pac solution unpack`, then run `python src/tools/pagecheck.py check <unpacked folder> src/webresources/cpr_ppl37_commands.js`.
8. Run the checker's tests: `pip install -r requirements-test.txt` and `python -m pytest -q tests/python`.

## Checks

- The board is the first item of the navigation and opens forms, a new record and a view.
- *Quick approve* opens as a centered dialog for the record on the form, and the form refreshes after it closes; a new, unsaved record is refused with an error.
- *Budget* opens in one side pane that follows the record, instead of a new pane each time.
- `pagecheck.py check` prints `0 problems`; the ten JavaScript tests pass.

## Microsoft Learn pages used

- [Custom pages overview](https://learn.microsoft.com/power-apps/maker/model-driven-apps/model-app-page-overview)
- [Add a custom page to a model-driven app](https://learn.microsoft.com/power-apps/maker/model-driven-apps/add-page-to-model-app)
- [Design a custom page](https://learn.microsoft.com/power-apps/maker/model-driven-apps/design-page-for-model-app)
- [Power Fx in custom pages](https://learn.microsoft.com/power-apps/maker/model-driven-apps/page-powerfx-in-model-app)
- [Custom page known issues](https://learn.microsoft.com/power-apps/maker/model-driven-apps/model-app-page-issues)
- [Use custom pages as dialogs from commands](https://learn.microsoft.com/power-apps/maker/model-driven-apps/commanding-designer-use-custom-pages-as-dialogs)
- [Use the command designer](https://learn.microsoft.com/power-apps/maker/model-driven-apps/use-command-designer)
- [Navigate to a custom page with the client API](https://learn.microsoft.com/power-apps/developer/model-driven-apps/clientapi/navigate-to-custom-page-examples)
- [Xrm.Navigation.navigateTo](https://learn.microsoft.com/power-apps/developer/model-driven-apps/clientapi/reference/xrm-navigation/navigateto)
- [Create side panes](https://learn.microsoft.com/power-apps/developer/model-driven-apps/clientapi/create-app-side-panes)
- [Pass data from a page as a parameter to ribbon actions](https://learn.microsoft.com/power-apps/developer/model-driven-apps/pass-data-page-parameter-ribbon-actions)
- [canvasapp table reference](https://learn.microsoft.com/power-apps/developer/data-platform/reference/entities/canvasapp)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
