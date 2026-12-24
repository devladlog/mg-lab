# Create a Company, Config Packages, Opening Balances

MB-800 Exam Prep, episode 2. It covers nine sub-skills of *Set up Business Central*:

- create a company with assisted setup;
- create a configuration worksheet;
- create and use a configuration package;
- create journal opening balances;
- migrate data;
- number series;
- report layouts;
- job queues;
- enable Copilot and agent capabilities.

By the end, the series company **Contoso Office Supply** exists with its master data and opening balances. The gotcha: importing a configuration package only loads staging data. Nothing reaches the business tables until you **apply** it.

- **Series plan and episode map:** [MB-800 Exam Prep](../../)
- **Previous episode:** [MB-800 explained](../01-mb-800-explained/)

## Goal

Create Contoso Office Supply from the right template, run the Company Setup guide, and migrate 8 customers, 5 vendors and 8 items with a configuration package, including fixing one deliberate error. Then post the opening balances and check the trial balance. Finally, set up a number series, a report layout and a job queue entry.

## Prerequisites

- A Business Central online trial, with the Super permission set, which the trial's administrator has. Learn's pages are [sign up for a trial](https://learn.microsoft.com/dynamics365/business-central/trial-signup) and [extend a trial](https://learn.microsoft.com/dynamics365/business-central/admin-extend-trial).
- Excel and Word for the web, or the desktop versions.
- The files in [`src/data`](src/data/), all fictional:

| File | What |
|---|---|
| `company.yaml` | The company information: a fictional address, an example IBAN from the IBAN registry (not a real account), FIFO costing, experience Premium, opening balance date 31-12-2026 |
| `contoso-office-supply-logo.png` | The logo for Company Information |
| `package-fields.md` | Which fields the package CONTOSO-MASTER keeps for Customer (18), Vendor (23) and Item (27) |
| `customers.csv`, `vendors.csv`, `items.csv` | The master data to paste into the exported workbook. Customer C1040 has payment terms `45 DAYS`, a code that doesn't exist: that's the deliberate validation error |
| `opening-balances.csv` | The open invoices of 3 customers and 2 vendors, and the opening stock of 4 items |

- Optional, for the API check: Python 3.10 or later with [`requirements.txt`](requirements.txt). You also need an app registration in your tenant with the delegated Dynamics 365 Business Central API permission and admin consent.

## Decision tables

### Four ways to start a company

| Template | You get |
|---|---|
| Evaluation - Sample Data | A company like the demonstration company, with sample and setup data |
| Advanced Evaluation - Complete Sample Data | The same plus the advanced functionality scope |
| **Production - Setup Data Only** | Setup data (chart of accounts, payment methods, financial report definitions), no sample data |
| Create New - No Data | A blank company, without setup data |

Online, the two evaluation templates don't switch you to the 30-day trial; the other two do.

### Which route for which data

| Need | Route |
|---|---|
| Setup and master data, mapped or cleaned with a customer | Configuration package through Excel |
| The same package between compatible environments | A `.rapidstart` file |
| Data from another finance system | A data migration guide |
| A whole company inside Business Central | **Copy** on the Companies page (not a backup) |
| Master data from a source company to subsidiaries | Master data management (synchronization) |
| An on-premises database to online | Cloud migration |

Use RapidStart configuration packages only when you set up a company for the first time.

## Tasks

### The company

1. On the **Companies** page, choose **New** to open the Create New Company guide. Name the company **Contoso Office Supply**, choose **Production - Setup Data Only**, and keep setup data only. Creation runs in the background; the setup status tells you when it's ready. Learn's page is [create a new company](https://learn.microsoft.com/dynamics365/business-central/about-new-company).
2. Switch to the company in **My Settings** and run the **Company Setup** guide with the values from `company.yaml`. FIFO is the default costing method; an item's costing method can't change after its first transaction.
3. In **Company Information**, upload the logo and set **Experience** to **Premium**. Only users with an Evaluation or Premium licence can choose Premium, it doesn't assign licences, and Essentials users can't sign in to a Premium company. Learn's page is [experiences](https://learn.microsoft.com/dynamics365/business-central/ui-experiences).

### The configuration package

4. In the **Configuration Worksheet**, add Customer (18), Vendor (23) and Item (27) and assign them to a new package, **CONTOSO-MASTER**. Learn's pages are [migrating customer data](https://learn.microsoft.com/dynamics365/business-central/admin-migrate-customer-data) and [preparing a package](https://learn.microsoft.com/dynamics365/business-central/admin-how-to-prepare-a-configuration-package).
5. On the package card, keep only the fields in `package-fields.md`, then choose **Export to Excel**. Paste the three CSV files into their worksheets, and keep the column mapping intact.
6. Choose **Import from Excel**. The package records are 8, 5 and 8, but the business tables haven't changed yet.
7. Choose **Validate Package**. The customer table shows one package error, because payment terms `45 DAYS` doesn't exist. Fix it in the package data (`30 DAYS`) and validate again until there are zero errors. Learn's page is [importing with configuration packages](https://learn.microsoft.com/dynamics365/business-central/across-import-data-configuration-packages).
8. Choose **Apply Package**. The customers, vendors and items lists now hold 8, 5 and 8 records, and C1070 *Contoso Cafe Downtown* bills to C1060 *Contoso Cafe Group*. If apply reports errors, review the destination records before you retry. Learn's page is [applying company configuration packages](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/apply-company-configuration-packages).
9. Optional: read the customers through the API, using your app registration:

   ```
   export MB800_API_CLIENT_ID=<client ID>
   export BC_TOKEN="$(python src/get_token.py)"
   python src/bc_online.py customers --company "Contoso Office Supply"
   ```

   It prints numbers and names only, C1010 to C1080. Online, the API needs an OAuth token: web service access keys aren't supported. See [API endpoints](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/api-reference/v2.0/endpoints-apis-for-dynamics).

### Opening balances

10. **Customers.** In the general journal, create a batch **OPENING** and run **Create Customer Journal Lines** for C1010, C1020 and C1030. Use posting date 31-12-2026, document type Invoice, and the amounts and due dates from `opening-balances.csv`. Balance against an equity account, preview the posting, then post.
11. **Vendors.** Do the same with **Create Vendor Journal Lines** for V2010 and V2020. The amounts are negative, because you owe the money.
12. **Items.**
    1. In **Inventory Setup**, turn on **Automatic Cost Posting**.
    2. In the item journal (batch OPENING), add positive adjustments for I1000, I1100, I2200 and I3000 with the quantities and unit costs from the CSV.
    3. Post.
13. Check the **trial balance**: receivables, payables and inventory carry the opening amounts, equity carries the counterpart, and the total is zero. A bank's opening balance is posted through the bank account, not to its G/L account; banks come in episode 6. Learn's page is [setting up bank accounts](https://learn.microsoft.com/dynamics365/business-central/bank-how-setup-bank-accounts).

### Number series, layouts, job queues, Copilot

14. **Number series.** On **No. Series**, read the Default Nos., Manual Nos. and gap settings. Add a series **CUST-EDU** for education customers and relate it to the customer series. Learn's page is [create number series](https://learn.microsoft.com/dynamics365/business-central/ui-create-number-series).
15. **Report layouts.** Set a default layout for the sales invoice on **Report Layout Selection**. Optionally, create the user-defined copy **CONTOSO INVOICE**, edit it with the Word add-in, and replace it. In version 29 a replaced layout is a draft until you set it as approved. Learn's pages are [managing layouts](https://learn.microsoft.com/dynamics365/business-central/ui-manage-report-layouts), [setting a layout](https://learn.microsoft.com/dynamics365/business-central/ui-set-report-layout) and [the Word add-in](https://learn.microsoft.com/dynamics365/business-central/ui-design-word-layouts-business-central-add-in).
16. **Job queue.** Create an entry that runs the trial balance every Monday at 06:00 and saves a PDF. It starts **On Hold**, so set it to **Ready**. A second entry with an earliest start of *now* shows the cycle: Ready, In Process, then a log entry. Learn's page is [job queues](https://learn.microsoft.com/dynamics365/business-central/admin-job-queues-schedule-tasks).
17. **Copilot & agent capabilities.** Open the page and read the generally available and preview lists. Copilot as a whole can't be turned off, but each capability can be deactivated for all users. Agents use Copilot Credits and need billing set up first. Change nothing. Learn's pages are [enable AI](https://learn.microsoft.com/dynamics365/business-central/enable-ai) and [consumption billing](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/tenant-admin-center-manage-consumption-billing).

## Checks

- Contoso Office Supply exists with experience Premium, the logo, and FIFO as the default costing method.
- The CONTOSO-MASTER package was validated with zero errors and applied: there are 8 customers, 5 vendors and 8 items.
- The trial balance totals zero, with the opening amounts on receivables, payables and inventory.
- CUST-EDU is related to the customer series, the sales invoice has a default layout, and the job queue entry is Ready.
- You can answer three questions without looking:
  - where you see the number of package errors (the package card);
  - the first status of a new job queue entry (On Hold);
  - who can set Premium (users with an Evaluation or Premium licence).

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [MB-800 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-800);
- [setting up data synchronization](https://learn.microsoft.com/dynamics365/business-central/admin-set-up-data-sync).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
