# AL Dev Environment: VS Code, app.json, Workspaces

MB-820 Exam Prep, episode 3. This is the first objective of *install, develop and deploy* (10–15% of the exam), with five skills: install and configure the development environment (S7), manage the configuration files for an AL extension (S8), manage AL extensions within a workspace (S9), manage namespaces and cross-app dependencies (S10), and enable code analysis (S11). The Contoso Equipment Rental solution gets a proper home: three projects in one workspace (a library, the main app and a test app), connected to your online sandbox. The code analyzers meet the first draft, and all three apps get published.

- **Series plan, episode list and coverage table:** [MB-820 Exam Prep](../../)
- **Lab scripts (workspace builder and app ids):** [`lab/`](../../lab/)
- **Learn path:** [install, develop, and deploy for Business Central](https://learn.microsoft.com/training/paths/install-develop-deploy-business-central/)

## What is here

| Path | What |
|---|---|
| `src/al/` | The workspace at the end of the episode, as a delta on episode 2: `ContosoRental.code-workspace`, the shared ruleset `contoso.ruleset.json`, and the projects `ContosoRentalLibrary`, `ContosoEquipmentRental` and `ContosoEquipmentRentalTests`, each with `app.json` and `.vscode`. `_remove.txt` lists episode 2's first sketch, which this episode replaces |
| `src/variants/before-fix/` | The main app before the code-analysis fix: the first draft's file names and no permission set, with its own `_remove.txt` |

Every `id` in the `app.json` files is the all-zero placeholder. `Set-ContosoAppIds.ps1` in the lab gives each app its own id and sets the same ids in the references (task 6).

## Goal

Set up Visual Studio Code for AL against a cloud sandbox, and read every configuration file of an AL project: `app.json`, `launch.json`, the settings and a ruleset, and a `.code-workspace`. Organize three apps with namespaces and one-way dependencies, let the analyzers find what the first draft got wrong, fix it, and publish in dependency order.

## Prerequisites

- The Business Central online trial and its sandbox from [episode 2](../02-architecture-and-app-types/). The series names the sandbox `MB820-DEV`.
- Visual Studio Code, the AL Language extension for Microsoft Dynamics 365 Business Central, and the .NET Install Tool extension.
- PowerShell 7 or Windows PowerShell 5.1, for the lab scripts.
- Optional, for task 16: the .NET SDK and the AL Development Tools (`dotnet tool install --global Microsoft.Dynamics.BusinessCentral.Development.Tools`).

## Tasks

### Install and configure (S7)

1. **Three things, according to Learn.** A Business Central environment (your sandbox), Visual Studio Code, and the AL Language extension. Since 2026 release wave 2, the AL Language extension uses the .NET Install Tool for Visual Studio Code to get its .NET 10 runtime. If your company restricts extensions through a private marketplace, make the .NET Install Tool available there too. If that download fails, the extension tries a compatible ASP.NET Core runtime from the system's `dotnet` command.
2. **The extension's settings.** In the extensions view, open the AL Language extension's settings (the gear icon) and find the ones this series uses:
   - `al.enableCodeAnalysis` switches the analyzers on, and `al.codeAnalyzers` chooses which ones run.
   - `al.ruleSetPath` points to a ruleset file that changes their severities; you commit that file with the code.
   - `al.packageCachePath` says where downloaded symbol files are kept (`.alpackages` by default).
   - `al.incrementalBuild` makes builds faster in workspaces with project references. Learn's warning: with incremental build on, translations are ignored even when the `TranslationFile` feature is on. That's why the series' workspace sets it to `false`.
3. **Where settings live.** User settings apply to every project on your machine and stay there. Workspace settings live in the `.code-workspace` file and apply to all its projects. Project settings live in a project's `.vscode` folder and win over the others; Learn names `al.packageCachePath` and `al.enableCodeAnalysis` as settings each AL project can have its own value for. Commit the workspace and project settings with the code, so the analyzers and rulesets are the same for everyone; keep personal preferences, like themes, in user settings.
4. **AL: Go!** Read what it does: it creates a project folder with `app.json`, a hello-world sample and the launch configuration. It asks for the target runtime and where you'll publish (a Microsoft cloud sandbox, or your own server). You don't have a `launch.json` until you run *AL: Go!*. The series' three projects started that way, then the sample was replaced with real objects.

### The workspace and its files (S8, S9)

5. **Build the workspace.** From the repository root, run:

   ```
   pwsh -File series/mb-820/lab/Build-Mb820Workspace.ps1 -UpTo 3 -Target ./mb820-ws
   ```

   It copies episode 2's delta and then this episode's, removing the first sketch. Open `mb820-ws/ContosoRental.code-workspace` in Visual Studio Code: a multi-root workspace with three roots, each with its own `app.json`. The file is small: an array of folders with relative paths, so it works on any machine, and a settings block that turns on code analysis and keeps incremental build off. The order of the folders doesn't matter: the build order comes from the dependencies in each `app.json`. After you change an `app.json` or the settings, run **Reload Window** so the workspace picks it up.
6. **Give the apps their ids.** Run:

   ```
   pwsh -File series/mb-820/lab/Set-ContosoAppIds.ps1 -Workspace ./mb820-ws
   ```

   Each app gets its own GUID, and the same ids go into `dependencies` and `internalsVisibleTo`. The ids are kept in `mb820-ws.app-ids.json`, next to the folder, so every later run (for later episodes) reuses them and your sandbox keeps seeing the same apps.
7. **launch.json for a cloud sandbox.** Open `ContosoEquipmentRental/.vscode/launch.json` and set `environmentName` to your sandbox, in all three projects. Learn's table for a cloud sandbox is short:
   - `environmentType` is `Sandbox`, and it has to be: publishing to a cloud production environment through this configuration isn't supported.
   - `environmentName` is your sandbox's name; leave it out and the extension looks for an environment called *sandbox*.
   - There's no server address and no port, because Microsoft runs the service.
   - `schemaUpdateMode` is `Synchronize`, the default, which keeps data between publishes (episode 4 covers what happens when it can't).
   - `startupObjectId` 50120 is the equipment list, which the web client opens after publishing when the browser is launched; `launchBrowser` is `false`.

   There's no password and no tenant in the file: the extension uses Visual Studio Code's built-in authentication for Microsoft Entra connections by default, signs you in to your own tenant and caches the token.
8. **Why three projects.** The library holds code to reuse and version on its own, such as the pricing methods. The main app is what the customer runs. The tests live in their own app, because test code doesn't belong in production, and a separate test app can still reach the main app's internals through `internalsVisibleTo`. Dependencies point one way only: tests to the main app, the main app to the library, never back.
9. **Publish the library first.** With a file of the library open, choose **Run** > **Run Without Debugging**. The extension sees that the project has no symbols yet and downloads them from the sandbox: the System symbols, the System Application, Business Foundation, the Base Application and the Application app. Then it compiles and publishes the library; the **AL** channel of the output panel shows the result.
10. **Look at the symbols.** The library now has an `.alpackages` folder of `.app` symbol packages, the definitions of Microsoft's objects that the compiler and IntelliSense use. Each file name holds the publisher, the app name and the version, which shows the build you compiled against. Symbols come from the server in the active launch configuration, so they always match the environment you publish to. Your own apps come down the same way once they're published, which is why the library goes first. When you add a dependency or the server gets a new version, download symbols again.
11. **app.json, field by field.** Open the main app's `app.json`: `id`, `name`, `publisher` and `version` are the identity that dependencies and Marketplace use. `platform` and `application` are the minimum versions. `idRanges` 50120 to 50169 stay apart from the library (50100–50119) and the tests (50170–50199), because object IDs must be unique across the apps in an environment. Under `dependencies` is the library, by id, name, publisher and minimum version. `internalsVisibleTo` names the test app. `resourceExposurePolicy`: Learn says all its options default to `false`; the *AL: Go!* template sets debugging, downloading source and including source in the symbol file to `true`. For a customer's per-tenant extension, that's a decision to make with the customer. `runtime` 18.0 maps to 2026 release wave 2, and `features` turns on the translation file.

### Namespaces and dependencies (S10)

12. **Namespaces.** Every file starts with a namespace: `Contoso.EquipmentRental` in the main app, `Contoso.EquipmentRental.Library` in the library. The table has a `using Contoso.EquipmentRental.Library;` directive, so its field can use `Enum "CER Pricing Method"` without the full name. Hover the enum: the tooltip shows it lives in the other app, resolved through the library's symbols. Learn's advice: start with the organization, then the product, then a logical area, and keep it stable, because renaming a namespace is a breaking change. Objects still carry the `CER` affix from episode 2, because names show up in many places that don't show namespaces.
13. **Cross-app dependency rules.** Learn calls a dependency on a project in your workspace a *project reference*: it's an `app.json` entry that matches another project's id, name, publisher and version. If you rename an app or change its publisher, update the dependencies too. `dependencyPublishingOption` in `launch.json` is `Default` (publish dependencies), `Ignore` (only the active project) or `Strict` (fail if installed apps depend on it). The command **AL: Publish full dependency tree for active project** works out the order for you.

### Code analysis (S11)

14. **The analyzers meet the first draft.** Look at `ContosoEquipmentRental/.vscode/settings.json`: code analysis on, three analyzers (`${CodeCop}`, `${UICop}`, `${PerTenantExtensionCop}`) and the ruleset one folder up. To see the first findings yourself, copy the files of `src/variants/before-fix/` (all but its `_remove.txt`) over your workspace, then delete the paths that `_remove.txt` lists. The **Problems** panel fills up:
    - **AA0215**: the file names don't follow the convention.
    - **PTE0004**, an *error*: table 50120 is missing a matching permission set. In episode 2 it was only a warning from AppSourceCop; for a per-tenant extension, it blocks the build.

    Then build the workspace again (task 5 with `-Clean`, then task 6) to get back to the fixed state.
15. **The fix.** The fixed state makes three changes. The files are renamed the way CodeCop asks: the object name without spaces, then the object type (`CEREquipment.Table.al`). A permission set, **CER ADMIN**, gives RIMD on the equipment table's data and X on the table and both pages, which clears the error. And `contoso.ruleset.json` changes one severity: **PTE0012**, the warning about `internalsVisibleTo`, becomes *Info*, with a justification. Learn's ruleset actions are *Error*, *Warning*, *Info*, *Hidden* and *None*, and a ruleset can include other rulesets. Every severity change in a team should carry a reason, written where the next developer will read it: access modifiers aren't a security boundary.
16. **Publish the main app and the tests, then compile from the command line.** With a file of the main app open, **Run Without Debugging**: the symbol download now includes your library, and the main app compiles against it. Then the tests, which depend on both. In the sandbox, open **Extension Management** and search for Contoso: three apps, publisher Contoso, version 1.0.0.0, installed. Publishing from Visual Studio Code puts them in the development scope: Learn says the sandbox removes them when the environment is updated, while their data stays. In the web client, search for *Equipment* and add **CER-0001**, a 4K projector with a daily rate of 45, the daily pricing method (from the library's enum) and a deposit of 10%. Optionally, compile the workspace with the AL command-line tool's workspace commands (Learn's AL tool page): it reads each manifest, builds the dependency graph and compiles the library first, then the main app and the tests, with the same compiler the editor uses.

## Checks

- The workspace has three projects, and each `app.json` has its own id; the main app's dependency and `internalsVisibleTo` ids match the library's and the test app's.
- The library publishes first, and its `.alpackages` holds Microsoft's symbols; the main app's holds the library's too.
- With the before-fix variant, the Problems panel shows AA0215 and the PTE0004 error; in the fixed state, only PTE0012 as information.
- Extension Management lists the three Contoso apps, and the equipment list shows CER-0001.
- Quick check:
  - Your per-tenant extension stops compiling after you add a table. Why? PTE0004: every table needs a matching permission set.
  - Which analyzers for a Marketplace app? CodeCop, UICop and AppSourceCop: enable either PerTenantExtensionCop or AppSourceCop for your deployment target, not both.
  - You added a dependency to `app.json`, and the compiler can't find its objects. What do you do? Download symbols again.

## Reference tables

### The configuration files of an AL project

| File | Holds |
|---|---|
| `app.json` | The app's identity (id, name, publisher, version), the platform and application it needs, dependencies, `internalsVisibleTo`, the resource exposure policy, the runtime and features |
| `.vscode/launch.json` | Where and how to publish and debug |
| `.vscode/settings.json` and a ruleset | Which analyzers run, and how loud they are |
| `.code-workspace` | The projects of a multi-root workspace, and workspace settings |

Episode 4 adds two more: a translation file in the `Translations` folder, and `rad.json` for rapid publishing.

### Which analyzers for which app

| Analyzer | For |
|---|---|
| CodeCop | The AL coding guidelines: every app |
| UICop | Rules for customizing the web client |
| PerTenantExtensionCop | Extensions built for one tenant |
| AppSourceCop | Apps published to Marketplace (enable this one or PerTenantExtensionCop, not both) |

In the series, the library runs CodeCop and PerTenantExtensionCop, and the tests only CodeCop, because UI rules don't apply to them.

## Microsoft Learn pages used

- [Install, develop, and deploy for Business Central](https://learn.microsoft.com/training/paths/install-develop-deploy-business-central/) (Learn path)
- Set up: [get started with AL](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-get-started) · [launch.json](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-json-launch-file) · [app.json](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-json-files) · [resource exposure policy](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-security-settings-and-ip-protection)
- Workspaces: [multi-root workspaces](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-multiroot-workspaces) · [project references](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-work-workspace-projects-references) · [the AL tool](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-al-tool)
- Code: [namespaces](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-namespaces-overview) · [access modifiers](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-using-access-modifiers) · [code analysis](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-using-code-analysis-tool) · [ruleset syntax](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-rule-set-syntax-for-code-analysis-tools) · [translation files](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-work-with-translation-files)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All code and data are fictional (Contoso).
