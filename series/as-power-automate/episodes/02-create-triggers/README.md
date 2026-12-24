# Create Triggers: Templates, Data Sources, Recurrence, Automated

DEVLADLOG Applied Skills: Power Automate, episode 2. It covers group 1 of the APL-7002 study guide, tasks A1 to A5:

- design a cloud flow from a template;
- select the right type of trigger;
- upload a data source;
- create a recurrence;
- create an automated trigger, done here three times.

By the end you have five flows, each proven by a run. The gotcha: *List rows present in a table* returns 256 rows by default, with no warning.

- **Series plan and episode list:** [Applied Skills: Power Automate](../../)
- **Lab script, file generator and seed CSV:** [AS-PA lab](../../lab/)
- **Previous episode:** [The assessment explained](../01-the-assessment-explained/)

## Goal

Build and test these five flows, and say for each one why its trigger type is the right one:

- *ASPA02 Request receipt*, from a template;
- *ASPA02 Weekday stock check*, on a schedule;
- *ASPA02 New equipment request*, on a SharePoint list;
- *ASPA02 Quote mail*, on Outlook with trigger filters;
- *ASPA02 Request submitted*, on a Dataverse change.

## Prerequisites

- An environment with Dataverse: a sandbox or a standard trial. New developer environments can't be created since 15 November 2026. Create every flow in one unmanaged lab solution.
- Microsoft 365 with a mailbox, OneDrive for work or school and a SharePoint lab site. The lab script's default site is `/sites/FacilitiesLab`.
- For the Dataverse flow (tasks 13 to 15):
  - a premium licence: a Power Automate trial, or Power Apps Premium for a flow in the context of an app;
  - a purchase request table with a status choice, such as the one from [Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) (`cpr_status`), with its model-driven app ([2A](../../../power-platform-build/episodes/02a-procurement-hub-design-forms-views/)) and canvas app ([3A](../../../power-platform-build/episodes/03a-contoso-buy-theme-layout-home/)).
- The lab files. From the series folder, run `python lab/src/seed/make_aspa_files.py out`, which needs `openpyxl`. It writes two files:
  - `ASPA-Stock.xlsx`: the table `tblStock` with 600 items, plus a *Suppliers* sheet that is deliberately not a table;
  - `ASPA-Quote-Q0417.pdf`: a fictional quote.

  It also prints the two numbers you check against later: 35 items below their reorder level in the first 256 rows, and 85 in all 600.
- The seed CSV: [`lab/src/seed/equipment-requests.csv`](../../lab/src/seed/equipment-requests.csv), with 10 fictional equipment requests.
- A document library **ASPA quotes** on the lab site. Create it yourself, or run `aspa_lab.py prepare-quotes` (see the lab README).

## Decision table: which type of trigger

| What starts the work? | Type | Examples in this episode |
|---|---|---|
| An event: an item is created, an email arrives, a row changes | Automated | A new equipment request; a supplier quote by email; a purchase request changing to submitted |
| A person, from a button or an app | Instant | A lookup on demand |
| A clock | Scheduled (Recurrence) | A stock check on weekdays at 07:30, Lisbon time |

## Tasks

### Trigger types and data sources

1. Read [triggers](https://learn.microsoft.com/power-automate/triggers-introduction). In your solution, open **New > Automation > Cloud flow** and look at the three types: automated asks for a trigger, instant lists the manual triggers, and scheduled asks for a start and a repeat. Cancel all three.
2. **Excel in OneDrive.**
   1. In your OneDrive for work or school, create the folder **ASPA** and upload `ASPA-Stock.xlsx`.
   2. In Excel for the web, check that the Stock sheet's table is named `tblStock`.
   3. The Suppliers sheet is only a range, so the connector can't read it. Select it with its headers, choose **Insert > Table**, tick *My table has headers*, and name the table `tblSuppliers`.

   Read the rules in the [Excel Online (Business) connector](https://learn.microsoft.com/connectors/excelonlinebusiness/) page:
   - the data must be in a named table;
   - the file must be in a supported library;
   - the workbook can be up to 25 MB;
   - the file can stay locked for up to 6 minutes after the connector used it.
3. **A list from CSV.**
   1. On the lab site, choose **New > List > From CSV** and upload `equipment-requests.csv`.
   2. Set the column types: Title stays text; Category, Status and Site are choices; Quantity is a number.
   3. Name the list **ASPA Equipment requests**, and give Status the default value **New**.

   If your list app has no *From CSV*, create the same columns yourself, or run `aspa_lab.py prepare-list`.
4. **Dataverse.** Read [importing into a Dataverse table](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-import-export): **Tables > Import > Import data from Excel**. You need the Environment Maker role, and the required columns must be in the file. **Import > Import data** uses Power Query instead.

### A flow from a template (A1)

5. Read [create a flow from a template](https://learn.microsoft.com/power-automate/get-started-logic-template). In **Templates**, search for SharePoint and email, and pick the template that sends an email when a new list item is created. Confirm its connections.
6. Fill the template's gaps:
   - the site address and the list *ASPA Equipment requests*;
   - yourself as the recipient;
   - the item's title in the subject.

   Name it **ASPA02 Request receipt** (on the day, the email tells you the exact name) and save.
7. In your solution, choose **Add existing > Automation > Cloud flow > Outside Dataverse** and add the flow. Learn's page is [flows in solutions](https://learn.microsoft.com/power-automate/create-flow-solution).
8. Saving isn't testing. Choose **Test > Manually**, add the item *ASPA ear defenders* (Safety and PPE, 15, Lisbon), and check the green steps and the email.

### A recurrence (A4)

9. In your solution, create the scheduled flow **ASPA02 Weekday stock check**. Open the Recurrence trigger and set every field. The code view should show:

   ```json
   "recurrence": {
     "interval": 1,
     "frequency": "Week",
     "timeZone": "GMT Standard Time",
     "startTime": "2027-01-18T07:30:00",
     "schedule": {
       "weekDays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
       "hours": [7],
       "minutes": [30]
     }
   }
   ```

   Use your own next Monday as the start time, with no `Z` at the end, because the time zone is set. Learn's [Recurrence trigger](https://learn.microsoft.com/azure/connectors/connectors-native-recurrence) page explains two rules: without a start time the first run happens when you save, and the time zone applies only with a start time.
10. Add the actions:
    1. **List rows present in a table** (OneDrive for Business, `/ASPA/ASPA-Stock.xlsx`, `tblStock`), renamed *List stock rows*.
    2. **Filter array** on its `value`, in advanced mode: `@less(int(item()?['OnHand']), int(item()?['ReorderLevel']))`.
    3. A **Compose** with `length(body('Filter_array'))`.

    Publish, because drafts can't be tested ([drafts and versioning](https://learn.microsoft.com/power-automate/drafts-versioning)). Then **Test > Manually**: the count is **35**.
11. In the list action's **Settings > Networking**, turn **Pagination** on with a threshold of 1000. Publish and test again: the count is **85**. The 256-row default is listed under known issues on the connector page.

### Three automated triggers (A5)

12. **SharePoint.** Create the automated flow **ASPA02 New equipment request** with *When an item is created* on your list. Add a Compose with the title, `Category Value`, the quantity and `Site Value`, then publish.
    1. Test it by adding *ASPA hi-vis vests, size M* (20, Porto), and leave Status alone: it says New.
    2. Open the trigger's raw outputs. Choice columns arrive as objects with a `Value` inside, which is the path episode 4 uses.
13. **Outlook with filters.** Create **ASPA02 Quote mail** with *When a new email arrives (V3)* on the Inbox.
    1. Under **Show all**, set **Include attachments**: Yes, **Subject filter**: `ASPA quote`, **Importance**: Any, and **Only with attachments**: Yes.
    2. Add a SharePoint **Create file** into the library *ASPA quotes*, using the attachment's name and content. The designer adds an **Apply to each**.
    3. Publish and test. A mail with the subject *ASPA quote Q0417 Fabrikam Safety* and the PDF attached runs once and saves the file. A mail with the right subject and no attachment starts no run.
14. **Dataverse.** Create **ASPA02 Request submitted** with *When a row is added, modified or deleted*. Set **Change type**: Modified, **Table**: your purchase requests, **Scope**: Organization, and **Select columns**: `cpr_status`, or your status column's logical name. Add a Compose with the request number and the title, then publish. Learn's page is [the Dataverse trigger](https://learn.microsoft.com/power-automate/dataverse/create-update-delete-trigger).
15. On the flow's details page, open **Associated apps and flows > Edit > Add association** and pick your canvas app on the same table. A flow in the context of an app needs this association; see the [licensing FAQ](https://learn.microsoft.com/power-platform/admin/power-automate-licensing/faqs) and [associate a flow with an app](https://learn.microsoft.com/power-automate/associate-flow-to-app).
16. Make three changes in the model-driven app:
    1. Create the request *ASPA test request* as a draft. That's an add, so there's no run.
    2. Set its status to Submitted and save. That starts one run.
    3. Edit the justification and save. Status isn't in that update, so there's no run.

    Select columns alone doesn't mean *submitted*: any update that includes status starts a run. Episode 4 adds the condition.

## Checks

- The solution lists five flows, all on.
- *Request receipt* has a run for the ear defenders, and you received the email.
- *Weekday stock check* has two test runs, 35 and then 85, and its code view matches the block above, with your start date.
- *New equipment request* has a run for each new item, and you can find `Status/Value` in its trigger outputs.
- *Quote mail* has exactly one run, for the mail with the attachment, and the PDF is in *ASPA quotes*.
- *Request submitted* has exactly one run, for the status change.
- `python lab/src/scripts/aspa_lab.py check`, run from the series folder, reports the lab site, the ASPA lists and files, the ASPA flows and the test requests. It prints names and counts only.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [APL-7002 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002);
- [run scheduled tasks](https://learn.microsoft.com/power-automate/run-scheduled-tasks);
- the training units [scheduled flows](https://learn.microsoft.com/training/modules/get-started-flows/6-flow-scheduled-flows), [monitor incoming emails](https://learn.microsoft.com/training/modules/get-started-flows/flow-monitor-incoming-emails) and [troubleshoot flows](https://learn.microsoft.com/training/modules/get-started-flows/9-troubleshoot-flows);
- [list rows with Dataverse](https://learn.microsoft.com/power-automate/dataverse/list-rows);
- [limits and configuration](https://learn.microsoft.com/power-automate/limits-and-config).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. Every scenario is our own, not the assessment's. All lab data is fictional (Contoso).
