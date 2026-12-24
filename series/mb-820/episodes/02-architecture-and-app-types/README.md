# Business Central Architecture and App Types

MB-820 Exam Prep, episode 2. It covers *Design Business Central solutions* (5–10%), skills S1 to S6:

- extend the core solution;
- plan the update lifecycle of your customizations;
- online versus on-premises;
- base versus system application;
- connect, add-on, library and dependency apps;
- validating an app for Microsoft Marketplace.

The episode ends by running AppSourceCop on a first sketch of the series app. The gotcha: a per-tenant extension can't simply move to Marketplace.

- **Series plan and episode map:** [MB-820 Exam Prep](../../)
- **Workspace builder:** [MB-820 lab](../../lab/)
- **Previous episode:** [MB-820 explained](../01-exam-explained/)

## Goal

Read the application layers in a real sandbox, explain *extend, don't modify*, plan for the twice-yearly update cycle, name the app types, and read AppSourceCop's findings on the sketch. Then decide what that means for a per-tenant extension.

## Prerequisites

- A Business Central online trial with a sandbox environment. The series names its sandbox `MB820-DEV`. Creating environments is an admin job; Learn recommends the *Dynamics 365 Business Central administrator* role as the least-privileged one for it.
- Visual Studio Code with the AL Language extension.
- [`src/al/ContosoEquipmentRental`](src/al/ContosoEquipmentRental/): the first sketch, with a table, a list page, `app.json`, `AppSourceCop.json` (affix `CER`, country US) and `.vscode` settings that switch AppSourceCop on.

## Decision tables

### The layers, from the bottom

| Layer | What it is |
|---|---|
| Platform | The server and its built-in types, which your code sees as the *System* symbols |
| System Application | ERP-agnostic modules, such as e-mail and translations |
| Business Foundation | Shared ERP logic, such as number series (since version 24) |
| Base Application | The business logic, on top of both |
| Application | The app on top that depends on all three. `app.json`'s `application` property names its minimum version |
| Your apps | Extensions next to Microsoft's, never changes inside them |

### App types

| Type | What it is |
|---|---|
| Add-on | Extends Business Central's experience and functionality, and can need substantial AL code |
| Connect | A point-to-point link with the logic outside Business Central (a *Contact me* listing) |
| Library | Common code that other apps depend on; it can ship without its own offer |
| Dependency | Any app that another app requires |

If an app can't integrate through the API or needs substantial AL code, submit it as an add-on. Don't switch an offer from add-on to connect.

### What AppSourceCop said about the sketch

| Rule | Finding |
|---|---|
| AS0051, AS0052 | Privacy statement, EULA, help, logo and URL must be real |
| AS0084 | 50000 to 99999 is the range for per-tenant extensions; a Marketplace app uses its partner's range |
| AS0015 | The TranslationFile feature is required |
| AS0011, AS0062, AS0016 | Every object needs an affix, every page field an ApplicationArea, every field a data classification |
| AS0092 (warning) | No Application Insights resource in `app.json` (episode 12) |
| AS0103 (warning) | A table without a matching permission set |

## Tasks

### The sandbox

1. In the Business Central admin center, open your trial's environments: production and a sandbox. The country decides the localization, the demo company and the Azure region. Learn's pages are [sandbox environments](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-sandbox-overview) and [online versus container sandboxes](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-running-container-development).
2. In the web client, open **Extension Management** and search for *application*. Find the four core apps: System Application, Business Foundation, Base Application and Application. They share one version. Clear the search to see the dozens of other Microsoft apps, which depend on the country. Learn's pages are the [application layers](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-system-application-overview) and the [extensibility overview](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-extensibility-overview), which points to the public BCApps repository.
3. Open the Base Application's details. Then go to **Help & Support > Troubleshooting** and note the application version and the platform version. They aren't the same number.

### Architecture

4. Read [the Application app file](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-application-app-file) and the [blueprint](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-blueprint). Say what `application`, `platform` and `dependencies` mean in `app.json`.
5. Read [features not implemented on-premises](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/features-not-implemented-on-premises). Copilot and entitlements ([entitlement object](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-entitlement-object)) are online only.
6. Read [deploying a per-tenant extension](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-deploy-tenant-customization):
   - Learn recommends the admin center and its API.
   - The upload on Extension Management and the automation API upload endpoint are deprecated, with removal planned in 2027 release wave 1.
   - An app ID and version that were already uploaded can't be uploaded again, so raise the version every time.
7. **The update lifecycle.** Read [update cycles](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/update-rollout-timeline) and the [cumulative update page](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/upgrade/upgrading-cumulative-update-v29):
   - there are two major versions a year;
   - the update period lasts five calendar months, and failed scheduled attempts move seven days later;
   - the grace period is one month, then comes enforcement;
   - there's no restore to a version in its grace or enforced period after a later update succeeded.

   Then read [maintaining apps](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/app-maintain) and [obsolete objects](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-obsolete-objects): `ObsoleteState` Pending first, then Removed.
8. Read the [app types](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/readiness/readiness-checklist-e-industries-categories-apptype) and the [dependencies and libraries FAQ](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/app-faq-dependencies-libraries), then fill in the app types table from memory.

### AppSourceCop on the sketch

9. Build the workspace with `pwsh -File series/mb-820/lab/Build-Mb820Workspace.ps1 -UpTo 2 -Target ./mb820-ws`, or copy `src/al`.
   1. Give the app its own `id` (`New-Guid`): the repository holds the all-zero placeholder.
   2. Set `environmentName` in `.vscode/launch.json` to your sandbox.
   3. Download the symbols.
10. Let the AL Language extension compile. With AppSourceCop on, the Problems panel fills up: the video's compile showed 16 errors and 2 warnings. Group them with the table above.
11. Read the [technical validation checklist](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-checklist-submission) and the [offer checklist](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-checklist-submission-offer). `Run-AlValidation` and `Run-AlCops` from BcContainerHelper need Docker with Windows containers, so the video explains them without running them. `Run-AlValidation` can't check that your affixes are registered.

## Checks

- You can draw the layer stack and say which app `application` in `app.json` refers to.
- You can name two online-only features and the recommended way to deploy a per-tenant extension.
- You can give the update period, the grace period, and what happens to an incompatible app that blocks a critical security update (it might be uninstalled within 14 days).
- You can say why a per-tenant extension can't just move to Marketplace:
  - its object IDs are in the 50000–99999 range;
  - a per-tenant extension and a Marketplace app can't share an app ID;
  - affixes must be registered for the publisher.
- The series takes these decisions forward from the AppSourceCop findings: the main app stays a per-tenant extension with the affix CER, and episode 3 switches to PerTenantExtensionCop, CodeCop and UICop.

## Microsoft Learn pages used

All the pages linked in the tasks, plus the learning path [design Business Central solutions](https://learn.microsoft.com/training/paths/design-business-central-solutions/). Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
