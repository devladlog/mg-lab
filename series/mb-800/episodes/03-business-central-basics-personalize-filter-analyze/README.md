# Business Central Basics: Personalize, Filter, Analyze

MB-800 Exam Prep, episode 3. It covers the eight sub-skills of *perform basic tasks in Business Central* (S68 to S75), in the biggest functional group, *perform Business Central operations*. You change pages for yourself and for a whole role, filter lists and save views, find every entry that a document created, and inspect a page to see the table behind it. You also update records with Edit in Excel and analyze data without leaving the client, all on the Contoso Office Supply data from episode 2.

- **Series plan, episode list and coverage table:** [MB-800 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-800

## Goal

Tell personalizing, customizing and designing apart by who changes a page and who sees the change. Then use filters, saved views, Find Entries, page inspection, Excel and analysis mode the way a consultant does, and know which permissions each one needs.

## Prerequisites

- Your Business Central online trial with the company **Contoso Office Supply** from [episode 2](../02-company-config-packages-opening-balances/): its customers, vendors and opening balances.
- Optional, for task 7: a sandbox environment (for example a copy of your production environment). Designer only exists in sandboxes.
- For tasks 13 and 14: OneDrive for system features turned on in the trial, or Excel on Windows.

## Tasks

### Three layers, three audiences (S68)

1. **Look around.** The Role Center is the home page, with the navigation menu at the top and tiles below. Search (the magnifying glass or **Alt+Q**; Learn's pages call it *Tell Me*) is the fastest way to anything: open the **Customers** list. A list page shows records in rows. Open **Contoso Dental Clinic**: a card page, with FastTabs that group the fields and the FactBox pane on the right. From the card, **Ledger Entries** opens the customer ledger entries with the opening balance from episode 2: 1,850 euros, due at the end of January. Learn the names: Role Center, list, card, document, FactBox. Worksheet pages, such as journals, look like lists but aren't, so they have no saved views.

### Personalize pages (S75)

2. **Personalize a list.** Choose **Settings** (the gear) > **Personalize**: the *Personalizing* banner appears. On the **Customers** list, **+ Field** opens the *Add Field to Page* pane. Drag **Credit Limit (LCY)** next to the name, hide a column you don't use, and choose **Freeze Pane** on the name column, so the number and the name stay on the left when you scroll. Choose **Done**.
3. **Personalize a card.** On the **Customer Card**, lock editing on the credit limit (**Lock editing** prevents changing the value) and set **Exclude from quick entry** on a field (pressing Enter skips it). Done: the card behaves differently, but only for you, on all your Role Centers.
4. **Clear it, carefully.** Open **Personalize** on the Customer Card again and choose **Clear personalization**. There are four options: only the navigation menu, only actions, only fields and columns, or all. Learn's caution: clearing personalization can't be undone. Clear all on the Customer Card: the credit limit is editable again, and your Customers list keeps its changes. You can't personalize a page in analysis mode: switching to personalizing turns analysis mode off.

### Customize pages for a role (S69)

5. **Copy a profile.** Search for **Profiles (Roles)**. Select the **ACCOUNTANT** profile and choose **Copy Profile**: profile ID **CONTOSO AP CLERK**, caption *Contoso AP Clerk*. A copy also takes the page customizations, both those made in the client and those from extensions. On the new profile card, read the four settings: *Enabled*, *Use as default profile*, *Disable personalization* and *Show in Role Explorer*. Assigning a Role Center to a profile doesn't give anyone permission to open its pages (episode 4 assigns this profile to a user).
6. **Customize the Vendor Card.** On the profile card, **Customize pages** opens Business Central in a new tab with the *Customizing* banner for this profile: the same functions as personalizing, but the result belongs to the role. Open the Vendor Card of **Contoso Paper Mill**. Add one field with **+ Field**: adding a table field that isn't on the page object needs the *D365 PROFILE MGT* permission set (execute on system object 9026, *Add table field to page*). Hide two fields an accounts payable clerk doesn't need, and lock editing on **Vendor Posting Group**: a field that a profile admin locks can't be unlocked by the user. Close the tab, and on the profile card turn on **Disable personalization**, so users of this role work with exactly this layout.
7. **Designer, in a sandbox (optional).** In a sandbox, open the Customer Card: the settings menu offers **Design**, and the *Designer* banner appears. Add a field to the *General* FastTab from the field list. When you stop designing, Business Central asks you to save: saving creates an extension, with a name and a publisher. **Extension Management** lists it; download its AL code or uninstall it (uninstall it). In your production environment, the same menu has no *Design* entry.

### Filter, save views and find entries (S70, S71)

8. **Search versus filter.** Search (**F3**) looks across the visible fields and ignores case: *cafe* finds both Contoso cafes. Filtering works field by field, on any field in the table, and it's exact, including case. Open the filter pane (**Shift+F3**):
   - Name `*Cafe*` finds two customers; `*cafe*` finds none; `@*cafe*` ignores case again.
   - City `Lisbon|Porto` means either or.
   - Credit limit `>=20000` leaves three customers.
9. **Filter totals.** The third section of the filter pane, *Filter totals by*, doesn't remove rows: it changes calculated amounts. A date filter up to 14 January makes *Balance Due* show only Contoso Law Partners, whose opening invoice is due that day.
10. **Save a view.** On the customer ledger entries, filter open entries with a remaining amount over 1,000: the opening balances of the dental clinic and the law firm remain. Choose the save view icon in the filter pane and name the view *Open over 1000*. Leave the page and come back: the view is under *Views* at the top of the filter pane, on any device you sign in to. Search text isn't saved with a view; only filters are. Views exist only on list pages, not in list parts, lookups or lists shown as dialogs.
11. **Find entries.** Select the dental clinic's opening balance and press **Ctrl+Alt+Q** (pages with posted documents or entries also have a **Find entries** action). The *Find Entries* page collects everything related by document number and posting date: the customer ledger entry, the detailed entry and the G/L entries on both sides. Open the G/L entries line. From the item ledger entries, the opening stock document shows its value entries and, because automatic cost posting is on, its G/L entries. At the top of the page, *Search by* looks for documents, business contacts or item references such as serial and lot numbers: enter the vendor opening balance's number and choose **Find**.

### Inspect pages (S72)

12. **Page inspection.** Press **Ctrl+Alt+F1**, or **Help and Support** > **Inspect pages and data**. The *Page Inspection* pane shows the page, its source table and every field of the selected record, including fields that aren't on the page: find the credit limit. The **Extensions** tab shows which extensions change the page, and **Page Filters** shows the filters behind it. Select the FactBox, and the pane switches to that part. On the Customers list, the page field ends with *(List)*, which is how Learn says to check whether a page supports saved views.

### Excel and analysis mode (S73, S74)

13. **Open in Excel.** On the Customers list filtered to Lisbon, choose **Share** > **Open in Excel**. With OneDrive for system features, Business Central copies the workbook to OneDrive and opens it in Excel for the web, with the page's rows and columns: the four Lisbon customers. Whatever you change stays in the workbook: there's no publish.
14. **Edit in Excel.** Same filtered list, **Share** > **Edit in Excel**. The first time, trust the add-in (it installs from the Office Store) and sign in to Business Central in the add-in pane. Give three Lisbon customers new, invented phone numbers and choose **Publish** in the add-in pane. Back in Business Central, the Customers list shows the new numbers. **Refresh** in the pane gets the latest data. The add-in reads and writes through the page's web service.
15. **Analysis mode.** On the Customers list, choose **Enter analysis mode**: the analysis bar replaces the action bar, and the columns pane opens. *Row groups* take non-numeric fields such as text and dates; *Values* take numbers that can be added. Drag **City** into row groups and **Credit Limit (LCY)** into values: Lisbon's four customers have 52,000 euros of credit limit, and the total is 130,000. Select a few cells: the summary bar shows their sum and count. The data respects the list's filters and views.
16. **A pivot of open receivables.** On the customer ledger entries, enter analysis mode, remove all columns and turn on **Pivot mode**, which adds the *Column labels* area. Put the customer name in row groups, the remaining amount in values and the due date's month in column labels: date fields come with a year, quarter and month hierarchy. Rename the view *Aged accounts by month*. The **+** adds another analysis view, and each view's menu offers rename, duplicate, delete and **Copy link**, which shares the analysis with colleagues who have access to the company and the data. The views stay until you delete them, and only you see them.

## Checks

- Your Customers list keeps the credit limit column and the freeze pane; the Customer Card has no personalization left.
- The profile CONTOSO AP CLERK has a customized Vendor Card and *Disable personalization* on.
- The customer ledger entries show the view *Open over 1000* and the analysis view *Aged accounts by month*.
- The three customers' new phone numbers are in Business Central.
- Quick check (our own questions):
  - Which shortcut opens Find Entries from almost any page? **Ctrl+Alt+Q**.
  - A profile administrator locked a field on a customized page. Can a user of that profile unlock it? No: users can unlock only the fields they locked themselves.
  - In analysis mode, which area accepts only fields with numbers that can be added together? *Values*.

## Reference tables

### Who changes it, who sees it

| Layer | Who changes it | Who sees it | Where |
|---|---|---|---|
| Personalize | Any user, unless the profile disables personalization | That user, on all their Role Centers | **Settings** > **Personalize** |
| Customize | An admin with *D365 PROFILE MGT* (table fields: object 9026) | Every user of the profile (role) | Profile > **Customize pages** |
| Design | A developer, in a sandbox | All users | Designer: a new extension (download the AL code) |

Personalizing and customizing use the same banner; Designer's result is AL code. Designer facts from Learn: it's only available in a sandbox; changes apply to all users immediately; every design session is effectively a new extension; and Designer extensions are removed when the sandbox is updated or relocated, so download the source often and don't treat the sandbox as source control. Saved views are stored as personalization, so clearing all personalization on a list removes your views too.

### Filter expressions worth knowing

| Expression | Meaning |
|---|---|
| `C1010..C1040` | An interval (from..to); `..2500` means up to and including |
| `C1010\|C1030` | Either/or |
| `<>Lisbon` | Not equal to |
| `>1000`, `>=20000` | Greater than (or equal) |
| `*Cafe*` | Contains, case-sensitive |
| `@*cafe*` | Contains, any case |
| `''` | An empty field |
| `%me`, `%user` | Records assigned to you (user ID fields) |
| `%mycustomers` | Customers in *My Customers* on your Role Center |
| `-1W..today` | A date expression: a saved view keeps the expression, not the dates |

### Open in Excel or Edit in Excel?

| Action | What happens |
|---|---|
| Open in Excel | A workbook; your changes stay in Excel |
| Edit in Excel | The Business Central add-in publishes changes back |

Both are under **Share** on list pages, and both respect the page's filters. With OneDrive for system features, both copy the file to OneDrive and open it in Excel for the web. Permission sets: *EDIT IN EXCEL - VIEW*, *EDIT IN EXCEL-ADMIN* and *EXCEL EXPORT ACTION*. The add-in works in Excel for the web and Excel for Windows; on-premises, an administrator sets it up first.

### Permissions behind the features

| Feature | Needs |
|---|---|
| Full page inspection (table fields, extensions, page filters) | Execute on system object 5330 (*Tools, Zoom*), for example with *TROUBLESHOOT TOOLS*; the extensions tab also needs read on two system tables. Without it: basic page and source details only |
| Analysis mode (version 23 and later) | *DATA ANALYSIS - EXEC*, or execute on system object 9640 (*Allow data analysis mode*) |
| Fields from related tables in analysis mode (from version 26.2) | The *ADD RELATED FIELDS* permission set |

Analysis mode doesn't support lists with indentation, such as the chart of accounts. Above 100,000 rows some features are limited, and you must filter before exporting to Excel. Online, Copilot's analysis assist can help you start an analysis.

### Exam traps

- A change must reach everyone in a role: customize the profile, not personalization, and not Designer unless every user should see it.
- Filters are exact and case-sensitive, search isn't; the `@` makes a filter ignore case.
- Views exist on list pages only, and search text isn't saved with them.
- Open in Excel can't publish changes; Edit in Excel can, through the add-in.
- Page inspection shows only basic details? Look at the user's permissions, not at the page.

## Microsoft Learn pages used

- [MB-800 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-800)
- Pages and profiles: [personalize your workspace](https://learn.microsoft.com/dynamics365/business-central/ui-personalization-user) · [manage personalization](https://learn.microsoft.com/dynamics365/business-central/ui-personalization-manage) · [profiles and roles](https://learn.microsoft.com/dynamics365/business-central/admin-users-profiles-roles) · [customizing overview](https://learn.microsoft.com/dynamics365/business-central/ui-customizing-overview) · [Designer](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-inclient-designer)
- Filters and entries: [filters](https://learn.microsoft.com/dynamics365/business-central/ui-enter-criteria-filters) · [saved views](https://learn.microsoft.com/dynamics365/business-central/ui-views) · [views FAQ](https://learn.microsoft.com/dynamics365/business-central/ui-views-faq) · [find entries](https://learn.microsoft.com/dynamics365/business-central/ui-find-entries) · [inspect pages](https://learn.microsoft.com/dynamics365/business-central/across-inspect-page)
- Excel and analysis: [work with Excel](https://learn.microsoft.com/dynamics365/business-central/across-work-with-excel) · [the Excel add-in](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/administration/configuring-excel-addin) · [data analysis mode](https://learn.microsoft.com/dynamics365/business-central/analysis-mode) · [OneDrive integration](https://learn.microsoft.com/dynamics365/business-central/admin-onedrive-integration)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
