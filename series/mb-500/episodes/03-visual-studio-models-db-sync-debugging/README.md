# Visual Studio for X++: Models, DB Sync, Debugging

MB-500 Exam Prep, episode 3 of 17. This is the first half of skill group 2, *Apply developer tools*: customizing finance and operations apps with Visual Studio. It covers:

- the two tiers of the unified developer experience;
- the metadata setup;
- extension models and their packages;
- Application Explorer and metadata search;
- the element designers and the first elements of the Contoso Facilities model;
- the five ways to deploy, and which of them synchronize the database;
- a database sync that fails;
- debugging that ends with **Detach All**.

The gotcha: *Deploy model for project* never synchronizes the database.

**This episode is explained, not built.** Our lab has no finance and operations developer environment, and Learn documents no free way to get one; episode 2 explains the licence and capacity it takes. So the video shows every Visual Studio step from its Microsoft Learn page, with settings and code on slides, and nothing runs. The two classes in `src/` are teaching files: the episode opens them in a text editor and doesn't compile or deploy them.

- **Series plan and episode map:** [MB-500 Exam Prep](../../)
- **Previous episode:** [Cloud vs on-prem, AI tools, LCS, UDE and ALM](../02-architecture-ai-tools-alm/)

## Goal

Answer the questions on the first part of group 2. That means you can:

- say what lives on your computer and what runs in the cloud;
- configure the metadata and create an extension model;
- find any element with Application Explorer or metadata search;
- create EDTs, an enum and a table;
- pick the deployment option that synchronizes the database;
- read a failed sync;
- debug X++ without restarting the runtime.

## Prerequisites

- The public Microsoft Learn pages linked in the tasks.
- A text editor, such as VS Code, for the files in `src/xpp`.
- Optional: a unified developer environment (UDE), which is a sandbox with developer tools. You need:
  - the System Administrator role in it;
  - Windows 10 or 11 with Visual Studio 2022 and the Power Platform Tools extension;
  - at least 16 GB of free space on the system drive.

  With a UDE you can do the optional steps of tasks 3 to 8 yourself; without one, read them. A subscription-based trial doesn't support Visual Studio development (episode 2).

## What's in this folder

| Path | What it is |
|---|---|
| `src/xpp/ContosoFacilities/Classes/CprFacilitiesHello.xpp` | The first runnable class: `internal final`, a `public static void main(Args _args)` method and one `info` call. It follows the pattern in Learn's tutorial, with our names |
| `src/xpp/ContosoFacilities/Classes/CprSiteCounter.xpp` | A class for debugging practice. It runs a `while select` with a field list (`SiteId, Name`) over `CprFacilitySite`. A comment marks the breakpoint line, its condition and its hit count |

In Visual Studio the X++ source lives inside each element's XML file. These files hold the same X++ text, so you can read them without the tools.

## The lab model

### Configure Metadata

You only fill this form in yourself if auto setup is off. The menu path is **Extensions > Dynamics 365 > Configure Metadata > New**.

| Field | Value |
|---|---|
| Cross reference database server | `(localdb)\.` for LocalDB on your computer (`localhost` for SQL Server) |
| Cross reference database name | Any name; the tool creates the database if it doesn't exist and restores it from the downloaded backup |
| Application version to restore cross reference database from | From the downloaded assets; it must match the environment |
| Folder for your own custom metadata | A folder of your own, for example `C:\lab\mb500\Metadata` (episode 4 puts it under Git) |
| Folders for reference metadata | The extracted `PackagesLocalDirectory`, plus any ISV modules |

Only one configuration is current at a time, and it applies to new Visual Studio instances.

### Create model

The menu path is **Extensions > Dynamics 365 > Model management > Create model...**.

| Setting | Value |
|---|---|
| Model name | `ContosoFacilities` |
| Model publisher | Contoso Facilities Group |
| Layer | `usr` |
| Display name | Contoso Facilities |
| Package | Create new package (an extension model) |
| Referenced models | ApplicationPlatform, ApplicationFoundation, ApplicationSuite |
| Summary page | Create new project; make this my default model for new projects |

Every element gets the prefix `Cpr`.

### The first four elements

| Element | Type | Settings |
|---|---|---|
| `CprContractId` | EDT, String | StringSize 20, Label "Contract ID"; its reference table `CprMaintContractTable` arrives in episode 5 |
| `CprSiteId` | EDT, String | StringSize 10, Label "Site ID" |
| `CprContractStatus` | Base enum | Draft, Submitted, Approved, Active, Expired, Cancelled |
| `CprFacilitySite` | Table, TableGroup Group | See below |

`CprFacilitySite` has these parts:

- **Fields:** `SiteId` (`CprSiteId`, mandatory), `Name` (`Name`), `Active` (`NoYesId`).
- **Index:** `SiteIdx` on `SiteId`, AllowDuplicates No.
- **Keys:** `SiteIdx` is the PrimaryIndex, the ClusteredIndex and the ReplacementKey.
- **Field groups:** AutoLookup has `SiteId` and `Name`; AutoReport has `SiteId`, `Name` and `Active`.

## Decision table: which option synchronizes the database

| Option | Synchronizes the database? |
|---|---|
| **Dynamics 365 > Deploy > Deploy models to online environment** | If you select the sync option |
| **Build models** with **Deploy to connected online environment** | Follows the **Synchronize database** setting on the same **Options** tab |
| Incremental build from Solution Explorer with **Deploy changes to online environment** | Follows the project's **Synchronize database** setting |
| **Deploy model for project** | **Never**: it deploys only the changes since the last successful deployment |
| **Dynamics 365 > Synchronize database** | Yes, for all models, and it deploys nothing (slow) |

## Tasks

1. **The two tiers.** Read [Tutorial: Write, deploy, and debug X++ code](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-debug). List what lives on your computer: the metadata, the X++ and label compilers, the cross-reference database, and your model and projects. Then list what lives in the cloud: the business data and the running X++. Say why every run starts with a deployment.
2. **The tools.** Read [Install and configure development tools](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-install-config-tools).
   - Note the prerequisites.
   - Note the four files the download brings: the extension (`.vsix`), `PackagesLocalDirectory.zip`, the cross-reference database backup (`DYNAMICSXREFDB.bak`) and `TraceParser.msi`.
   - Note what **Auto setup** does for you.
   - Fill in the Configure Metadata table above from memory.
3. **Models.** Read [Models](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/models) and [Customize through extension and overlayering](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/extensibility/customization-overlayering-extensions). Explain model versus package, and why an extension model gets its own package. Then read the [naming guidelines for extensions](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/extensibility/naming-guidelines-extensions): every element needs a prefix, and an extension name carries the model as an infix. *Optional, in a UDE:* create `ContosoFacilities` with the answers in the Create model table.
4. **Find metadata.** Read [Application Explorer](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/application-explorer) (you view elements and code there, find references and add elements to a project, but you don't add or edit elements) and [Metadata search in Visual Studio](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/metadata-search-visual-studio). Say what each search below returns. *Optional, in a UDE:* run them.

   ```text
   SysUserSetup type:"form"
   type:table,method name:insert code:"crosscompany" model:"Application Suite"
   type:formdesign property:style=simplelistdetail model:"Application Suite"
   model:"Contoso Facilities" type:table name:^Cpr
   ```

5. **Create elements.** Read the training unit [Element design](https://learn.microsoft.com/training/modules/customize-visual-studio-finance-operations/6-element-design), [Create data model elements](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/create-data-model-elements) and [extensible EDTs](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/extensibility/extensible-edts). Learn the four rules:
   - you set the string size only on a root EDT;
   - an extension can't change **Extends**;
   - don't extend generic EDTs such as Name;
   - put no logic on the integer values of an extensible enum.

   *Optional, in a UDE:* add the four elements in the table above to the project.
6. **Deploy and synchronize.** Read the deployment part of the tutorial and the table in [the developer workflow across environments](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-innerloop). Then read the training unit [Synchronize data changes with the database](https://learn.microsoft.com/training/modules/customize-visual-studio-finance-operations/5-synchronize). Fill in the decision table above from memory.
7. **A sync that fails.** Read the typical database synchronization issues in [Troubleshoot package application issues](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/deployment/deployable-package-troubleshooting). Then walk through the failure the video explains:
   1. Two demo sites share the Name "Lisbon North".
   2. You add index `NameIdx` on `CprFacilitySite.Name` with AllowDuplicates No.
   3. The build succeeds, because the compiler doesn't look at data.
   4. *Deploy models* with sync fails: the table sync can't create the unique index.
   5. You read the message in one of two places:
      - the Visual Studio **Output** pane, under **FinOps Cloud Runtime**, which has a link to the logs;
      - in Dataverse, the **Finance and Operation Package Manager App** > **Operation History**, where you download `operationlogs.zip`.
   6. You fix the data, rename the duplicate site (or drop the unique index), and deploy and sync again.
8. **Debug.** Read [Debug X++ code by using the debugger in Visual Studio](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/debug-xpp), the debugging steps of the tutorial and the [UDE FAQ](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-faq).
   - Open `CprSiteCounter.xpp` and find the breakpoint line. Its condition is `siteCount > 5`, and its hit count rule is "is a multiple of 2".
   - Say why the Locals window shows the fields that aren't in the field list as `null`, and what value they really hold.
   - *Optional, in a UDE:* make `CprFacilitiesHello` the startup object and load symbols for your package, ApplicationPlatform and ApplicationFoundation. Then press F5, refresh the browser to run it again, and end with **Detach All**.

## Checks

- You can explain why no X++ runs before a deployment.
- You can fill in the decision table without looking, and explain why *Deploy model for project* can leave a new field without its column.
- You can name the error behind a failed unique index sync (`Table Sync Failed for Table … Create Unique Index`) and its fix: the data, not the code.
- You can name where the logs are:
  - the Output pane;
  - the Package Manager app's Operation History;
  - the local `Logs` folder under `AppData\Local\Microsoft\Dynamics365`.

  You can also name what support needs: the correlation ID, the client machine name and the timestamp.
- You end debugging with **Detach All**, because **Stop Debugging** restarts the runtime.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [MB-500 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-500);
- [code migration for LCS solutions](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/lcs-solutions/code-migration-lcs-solutions);
- [version control and metadata navigation](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/version-control-metadata-navigation);
- [Application Explorer properties](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-ref/application-explorer-aot-properties).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
