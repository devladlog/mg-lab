# Model-Driven Apps from Zero

Power Platform Live, episode 34. From an empty solution to a working model-driven app: two Dataverse tables (Facility, organization owned; Maintenance job, user or team owned), the app designer with groups and pages, forms, views sorted twice and filtered on the current user, three system charts and a dashboard, two business rules whose scope decides where they run, and the security role that lets people open the app.

- **Guides on devladlog.com:** [Model-driven apps from code: Dataverse tables and a form script](https://www.devladlog.com/articles/powerapps/2026-02-10-model-driven-apps-complete-guide-2026/) · [Power Platform Build 2A: a model-driven app, forms and views](https://www.devladlog.com/articles/powerapps/2026-11-29-power-platform-build-model-driven-forms-views/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/model/ppl34-model.yaml` | The design file: the app *Contoso Facilities Desk*, its navigation, both tables with their columns, the forms, views, charts, dashboard, business rules and the security role, written down before anything is clicked |
| `src/model/seed.json` | 5 fictional facilities and 30 maintenance jobs (due dates relative to the day you seed) |
| `src/scripts/ppl34_lab.py` | The lab script: `check`, `seed` (reads choice values and names from your table definitions, never hard-coded), `probe-rule` (sends an urgent job without a due date through the Web API), `access` (what a role grants on the two tables, and the app's roles), `teardown` (only the seeded rows); `--dry-run` where it applies |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client |
| `tests/` | Tests for the lab script against an in-memory fake Dataverse |

## Goal

Build a model-driven app in the order the platform needs (tables, app, forms, views, charts, rules, roles), prove that a business rule with entity scope runs on the server too, and give a user a role that actually opens the app.

## Prerequisites

- An environment with a Dataverse database, a Power Apps licence for makers and users, the System Customizer or Environment Maker role, and a solution to build in.
- Python 3.10 or later and the Azure CLI for the lab script.

## Tasks

1. Read `src/model/ppl34-model.yaml`. In your solution, create the **Facility** table (organization owned) and the **Maintenance job** table (user or team owned) with the columns listed there, including a lookup to Facility, Priority (Low, Normal, High, Urgent), Job status and Due date.
2. Set `DATAVERSE_URL`, `DATAVERSE_ACCESS_TOKEN` and `LAB_SOLUTION`, run `python src/scripts/ppl34_lab.py check`, then `seed --dry-run` and `seed`.
3. Create the model-driven app *Contoso Facilities Desk* in the solution. Add a **Work** group (the dashboard and Maintenance jobs) and a **Reference** group (Facilities).
4. Design the main form of a job, and the Facility form with its open jobs.
5. Create the views from the design file: open maintenance jobs, sorted by two columns, and the current user's urgent jobs.
6. Create three system charts on the job table and a standard dashboard, *Facilities overview*. In the app designer, tick the new charts if the app uses selected charts, then publish.
7. Create the two business rules from the design file and activate them; give the *urgent jobs need a due date* rule **Entity** scope, so it runs on the server as well as on forms.
8. Prove the scope: `python src/scripts/ppl34_lab.py probe-rule` sends an urgent job without a due date through the Web API and reports the server's message.
9. Create the security role *Facilities Technician* and run `python src/scripts/ppl34_lab.py access --role "Facilities Technician"`. Fix what's missing (for example read on the app module), share the app with the role, and run `access` again.
10. Clean up with `teardown --dry-run`, then `teardown`. Run the tests: `pip install -r requirements-test.txt` and `python -m pytest -q tests`.

## Checks

- `check` lists the solution, both tables, their choice options and the row counts after seeding.
- `probe-rule` reports *An urgent job needs a due date.* from the server: the rule runs outside the form too.
- `access` reports no missing read privilege, and a user with only that role can open the app.

## Microsoft Learn pages used

- [Model-driven app overview](https://learn.microsoft.com/power-apps/maker/model-driven-apps/model-driven-app-overview) · [build your first app](https://learn.microsoft.com/power-apps/maker/model-driven-apps/build-first-model-driven-app)
- [Create and edit tables](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-entities-portal) · [manage columns](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-manage-fields)
- [App navigation](https://learn.microsoft.com/power-apps/maker/model-driven-apps/app-navigation) · [add and edit app components](https://learn.microsoft.com/power-apps/maker/model-driven-apps/add-edit-app-components) · [designers](https://learn.microsoft.com/power-apps/maker/model-driven-apps/model-driven-designers)
- [Create or edit a view](https://learn.microsoft.com/power-apps/maker/model-driven-apps/create-or-edit-model-driven-app-view) · [sorting](https://learn.microsoft.com/power-apps/maker/model-driven-apps/configure-sorting) · [columns](https://learn.microsoft.com/power-apps/maker/model-driven-apps/choose-and-configure-columns)
- [System charts](https://learn.microsoft.com/power-apps/maker/model-driven-apps/create-edit-system-chart) · [dashboards](https://learn.microsoft.com/power-apps/maker/model-driven-apps/create-edit-dashboards) · [interactive dashboards](https://learn.microsoft.com/power-apps/maker/model-driven-apps/configure-interactive-experience-dashboards)
- [Create a business rule](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-create-business-rule) · [business rules on forms](https://learn.microsoft.com/power-apps/maker/model-driven-apps/create-business-rules-recommendations-apply-logic-form) · [visibility options](https://learn.microsoft.com/power-apps/maker/model-driven-apps/visibility-options-legacy)
- [Share a model-driven app](https://learn.microsoft.com/power-apps/maker/model-driven-apps/share-model-driven-app) · [app visibility privileges](https://learn.microsoft.com/power-apps/maker/model-driven-apps/app-visibility-privileges) · [create or edit a security role](https://learn.microsoft.com/power-platform/admin/create-edit-security-role) · [configure database security](https://learn.microsoft.com/power-platform/admin/database-security-configure) · [assign security roles](https://learn.microsoft.com/power-platform/admin/assign-security-roles)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
