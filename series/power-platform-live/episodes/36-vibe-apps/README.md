# After Vibe: Apps in Copilot Studio

Power Platform Live, episode 36. Power Apps Vibe retires on 31 December 2026. This episode covers the three ways out: one-click migration, manual migration from the downloaded source, and conversion to a code app. It also covers Copilot Managed Runtime, how building and running its apps are billed, and what the first app permanently changes in a tenant. The episode explains how an app is built from a description in Copilot Studio but does not build one, and it shows an offline checker for a Vibe source and a migration prompt.

- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/tools/migrate_check.py` | The offline checker (standard library only). `source` checks a downloaded source folder or `.zip`, `prompt` checks a migration prompt, and `build` writes a migration prompt from a small spec and then checks it. It never connects anywhere and never prints an environment id. Exit code 1 if anything FAILs |
| `src/prompts/migrate-site-inspection.txt` | A migration prompt that passes the checker: it says it's your app, names the existing tables by logical name in one environment, rules out new tables and sample data, and asks for a faithful rebuild from the attached `.zip` |
| `src/prompts/01-describe.txt`, `01-answers.txt`, `02-connect-dataverse.txt`, `03-refine.txt` | Prompts for building a new purchase request app in Copilot Studio: the description, answers to the agent's usual follow-up questions, connecting a real Dataverse table, and one refinement |
| `src/admin/app-creation-settings.ps1` | The two tenant settings (Power Platform CLI) that turn app creation in Copilot Studio off, or limit it to security groups. Not run in the episode |
| `tests/` | pytest tests for the checker, with fictional fixtures: a clean source, a messy source and a careless prompt |

## Goal

Know where a Vibe app can go before 31 December and what each path needs. Check a downloaded source and a migration prompt before you migrate. Know what building an app on Copilot Managed Runtime costs, and what it changes in a tenant, before anyone builds the first one.

## Prerequisites

- Python 3.10 or later. The tests also need pytest.
- If you have a Vibe app, its source. December is the last month you can download or migrate it; after 31 December 2026 the apps can't be opened.
- Only for the optional build in step 6: access to Copilot Studio, Copilot Credits for the environment you build in, and a tenant admin who has agreed to what the first app sets up (step 5).

## Tasks

1. Read the Vibe migration page on Learn. Note the dates and the two migration paths. One-click migration starts in Vibe and creates the new app in Copilot Studio. Manual migration starts from the downloaded source and a prompt. Converting to a code app is the third way out.
2. If you have a Vibe app, download its source now, even if you plan the one-click migration.
3. Check sources:
   ```
   python src/tools/migrate_check.py source tests/fixtures/vibe-source-good
   python src/tools/migrate_check.py source tests/fixtures/vibe-source-bad
   ```
   Then check your own source folder or `.zip`. Remove anything the checker reports as `node_modules/` or `dist/` before you zip it again.
4. Check prompts:
   ```
   python src/tools/migrate_check.py prompt src/prompts/migrate-site-inspection.txt
   python src/tools/migrate_check.py prompt tests/fixtures/prompts/bad-migration.txt
   ```
   Then write your own migration prompt, with your app's name, tables and environment id, and check it until it reports no FAIL. `build` can write a first version from a small JSON spec; see the docstring at the top of `migrate_check.py`.
5. Before anyone builds the first app on Copilot Managed Runtime in your tenant, read what it sets up. It creates a default environment group that Microsoft manages, and turns on routing that gives each maker a personal environment. The routing rule can't be deleted. Make this decision on purpose.
6. Optional, in your own tenant, only after step 5. In Copilot Studio, select the App tile and paste `src/prompts/01-describe.txt`. Answer the agent's follow-up questions from `01-answers.txt`. Connect a real table with `02-connect-dataverse.txt`: replace `<environment ID>`, and keep the logical names only if you built the Contoso Procure purchase request table (Power Platform Build, parts 1A and 1B). Otherwise use your own table's names. Then refine with `03-refine.txt`. Building uses Copilot Credits. In the episode this part is explained, not built.
7. Read `src/admin/app-creation-settings.ps1`. Both settings are tenant-wide, so run one only if you are the tenant admin and mean it.
8. Run the tests: `pip install -r requirements-test.txt`, then `python -m pytest -q tests/python`.

## Checks

- The clean fixture reports `0 FAIL, 0 WARN` and one INFO: database references are present, so keep a copy if you convert to a code app.
- The messy fixture reports `1 FAIL, 3 WARN`: a default environment, `node_modules/` and `dist/` left in, and images on the Vibe CDN hosts.
- `migrate-site-inspection.txt` reports `0 FAIL, 0 WARN`, and the careless prompt reports `5 FAIL, 2 WARN`.
- Your own prompt reports no FAIL.
- If you build the app (step 6), Data and Connections shows the connected table before you share it, not sample data. A refresh proves nothing: sample data can reset when the app reloads.
- The tests report `11 passed`.

## What it costs

- Building, previewing and testing an app in Copilot Studio uses Copilot Credits, billed to the environment the app is built in. No Microsoft 365 Copilot licence is needed for that.
- Running an app is billed per person. A user with Power Apps Premium runs it at no credit cost. Otherwise an admin adds them to a runtime spending policy, at 0.1 credit per API call.
- The Power Apps rights included with Microsoft 365 don't run apps on Copilot Managed Runtime.

## Microsoft Learn pages used

- Vibe: [migrate apps](https://learn.microsoft.com/power-apps/vibe/migrate-apps) · [overview](https://learn.microsoft.com/power-apps/vibe/overview) · [convert to a code app](https://learn.microsoft.com/power-apps/vibe/convert-vibe-to-code)
- Apps in Copilot Studio: [overview](https://learn.microsoft.com/microsoft-copilot-studio/apps-experience/apps-overview) · [get started](https://learn.microsoft.com/microsoft-copilot-studio/apps-experience/get-started) · [create an app](https://learn.microsoft.com/microsoft-copilot-studio/apps-experience/create-app) · [data and connections](https://learn.microsoft.com/microsoft-copilot-studio/apps-experience/data-and-connections) · [publish and share](https://learn.microsoft.com/microsoft-copilot-studio/apps-experience/publish-share-app) · [FAQ](https://learn.microsoft.com/microsoft-copilot-studio/faq-apps) · [geographic data residency](https://learn.microsoft.com/microsoft-copilot-studio/geo-data-residency-build-apps)
- Copilot Managed Runtime: [overview](https://learn.microsoft.com/copilot/managed-runtime/overview) · [admin overview](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/) · [governance](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/governance) · [licensing and credits](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/licensing-credits) · [licensing FAQ](https://learn.microsoft.com/copilot/managed-runtime/admin/apps/licensing-faq)
- Power Platform admin: [default environment routing for the runtime](https://learn.microsoft.com/power-platform/admin/default-environment-routing-copilot-managed-runtime) · [personal environments](https://learn.microsoft.com/power-platform/admin/personal-environments-overview) · [Copilot Studio credits and capacity](https://learn.microsoft.com/power-platform/admin/manage-copilot-studio-copilot-credits-capacity) · [Copilot usage](https://learn.microsoft.com/power-platform/admin/manage-usage-microsoft-copilot-harness) · [pay-as-you-go](https://learn.microsoft.com/power-platform/admin/pay-as-you-go-set-up) · [important changes](https://learn.microsoft.com/power-platform/important-changes-coming#deprecation-of-unmanaged-developer-environments-and-the-power-apps-developer-plan)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
