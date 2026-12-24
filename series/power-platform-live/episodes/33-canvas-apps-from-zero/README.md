# Canvas Apps from Zero

Power Platform Live, episode 33. A canvas app built in one sitting: created inside a solution, connected to a Dataverse table, three screens, a searchable gallery, a display form and an edit form that saves itself, `Patch` with `Defaults` to duplicate an item, then save, publish and share. The gotcha: the edit form that comes up empty, and the fix of setting the form's mode on every way in.

- **Guide on devladlog.com:** [Canvas app fundamentals with tested Power Fx formulas](https://www.devladlog.com/articles/powerapps/2026-02-06-canvas-apps-fundamentals-complete-guide-2026/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/app/formulas.yaml` | Every control and formula of *PPL33 Catalog Desk*, screen by screen (BrowseScreen, DetailScreen, EditScreen), in the order they're built, with the first, incomplete versions that show the gotcha and the fix |
| `src/scripts/ppl33_lab.py` | The lab script: `check` (read only: active catalog items, your solution, the app, and the rows the episode created) and `teardown` (deletes only catalog items whose SKU starts with `PPL33-`); `--dry-run` for teardown |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client |
| `tests/python/` | Tests for the lab script against an in-memory fake Dataverse |

## Goal

Build a working canvas app on Dataverse from an empty canvas, understand when a form is the tool and when `Patch` is, and share the app with the right licence and data permissions.

## Prerequisites

- A Power Platform environment with Dataverse, the Environment Maker role, and a solution. Building a canvas app needs no licence; running an app on Dataverse needs premium rights.
- The **Catalog items** table of the Contoso Procure build-along ([Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/)): Name, SKU (alternate key), Category, Unit price, Unit, Active.
- Python 3.10 or later and the Azure CLI for the lab script.

## Tasks

1. Check the lab: set `DATAVERSE_URL`, `DATAVERSE_ACCESS_TOKEN` and `LAB_SOLUTION` (the unique name of your solution), then `python src/scripts/ppl33_lab.py check`.
2. In your solution, create a new canvas app in **tablet** format, *PPL33 Catalog Desk*, and add the *Catalog items* table as data.
3. Create three screens (BrowseScreen, DetailScreen, EditScreen) and the global variable `selItem`, as in `src/app/formulas.yaml`.
4. On BrowseScreen, add the vertical gallery `galItems` with `Sort(Search(Filter('Catalog items', Active = true), txtSearch.Text, Name, SKU), Name)` and `Set(selItem, ThisItem); Navigate(DetailScreen)` on select.
5. On DetailScreen, add a display form for `selItem`; on EditScreen, an edit form whose `OnSuccess` keeps the saved record and goes back.
6. **The gotcha.** Wire *New* and *Edit* the first way in `formulas.yaml` (`Navigate(EditScreen)` only) and try both: the edit form comes up empty or in the wrong mode. Then apply the fix: `NewForm`/`EditForm` before `Navigate`, and `ResetForm` before `Back` on cancel.
7. Create an item with SKU `PPL33-0001`, edit it, then duplicate it with `Patch('Catalog items', Defaults('Catalog items'), {...})` and keep the record `Patch` returns.
8. Save with a version note, publish, and share the app with a colleague, together with a security role that lets them read and write the table.
9. Clean up: `python src/scripts/ppl33_lab.py teardown --dry-run`, then without `--dry-run`. It never touches the seeded items.
10. Run the tests: `pip install -r requirements-test.txt` and `python -m pytest -q tests/python`.

## Checks

- Searching by part of a name or a SKU filters the gallery, and inactive items never show.
- *New* always opens an empty form and *Edit* always opens the selected item; *Cancel* discards the changes.
- The duplicate exists as a new row with its own SKU; `check` lists both `PPL33-` rows before teardown and none after.

## Microsoft Learn pages used

- [Get started with canvas apps](https://learn.microsoft.com/power-apps/maker/canvas-apps/getting-started) · [create a blank app](https://learn.microsoft.com/power-apps/maker/canvas-apps/create-blank-app) · [create an app in a solution](https://learn.microsoft.com/power-apps/maker/canvas-apps/add-app-solution) · [create an app from Dataverse](https://learn.microsoft.com/power-apps/maker/canvas-apps/data-platform-create-app-scratch)
- [Connections list](https://learn.microsoft.com/power-apps/maker/canvas-apps/connections-list) · [working with data sources](https://learn.microsoft.com/power-apps/maker/canvas-apps/working-with-data-sources) · [add a gallery](https://learn.microsoft.com/power-apps/maker/canvas-apps/add-gallery)
- [Modern text input](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/modern-controls/modern-control-text-input) · [modern control updates](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/modern-controls/modern-control-updates)
- [Working with forms](https://learn.microsoft.com/power-apps/maker/canvas-apps/working-with-forms) · [form functions](https://learn.microsoft.com/power-platform/power-fx/reference/function-form) · [Patch](https://learn.microsoft.com/power-platform/power-fx/reference/function-patch) · [web service error codes](https://learn.microsoft.com/power-apps/developer/data-platform/reference/web-service-error-codes)
- [Save and publish](https://learn.microsoft.com/power-apps/maker/canvas-apps/save-publish-app) · [share an app](https://learn.microsoft.com/power-apps/maker/canvas-apps/share-app) · [licence designation](https://learn.microsoft.com/power-apps/maker/canvas-apps/license-designation) · [licensing FAQ](https://learn.microsoft.com/power-platform/admin/powerapps-licensing-faq)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
