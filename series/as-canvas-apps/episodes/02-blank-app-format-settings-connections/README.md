# Blank App, Format, Settings, Connections

DEVLADLOG Applied Skills: Create and Manage Canvas Apps with Power Apps, episode 2. It covers groups G1 and G2 of the PL-7001 study guide:

- create a blank canvas app;
- choose an appropriate format;
- configure app settings;
- choose the appropriate data source type;
- add a new connection.

It ends with a four-minute drill. The gotcha: from inside a solution you can create a **blank** app only, so when a task names a solution, start there.

- **Series plan and episode list:** [Applied Skills: canvas apps](../../)
- **Lab script:** [AS canvas apps lab](../../lab/)
- **Previous episode:** [The canvas apps Applied Skill explained](../01-canvas-apps-applied-skill-explained/)

## Goal

Create **ASC Catalog Manager**, a blank tablet canvas app inside your lab solution, with the settings a task would ask for. Connect it to the Dataverse table *Catalog items* and to a new Office 365 Users connection that a formula really uses. Then repeat the basics in under four minutes.

## Prerequisites

- A Power Apps sandbox with Dataverse, and an unmanaged lab solution.
- The **Catalog items** table of the [Power Platform build-along](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) with its fictional rows.
- Building needs no licence. Playing an app that uses Dataverse needs premium rights, such as Power Apps Premium or a per app plan.
- The Office 365 Users connector allowed in your environment's data policy, in the same group as Dataverse.
- [`src/app/formulas.yaml`](src/app/formulas.yaml): every setting and formula of the episode, in order.

## Decision tables

### Phone, tablet or responsive

| Format | Design size | Forms default to | Choose it when |
|---|---|---|---|
| Phone | Portrait | 1 column | The task names a phone |
| Tablet | Landscape | 3 columns | The task names a tablet |
| Responsive | Layouts that adapt, built with containers | — | The task asks for layouts that adapt to the screen |

Inside a solution, the choice is phone or tablet.

### Scale to fit and lock aspect ratio

| Scale to fit | Lock aspect ratio | Result |
|---|---|---|
| On | On | Your design size, scaled to the window |
| Off | (switched off and disabled) | This combination can't exist |
| On | Off | Scales to the smaller edge and fills the larger one; for mobile apps, also lock the orientation |
| Off | Off | Responsive: you place controls with formulas or containers |

### Choosing a data source

| Question | What it tells you |
|---|---|
| Who runs the app, and with which licence? | Dataverse makes an app premium; a SharePoint list keeps it standard |
| How much data, and will the formulas delegate? | Beyond 500 rows you need delegation; Dataverse and SharePoint both delegate the common functions |
| Relationships and security per row? | Dataverse |
| Where does the current data live? | Power Apps can't create a data source or change its structure, so it must exist first; an out-of-date export is the source *not* to pick |

Connectors come in two kinds. **Tables** (Dataverse, SharePoint lists, Excel tables in cloud storage, SQL Server) page in more rows as a gallery scrolls. **Actions** (Office 365 Users) return one page and stop. Standard connectors need no special licence.

## Tasks

1. Run `python lab/src/scripts/as_canvas_lab.py check` from the series folder, with `LAB_SOLUTION` set to your solution's unique name (see the [lab README](../../lab/)). It shows the catalog, your solution, no ASC apps yet and no ASC- rows.
2. In the maker portal, check the environment at the top right. Open **Create > Create from blank** and read the three sizes, then cancel. This route doesn't put the app in a solution. Learn's page is [create a blank app](https://learn.microsoft.com/power-apps/maker/canvas-apps/create-blank-app).
3. Open **Solutions >** your lab solution **> New > App > Canvas app**, choose **Tablet**, and Studio opens with *Screen1*. Learn's page is [create an app in a solution](https://learn.microsoft.com/power-apps/maker/canvas-apps/add-app-solution). Tour Studio: the authoring menu (tree view, insert, data), the canvas, and the property list with the formula bar. See [Power Apps Studio](https://learn.microsoft.com/power-apps/maker/canvas-apps/power-apps-studio).
4. **Settings > General.**
   1. Set the name **ASC Catalog Manager**, spelled exactly.
   2. Enter the description and the icon colours from `formulas.yaml`.
   3. Turn **Auto save** on: it saves every two minutes.
   4. Leave the data row limit at 500, and leave debug info and *App.OnStart* as they are.

   Close the settings, reopen them and read every value back.
5. **Settings > Display.** Read orientation, size (custom width 50 to 3840, height 50 to 2160), scale to fit, lock aspect ratio and lock orientation. Keep the defaults. Learn's page is [aspect ratio and orientation](https://learn.microsoft.com/power-apps/maker/canvas-apps/set-aspect-ratio-portrait-landscape).
6. **Settings > Updates.** Make sure **Modern controls and themes** is on. See [modern controls](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/modern-controls/overview-modern-controls).
7. Save. Every save creates a version. In the solution tab, select **Done**: ASC Catalog Manager appears as a canvas app in your solution. Learn's page is [save and publish](https://learn.microsoft.com/power-apps/maker/canvas-apps/save-publish-app).
8. **Dataverse.** Choose **Data > Add data**, search for *Catalog items* and select the Dataverse table. It's read as the signed-in user, with that user's permissions. Learn's page is [add a data connection](https://learn.microsoft.com/power-apps/maker/canvas-apps/add-data-connection).
9. **A new connection.**
   1. Choose **Add data** again, select **Office 365 Users**, then **Add a connection** and **Connect**. If your environment already has a connection for it, the task *add a new connection* still means this step: choose **Add a connection**.
   2. On Screen1, add a modern Text control named `lblSignedIn` with the formula `"Signed in as " & Office365Users.MyProfileV2().displayName`.

   Learn's pages are the training unit [add Office 365 Users](https://learn.microsoft.com/training/modules/work-with-external-data/2b-add-office-users) and [connections](https://learn.microsoft.com/power-apps/maker/canvas-apps/connections-list).
10. Compare it with `"Signed in as " & User().FullName`, which needs no connection; see [the User function](https://learn.microsoft.com/power-platform/power-fx/reference/function-user). Keep `User().Email` off shared screens, because it returns the user principal name.
11. **Drill, four minutes.**
    1. Create **ASC Drill Phone** with **Create from blank > Phone size**, outside the solution.
    2. Add a description and turn Auto save on.
    3. Add the Catalog items table.
    4. Save, and find the app in **Apps**.

    Then delete it: **Apps > ASC Drill Phone > Delete**.

## Checks

- Your solution lists ASC Catalog Manager. Its settings read back as you set them: name, description, Auto save on, display defaults, modern controls on.
- The data pane lists exactly two sources, Catalog items and Office365Users, and `lblSignedIn` shows your display name.
- ASC Drill Phone is gone.
- The lab script's `check` shows ASC Catalog Manager present, the drill app absent, and still no ASC- rows. No data is written until episode 4.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [PL-7001 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7001);
- [keyboard shortcuts](https://learn.microsoft.com/power-apps/maker/canvas-apps/keyboard-shortcuts);
- [the App object](https://learn.microsoft.com/power-platform/power-fx/reference/object-app);
- [display and edit forms](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/control-form-detail);
- [delegation](https://learn.microsoft.com/power-apps/maker/canvas-apps/delegation-overview);
- [working with data sources](https://learn.microsoft.com/power-apps/maker/canvas-apps/working-with-data-sources);
- the [licensing FAQ](https://learn.microsoft.com/power-platform/admin/powerapps-licensing-faq).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. Every scenario is our own, not the assessment's. All lab data is fictional (Contoso).
