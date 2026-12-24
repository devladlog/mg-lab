# Mailboxes, Microsoft 365 and the Product Catalog

AB-210 Exam Prep, episode 3 of 14. This episode covers four objectives from group 1: 1.1.2 configure mailboxes, 1.1.7 configure Microsoft 365 functionality (Teams, SharePoint, OneNote, Outlook and OneDrive), 1.2.1 configure products and product families, and 1.2.2 create and manage price lists, including currencies. Copilot can only summarize the e-mails it can see, and an agent can only quote a product that's in the catalog, so this is the plumbing before the AI episodes. Several Microsoft 365 connections need a tenant administrator: for each one, the card says who can switch it on.

- **Series plan, episode list and coverage table:** [AB-210 Exam Prep](../../)
- **Lab kit (seed data and `check`):** [`lab/`](../../lab/)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-210

## What is here

| Path | What |
|---|---|
| `src/files/fabrikam-pilot-scope.txt` | A short, fictional scope document for the Fabrikam Logistics pilot, to upload to the opportunity's documents (task 9) |

## Goal

Get a mailbox approved and syncing, track an e-mail against a deal, and know which Microsoft 365 integrations depend on which (and who has to consent). Then build a small product catalog in the right order: units, a family with properties, products and a bundle, price lists in two currencies and a discount list.

## Prerequisites

- Your Dynamics 365 Sales trial from [episode 2](../02-sales-setup-security-data-bpfs/), with the System Administrator role, and the [lab kit](../../lab/) seeded (it creates the Fabrikam Logistics account and its open opportunities). `python src/scripts/ab210_lab.py check --episode 3` must report the seed as complete.
- An Exchange Online mailbox for your user, in the same tenant. For self-approval in task 2, your user principal name must match the mailbox's e-mail address. Otherwise a global or Exchange administrator approves it for you.
- For tasks 8 and 9: a SharePoint site in the same Microsoft 365 tenant that you can use for document management. Without one, open the wizard's first page and cancel.
- The environment's base currency is the euro (it's chosen when the environment is created). All prices and the exchange rate below are fictional.

## Tasks

### Mailboxes and Outlook

1. **Server profile and email settings.** In the environment's settings, open **Email** > **Server profiles**. *Microsoft Exchange Online* was created automatically, because Exchange Online is in the same tenant. It's the default profile for new mailboxes, with server-to-server authentication; Exchange in another tenant needs the OAuth cross-tenant option instead. Then open **Email** > **Email settings**: the synchronization methods (server profile, incoming e-mail, outgoing e-mail, and appointments, contacts and tasks) are all server-side synchronization. They apply to new users. For existing users, Learn's route is the mailboxes list: select them and apply the default email settings, which also tests and enables them. Look only: change nothing.
2. **Test and enable your own mailbox.** In **Email** > **Mailboxes** > **Active Mailboxes**, open your mailbox. There's no *Approve Email* button, and that's expected. Learn's four conditions for approving your own mailbox: your user principal name matches the mailbox's e-mail address; the setting that requires a privilege for self-approval is off (the default), or you hold the privilege to approve e-mail addresses; you have at least user-level write on the mailbox table; and it isn't a queue mailbox. Select **Test & Enable Mailbox**. After a minute, the results show success for incoming e-mail, outgoing e-mail, and appointments, contacts and tasks, and the e-mail address status is *Approved*.
3. **The Dynamics 365 App for Outlook.** In Sales Hub, open **Settings** > **Advanced Settings** > **Dynamics 365 App for Outlook**. Its first prerequisite is incoming e-mail synchronized through server-side synchronization, which task 2 enabled. Select your user and **Add App to Outlook**. Leave the option that adds the app automatically to every eligible user alone. It can take a few minutes to show up in Outlook.
4. **Track an e-mail.** Send yourself an e-mail titled *Fabrikam Logistics: sensor pilot follow-up*. In Outlook on the web, open it, open the Dynamics 365 pane, select **Track** and **Set regarding** the open Fabrikam Logistics opportunity. In Sales Hub, the opportunity's timeline shows the e-mail activity. Tracking feeds relationship analytics, Copilot's meeting preparation and the agents' context.

### Teams, SharePoint, OneNote and OneDrive

5. **Teams settings (look only).** Open the environment's Teams collaboration settings. Learn's defaults that are on: the Dynamics 365 app for Teams is installed for active users, links pasted in a Teams chat unfurl with the record's name and type, and sharing a record sends a Teams activity notification. Read the two experiences: basic collaboration and enhanced collaboration. Enhanced collaboration needs a tenant administrator's consent on behalf of the organization, so don't turn it on unless that's your decision to make.
6. **Basic or enhanced.** Basic: people pin a record or a view to a Teams channel from the Dynamics 365 app in Teams, with no special consent. Enhanced: they start collaboration from the record in Dynamics 365, with suggested channel members and the connected channels listed on the record. If users pin records before the tenant admin consents, they get an error about user sync. Showing Teams chats on a record's timeline goes further: Learn says only a global administrator can switch it on.
7. **The dependencies.** OneNote integration appears only after server-based SharePoint integration is on. Learn's troubleshooting page says Teams integration uses SharePoint integration in the background, so a broken SharePoint setup breaks Teams too.
8. **Server-based SharePoint integration.** Open **Settings** > **Integration** > **Document management settings** and enable server-based SharePoint integration, online. Enter your SharePoint site's URL, **Validate** and **Enable**. Learn checks that the site is valid and in the same Microsoft 365 tenant. Then select the tables that get document libraries, **Account** and **Opportunity**, with the folder structure based on Account, so each opportunity's documents sit under its customer. Once server-based integration is on, you can't go back to the old client-side integration: harmless in a trial, a one-time decision in production.
9. **Documents on the opportunity.** On the Fabrikam Logistics opportunity, open **Related** > **Documents**. The first visit creates the document location, a folder under the account's folder. Upload `src/files/fabrikam-pilot-scope.txt`: it's stored in SharePoint and shown in Sales. Permissions come from SharePoint, not from Dataverse. SharePoint documents are also a knowledge source for Copilot and the agents in later episodes.
10. **OneNote and OneDrive.** Read where they're switched on, in document management. The OneNote wizard lists only the tables already enabled for document management, and each record of those tables gets its own notebook. OneDrive for Business is enabled in the same settings area; then access is controlled per user by the OneDrive for Business privilege in their security role. The order: SharePoint first, then OneNote and OneDrive on top of it.

### The product catalog

11. **A second currency.** In **Settings** > **Business** > **Currencies**, the euro is the base currency, which Learn treats as fixed. Select **New**: currency type *System*, currency code **USD** (the name, symbol and precision fill in), conversion rate **1.08** USD per euro, a fixed lab rate. Every money value on a record in dollars is also stored in the base currency with this rate. The rate doesn't update by itself: someone, or a flow, has to maintain it.
12. **A unit group.** In Sales Hub, change the area to **App Settings** > **Product Catalog** > **Unit Groups** > **New**: **Devices**, with the primary unit **Each**. Add the unit **Box of 10**: quantity 10 of the base unit *Each*. Plan unit groups before products: changing a product's unit group later means revisiting its price list items too.
13. **A family with properties.** **Families and products** > **Add Family**: **Sensors**, product ID **FAM-SENS**. Add two properties: *Wireless protocol* (option set: Zigbee, Bluetooth LE, LoRaWAN; required) and *Battery life (months)* (whole number). The family is in the *Draft* state: while it's draft, you can change its properties freely. Once it's published, you revise it first and change the property with an overwrite. A child product can override an inherited property, for example to make it optional, but only while that property is still draft. Product families are supported only in the Sales Hub app.
14. **Products, then publish.** Under Sensors, add **Room occupancy sensor RS-200** (ID RS-200, unit group Devices, default unit Each, list price 129.00, protocol Zigbee, battery 36) and **Air quality sensor AQ-100** (ID AQ-100, Devices / Each, list price 189.00). **Publish Hierarchy** on the family: the family and its products become active together, and only published products can be sold. Then add **Booking panel BP-10** without a family (Devices / Each, 349.00) and look at its state. The setting *Create products in active state* (**System Settings** > **Sales**) applies only to products without a parent family.
15. **A bundle.** Add the bundle **Meeting room starter kit** (Devices / Each) with the bundle products RS-200 × 4 and BP-10 × 1. A bundle is sold as one line but lists its parts. Publish it.
16. **Two price lists.** **Price Lists** > **New**: **Contoso EUR 2027**, currency Euro, from 1 January to 31 December 2027. Add the price list items:

    | Product | Unit | Pricing method | Amount |
    |---|---|---|---|
    | RS-200 | Each | Currency amount | 129.00 |
    | RS-200 | Box of 10 | Currency amount | 1,190.00 |
    | AQ-100 | Each | Percent of list | 100% |
    | BP-10 | Each | Currency amount | 349.00 |
    | Meeting room starter kit | Each | Currency amount | 799.00 |

    Then **Contoso USD 2027**, currency US Dollar: RS-200 Each 139.00, AQ-100 Each percent of list 105%, BP-10 Each 379.00. Finally, open the RS-200 product and set its default price list to Contoso EUR 2027: Sales falls back to it when a record has no price list.
17. **A volume discount.** **Discount Lists** > **New**: **Volume sensors**, type *Percentage*, currency Euro. Add the discounts 10 to 49: 5%, and 50 to 999: 10%. Attach it to one price list item: RS-200 Each in Contoso EUR 2027. The discount depends on the price list, not on the product alone: a deal in dollars won't get it unless the dollar list has one too.
18. **The currency gotcha.** Open a seeded, open Fabrikam Logistics opportunity (currency Euro) and set its price list to **Contoso USD 2027**. Sales refuses: a price list's currency must match the currency of the record. Choose **Contoso EUR 2027** and save. Quotes, orders and invoices inherit the opportunity's price list, so the same rule applies to them. For dollar deals, change the record's currency before you add products, not after.

## Checks

- Your mailbox shows *Approved*, and the test results are *Success* for incoming e-mail, outgoing e-mail, and appointments, contacts and tasks.
- The Fabrikam Logistics opportunity's timeline shows the tracked e-mail, and its **Documents** tab shows the pilot scope file (if you enabled SharePoint).
- The family Sensors and its two products are *Active*; the bundle is published.
- Contoso EUR 2027 has five items and Contoso USD 2027 has three; RS-200 Each in the euro list has the discount list Volume sensors.
- On a euro opportunity, the dollar price list is refused.
- Quick check:
  - A seller's mailbox shows no *Approve Email* button. Can they approve it? Yes, with **Test & Enable Mailbox**, if their UPN matches the mailbox address and the other three conditions hold.
  - Who can give someone the Delegated Mailbox Approver role? Only a global or Exchange administrator.
  - Can you move the catalog to production in a solution? No: products and price lists are data. Use the Configuration Migration tool.

## Reference tables

### Who approves which mailbox

| Mailbox | Who can approve |
|---|---|
| Your own | You, through **Test & Enable Mailbox**, when the four conditions hold |
| Anyone else's | The privilege to approve e-mail addresses for users or queues, plus one of: a Microsoft 365 global administrator with System Administrator; an Exchange administrator with System Administrator; or a user with the **Delegated Mailbox Approver** role and System Administrator |

The Delegated Mailbox Approver role lets someone approve mailboxes without being an Exchange admin. Only a global or Exchange admin can assign it, it's assigned per environment, and it can't be given to a team. Shared and queue mailboxes always go through this route.

### Ways e-mail gets tracked

| Way | What it does |
|---|---|
| Personal options | Each user decides which incoming e-mail server-side synchronization tracks automatically |
| Tracked Exchange folders | Drag a message into a tracked folder; with a regarding record, every message in it links to that account or opportunity. Works in Outlook on the web and on mobile, and with inbox rules |
| Sent items | Messages sent straight from Outlook aren't tracked by default; an administrator can change that with an organization setting |
| The add-in | Track and set regarding, one message at a time |

### Pricing methods

| Method | Starts from |
|---|---|
| Currency amount | A fixed amount; ignores the list price |
| Percent of list | The product's list price |
| Markup or margin, percent of current cost | The product's current cost, with a rounding policy |
| Markup or margin, percent of standard cost | The product's standard cost, with a rounding policy |

### Moving the catalog to production

Use the Configuration Migration tool, not a solution. The schema includes products and product relationships, properties with their associations and options, units and unit groups, price lists and their items, currencies, discounts, and territories and connections if you use default price lists per territory. Only active and retired products are transferred, and bundles aren't transferred at all.

### Exam lens

- Self-approval: the UPN matches, then **Test & Enable Mailbox**.
- Delegated Mailbox Approver: only a global or Exchange admin assigns it.
- Enhanced Teams collaboration needs tenant-admin consent; basic doesn't.
- Server-based SharePoint can't be undone, and OneNote needs it first.
- Products start as draft and must be published; families publish their children; the active-state setting applies only to products without a family.
- A price list's currency must equal the record's currency.

## Microsoft Learn pages used

- [AB-210 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-210)
- Mailboxes and Outlook: [connect to Exchange Online](https://learn.microsoft.com/power-platform/admin/connect-exchange-online) · [configure e-mail](https://learn.microsoft.com/dynamics365/sales/configure-email) · [tracked Exchange folders](https://learn.microsoft.com/power-platform/admin/track-outlook-email-by-moving-it-tracked-exchange-folder) · [track sent items](https://learn.microsoft.com/power-platform/admin/track-sent-folder-items) · [deploy the Dynamics 365 App for Outlook](https://learn.microsoft.com/dynamics365/outlook-app/deploy-dynamics-365-app-for-outlook)
- Microsoft 365: [Teams integration troubleshooting](https://learn.microsoft.com/dynamics365/teams-integration/teams-troubleshoot) · [collaboration settings](https://learn.microsoft.com/power-platform/admin/settings-collaboration) · [SharePoint Online](https://learn.microsoft.com/power-platform/admin/set-up-dynamics-365-online-to-use-sharepoint-online) · [document management for specific tables](https://learn.microsoft.com/power-platform/admin/enable-sharepoint-document-management-specific-entities) · [OneNote](https://learn.microsoft.com/power-platform/admin/set-up-onenote-integration-in-dynamics-365) · [OneDrive for Business](https://learn.microsoft.com/power-platform/admin/enable-onedrive-for-business)
- Catalog: [families, products, bundles and properties](https://learn.microsoft.com/dynamics365/sales/developer/create-manage-product-families-products-bundles-product-properties) · [publish a product or bundle](https://learn.microsoft.com/dynamics365/sales/publish-product-bundle-make-available-selling) · [Sales tab of system settings](https://learn.microsoft.com/power-platform/admin/system-settings-dialog-box-sales-tab) · [move the catalog](https://learn.microsoft.com/power-platform/admin/manage-product-catalog-configuration) · [price lists and items](https://learn.microsoft.com/dynamics365/sales/create-price-lists-price-list-items-define-pricing-products) · [pricing methods](https://learn.microsoft.com/dynamics365/sales/developer/product-pricing-methods) · [price calculation](https://learn.microsoft.com/dynamics365/sales/price-calculation-opportunity-quote-order-invoice-records) · [multiple currencies](https://learn.microsoft.com/power-platform/admin/manage-transactions-with-multiple-currencies)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data and prices are fictional (Contoso).
