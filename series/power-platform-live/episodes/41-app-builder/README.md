# After App Builder: Copilot Cowork and Your Lists

Power Platform Live, episode 41. App Builder retires on 31 December 2026, on the same dates as Power Apps Vibe. Its data lives in SharePoint lists, and the lists survive the app. This episode covers the two ways out: migrate the app into Copilot Cowork, or download the `.zip` and rebuild in Cowork or Copilot Studio. It also covers what Cowork needs and costs, and why a share link isn't a permission. It then takes the path that needs no Copilot licence and no credits: a canvas app generated from the list. The episode explains the Cowork build but does not show it. It shows the canvas app, and a migration prompt written and checked offline.

- **Guides on devladlog.com:** [Canvas app fundamentals with tested Power Fx formulas](https://www.devladlog.com/articles/powerapps/2026-02-06-canvas-apps-fundamentals-complete-guide-2026/) · [Dataverse vs SharePoint lists, side by side](https://www.devladlog.com/articles/powerapps/2026-11-20-dataverse-vs-sharepoint-lists-for-power-apps/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/seed/ppl41-demo-signups.csv` | 8 fictional demo sign-ups: Title, Presenter, Team, Session date, Slot, Status and Notes |
| `src/migration/demo-signups.json` | The small spec that the checker from episode 36 turns into a Cowork migration prompt |
| `src/prompts/cowork-describe.txt`, `cowork-refine.txt` | Cowork prompts for a new app on the list: the description (`/app` first) and one refinement |
| `src/cli/cmr-cli-steps.ps1` | The developer path with the runtime's `ms` CLI, from Learn's quickstart. Not run in the episode |
| `tests/` | pytest tests of the spec and the prompts. They load `../36-vibe-apps/src/tools/migrate_check.py`, so keep both episode folders in the same checkout of this repository |

## Goal

Keep an App Builder app's data and replace the app before 31 December. Build a canvas app from its list without a Copilot licence. Write and check a migration prompt for Cowork. Know what Cowork needs before anyone uses it.

## Prerequisites

- A SharePoint site where you can create a list, and Power Apps. The Power Apps rights included with Microsoft 365 are enough for a canvas app that only uses standard connectors such as SharePoint.
- Python 3.10 or later, and this repository checked out with both `36-vibe-apps` and `41-app-builder`.
- Only for the optional Cowork path (step 6): a Microsoft 365 Copilot licence, access to Cowork, and usage-based billing for Copilot Credits, because building uses credits. To run a Cowork app, each user needs Power Apps Premium or a runtime spending policy. A Copilot licence on its own doesn't cover running it.

## Tasks

1. In Microsoft Lists, on your site, select **+ New list > From CSV** and upload `src/seed/ppl41-demo-signups.csv`. Name the list **PPL41 Demo sign-ups**. Set these column types: Session date is a Date; Slot is a Choice (09:30, 10:00, 10:30); Status is a Choice (Open, Booked, Cancelled). Leave Presenter and Team as text. The list has 8 items.
2. In make.powerapps.com, select **Start with data > SharePoint**, then your site and the **PPL41 Demo sign-ups** list, then **Create app**. Preview the generated app: switch between grid and list, and filter on Status. Generated filters and counts are subject to delegation, so check them against a big list before you rely on them.
3. Before you share the app, check that it writes to the list. Create a test record, save it, and confirm it in the list. Edit it and confirm the change. Then try a required field and a failed save. A notification alone doesn't prove the data was written. Save the app and publish it.
4. Write the migration prompt from the spec. In `src/migration/demo-signups.json`, change the site path in `site_url` to your site. Put your SharePoint host in an environment variable, so the prompt gets the real address and nothing prints it:
   ```
   $env:SHAREPOINT_HOST = '<your-tenant>.sharepoint.com'
   python ../36-vibe-apps/src/tools/migrate_check.py build src/migration/demo-signups.json --site-host-env SHAREPOINT_HOST
   ```
   With `--prompt-only` it prints only the prompt, for example to pipe it to `Set-Clipboard`.
5. Check a careless prompt: `python ../36-vibe-apps/src/tools/migrate_check.py prompt tests/fixtures/prompts/bad-cowork.txt --target cowork --source app-builder`.
6. Optional, with Cowork. In Microsoft 365 Copilot, open Cowork and type `/app` followed by the prompt. For a migration, use the prompt from step 4 with the downloaded `.zip` attached. For a new app on the list, use `src/prompts/cowork-describe.txt` (replace the host with yours) and refine with `cowork-refine.txt`. Publish, then share the link only with the people who should use the app, and give them access to the list. A link isn't a permission. In the episode this part is explained, not built.
7. Read `src/cli/cmr-cli-steps.ps1`, the developer path with the `ms` CLI. App creation with the CLI stays off until an admin turns it on.
8. Run the tests: `pip install -r requirements-test.txt`, then `python -m pytest -q tests/python`.
9. Clean up. Delete the canvas app, and its SharePoint connection if you created it for this. Then delete the list.

## Checks

- The generated canvas app shows the 8 items, and a record you create in the app appears in the list.
- `build` prints a prompt that starts with `/app I'm migrating my app, Demo Sign-ups, from App Builder.` and reports `0 FAIL, 0 WARN`.
- The careless prompt reports `6 FAIL, 3 WARN`. Among them: no `/app` prefix, *inspired by* (a request for a new design), a default environment, and a placeholder left in.
- The tests report `3 passed`.

## Microsoft Learn pages used

- App Builder: [migration](https://learn.microsoft.com/copilot/manage/app-builder-migration) · [FAQ](https://learn.microsoft.com/copilot/manage/faq-app-builder)
- Copilot Cowork: [build apps](https://learn.microsoft.com/copilot/cowork/cowork-build-apps)
- Copilot Managed Runtime: [overview](https://learn.microsoft.com/copilot/managed-runtime/overview) · [admin overview](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/) · [governance](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/governance) · [licensing and credits](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/licensing-credits) · [licensing FAQ](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/licensing-faq) · [CLI quickstart](https://learn.microsoft.com/copilot/managed-runtime/developer/apps/quickstart-managed-apps-cli) · [developer inner loop](https://learn.microsoft.com/copilot/managed-runtime/developer/apps/dev-inner-loop)
- Power Platform admin: [personal environments](https://learn.microsoft.com/power-platform/admin/personal-environments-overview) · [default environment routing for the runtime](https://learn.microsoft.com/power-platform/admin/default-environment-routing-copilot-managed-runtime)
- Power Apps: [create a canvas app from a SharePoint list](https://learn.microsoft.com/power-apps/maker/canvas-apps/app-from-sharepoint) · [Vibe migration](https://learn.microsoft.com/power-apps/vibe/migrate-apps)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
