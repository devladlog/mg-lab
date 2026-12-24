# Sales Setup: Prerequisites, Security, Data, BPFs

AB-210 Exam Prep, episode 2 of 14. Five objectives of group 1, *Configure Dynamics 365 Sales core features for AI*:

- 1.1.1 Evaluate prerequisites for deploying Sales;
- 1.1.6 Examine the Sales security model;
- 1.1.5 Evaluate options for importing and exporting data;
- 1.1.3 Set up and configure business process flows;
- 1.1.4 Configure the timeline.

The gotcha: **Enable Dynamics 365 apps** is decided when the database is created. If you don't select it then, you can never turn it on later.

- **Series plan, episode list and coverage table:** [AB-210 Exam Prep](../../)
- **Lab script and seed data:** [AB-210 lab](../../lab/)
- **Previous episode:** [AB-210 explained](../01-ab-210-explained/)

## Goal

Build the base of the series lab in your own Sales trial:

- two business units;
- a copied Sales role;
- owner teams and an access team template;
- manager hierarchy security;
- a secured column;
- an import with a rejected duplicate;
- a business process flow with a branch;
- a configured timeline.

You also need to answer the scenario questions on each of these.

## Prerequisites

- A Dynamics 365 Sales trial (30 days, plus one 30-day extension), in an environment created with Dynamics 365 apps enabled. The Sales trial sign-up creates exactly that. Your user needs the System Administrator role, which the trial's creator gets.
- The lab seeded: Python 3.10 or later and the Azure CLI, then `bootstrap` and `seed` from the [lab README](../../lab/). This creates the solution *AB210 Lab* (publisher *Contoso Sales Lab*, prefix `csl`), four territories, a competitor, and the Contoso Smart Buildings history: 8 accounts, 32 contacts, 300 leads and 200 opportunities.
- [`src/files/accounts-dach.csv`](src/files/accounts-dach.csv): five DACH accounts for the import. The fifth, Woodgrove Bank, already exists in the seed data.

Do every customization inside the solution *AB210 Lab*.

## Decision tables

### Owner team or access team

| | Owner team | Access team |
|---|---|---|
| Owns records | Yes | No |
| Security roles | Yes: members get the team's privileges on top of their own | None: rights come from the share or the template |
| Business unit | Belongs to one; members can come from any unit | Not used for access |
| Best for | A group that owns and works records together | Many records, with different people on each |

Teams don't replace user roles for records the user owns: members still need their own role to create, update or delete user-owned records.

### Manager or position hierarchy

| | Manager hierarchy | Position hierarchy |
|---|---|---|
| Based on | The **Manager** field on each user | Positions you define |
| Business units | The manager must be in the same unit as the report, or in a parent unit | Crosses business units |
| Access | Direct managers get Read, Write, Append and Append To on their reports' records; higher levels get Read only, down to the depth you set | The same |

### Which import or export option for which job

| Need | Option |
|---|---|
| Load an Excel, CSV or XML file into a table, with mapping and duplicate detection | The Import Data wizard |
| A snapshot for someone without access | Export to a static worksheet |
| A report that stays current | Export to a dynamic worksheet or dynamic pivot table |
| Quick what-if analysis and bulk edits that write back | Excel Online |
| Move configuration data, such as the product catalog, between environments | The Configuration Migration tool: schema first, then data |
| A recurring load from another source | Dataflows (Power Query, scheduled refresh) |
| The same test data every time | Scripts against the Web API or the SDK, like the lab script |

Calculated, rollup and secured columns can be edited in an exported file, but they can't be imported back.

## Tasks

### Prerequisites

1. In the Power Platform admin center, select **New environment** and read the creation panel: name, region, type and **Add a Dataverse data store**. On the next page, find **Enable Dynamics 365 apps**. Then **cancel**, so that nothing is created. Read why the switch matters in [create an environment](https://learn.microsoft.com/power-platform/admin/create-environment).
2. Open your trial environment's published apps. Find Sales Hub (for Sales Enterprise and Premium), Sales Team Member, and the simplified app the trial adds. Then read the [trial FAQ](https://learn.microsoft.com/dynamics365/sales/sales-trial-faq) and [trial environments](https://learn.microsoft.com/power-platform/admin/trial-environments). A trial can't be reset, backed up, restored or copied, only deleted; pay-as-you-go billing links only to production and sandbox environments.
3. List the five prerequisite checks from [deploying Sales](https://learn.microsoft.com/dynamics365/sales/install-overview) and the [system requirements](https://learn.microsoft.com/dynamics365/sales/system-requirements-for-sales-apps):
   - the licence (Professional, Enterprise or Premium);
   - Dataverse with Dynamics 365 apps enabled;
   - at least 1 GB of database capacity for a new database;
   - the region and language for the Premium features;
   - each user's licence, security role and app access.

### Security

4. **Business units.** Go to **Settings > Users + permissions > Business units**. Add **Iberia** and **DACH**, both with the root unit as parent.
5. **A copied role.** In **Security roles**, filter on *sales*. Copy **Salesperson** as **Contoso Salesperson**, and on the Opportunity table remove **Delete**. Keep in mind that the copy won't get privileges Microsoft adds to Salesperson later. Learn's guide is [security roles for Sales](https://learn.microsoft.com/dynamics365/sales/security-roles-for-sales).
6. **Owner teams.** Create the owner team **Iberia Sales** in the Iberia unit, with yourself as administrator, and give it the role Contoso Salesperson. Then create **DACH Sales** in the DACH unit the same way.
7. **An access team template.** Check that Opportunity is enabled for access teams. Then, under **Templates > Access team templates**, add **Deal desk reviewers** for Opportunity with **Read** and **Append To**. You can create four templates per table. The video explains the form step but doesn't build it: you add a subgrid to the main form, pointing at Users, *Associated Record Team Members* and this template. The steps are in [create a team template and add it to a form](https://learn.microsoft.com/power-platform/admin/create-team-template-add-entity-form).
8. **Hierarchy security.** Turn on the **manager hierarchy** model with a depth of **3**. The settings are in [hierarchy security](https://learn.microsoft.com/power-platform/admin/hierarchy-security).
9. **Column security.**
   1. In *AB210 Lab*, add the Opportunity table without its other components.
   2. Create the column **Approved discount %** with **Enable column security** on.
   3. In the admin center, create the column security profile **Discount approvers**. Allow **Read**, **Update** and **Create** on that column, and add the team **DACH Sales**.

   Learn's pages are [column-level security](https://learn.microsoft.com/power-platform/admin/field-level-security) and its [example](https://learn.microsoft.com/power-platform/admin/column-level-security-example).
10. **Check access.** Open a seeded opportunity, such as *Fabrikam Logistics: room occupancy sensors (O-001)*, and select **Check access**. Read which rights you have and why. The other reasons Learn lists are ownership, shared access and hierarchy access. The page is [check access](https://learn.microsoft.com/power-apps/user/access-checker).

### Data

11. **Import.** On the Accounts list, choose **Import from CSV** and pick `src/files/accounts-dach.csv`.
    1. In **Review mapping**, see which headings mapped automatically: those that match a display name.
    2. Set **Internal note** to **Ignore**.
    3. Keep **Allow duplicates** at **No**.
    4. Open **My Imports** and read the job: four accounts created and one failure, Woodgrove Bank. Export the failed row.

    Learn's page is [import data](https://learn.microsoft.com/power-apps/user/import-data).
12. **Export.** On a view, open **Export to Excel**. Compare Excel Online, static worksheets (all pages or the current page), dynamic worksheets and the dynamic pivot table, then download a static worksheet. Learn's pages are [export to Excel](https://learn.microsoft.com/power-apps/user/export-data-excel) and [static worksheets](https://learn.microsoft.com/power-apps/user/export-excel-static-worksheet).
13. Read the three options the video explains without a demo: the [Configuration Migration tool](https://learn.microsoft.com/power-platform/admin/manage-configuration-data), the [product catalog configuration](https://learn.microsoft.com/power-platform/admin/manage-product-catalog-configuration) (built in episode 3) and [dataflows](https://learn.microsoft.com/power-apps/maker/data-platform/create-and-use-dataflows). Then run `python src/scripts/ab210_lab.py check --episode 2` from the lab folder. It prints names and counts only.

### Business process flow

14. **A data step.**
    1. Add the system flow **Lead to Opportunity Sales Process** to *AB210 Lab* and open it in the designer.
    2. In the **Qualify** stage, which runs on Lead, add the data step **Lead Source**. Keep it optional.

    The branch in the next task can only use steps from the stage just before it. Learn's page is [create a business process flow](https://learn.microsoft.com/power-automate/create-business-process-flow).
15. **A branch.**
    1. Add a condition after Qualify: **Lead Source equals Partner**.
    2. On the yes side, add the stage **Partner check** on Lead, with two steps: **Industry** and **Description**.
    3. Connect Partner check back to **Develop**.
    4. Select **Validate**, then **Update** to save and activate.

    The rules are in [branching](https://learn.microsoft.com/power-automate/enhance-business-process-flows-branching): up to 5 tables, 30 stages and 30 steps per stage; a rule uses AND or OR, not both; peer branches merge into one stage, or all of them end the process.
16. Open an open seeded lead whose source is Partner. The process bar shows Qualify, then Partner check. Select **Next stage** to reach Partner check. From there, there's no next stage: Develop runs on the opportunity, and the opportunity doesn't exist until the lead is qualified. Don't select **Qualify** yet: episode 8 looks at what it creates. Learn's page is [qualify a lead](https://learn.microsoft.com/dynamics365/sales/qualify-lead-convert-opportunity-sales).

### Timeline

17. **Configure it.** In *AB210 Lab*, open the Opportunity main form and select the **Timeline** component.
    1. Choose the record types (activities, notes, posts), the activity types (email, phone call, task, appointment) and the filters.
    2. Under **Advanced**, keep the quick entry type **Notes** and the sort order **descending**.
    3. Raise the number of records shown, then save and publish.

    Learn's page is [set up the timeline](https://learn.microsoft.com/power-apps/maker/model-driven-apps/set-up-timeline-control). *Timeline highlights* is left for the Copilot episodes.
18. **Use it.** On the same opportunity, add the note *Site survey booked for the Porto warehouse* from the timeline's quick entry. Filter the timeline to notes only and turn on **Remember my filters**, then clear the filter. Learn's page is [add activities](https://learn.microsoft.com/power-apps/user/add-activities).

## Checks

- `check --episode 2` prints OK for the solution and the four territories, and the counts 80/110/110 (leads open/qualified/disqualified) and 70/70/60 (opportunities open/won/lost).
- **My Imports** shows four accounts created and one failure, the duplicate Woodgrove Bank. If Woodgrove Bank was imported anyway, make sure duplicate detection is on for data import and that the account rule is published (**Settings > Data management > Duplicate detection**).
- The two business units, the two owner teams with Contoso Salesperson, the template Deal desk reviewers and the profile Discount approvers all exist. Approved discount % shows as secured for anyone outside the profile.
- A partner lead shows the Partner check stage, and the flow stops before Develop until the lead is qualified.
- The opportunity's timeline shows the note first, and the notes-only filter is remembered.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [AB-210 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-210);
- [provision Sales Professional](https://learn.microsoft.com/dynamics365/sales/provision-sales-professional-instance);
- [access teams and owner teams](https://learn.microsoft.com/power-apps/developer/data-platform/use-access-teams-owner-teams-collaborate-share-information).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
