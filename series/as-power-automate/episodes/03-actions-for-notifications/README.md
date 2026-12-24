# Actions for Notifications: Email, Teams and Approvals

DEVLADLOG Applied Skills: Power Automate, episode 3. Group 2 of the study guide is two lines long: **B1** create appropriate actions and **B2** configure actions. This episode also covers two topics from the learning path, approvals and flows that use information about a user, and **A4** (a recurrence) again. You build the notification half of the series' flows. That means one email with a table instead of one per row, a daily digest from Dataverse, a Teams message from the Flow bot, a personal email built from the requester's profile, and an approval whose answer changes the request. Plus one action to stop using.

- **Series plan, task list and coverage table:** [Applied Skills: Power Automate](../../)
- **Lab kit:** [`lab/`](../../lab/)
- **Official study guide:** https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002

## What is here

| Path | What |
|---|---|
| `src/expressions.md` | The inputs of both digests, written out, and four expressions worth knowing for notifications |

## Goal

Pick the right action for each reader: an inbox for a record, a chat for a quick alert, an approval for a decision. Configure every action fully, including its settings tab. Then test each notification with a real run and read it as the recipient would.

## Prerequisites

- Episode 2's flows in your lab solution, in particular *ASPA02 Weekday stock check* (it already filters and counts the low stock items) and *ASPA02 New equipment request*, the list *ASPA Equipment requests*, and the test purchase request left in *Submitted*. If you start here, build those two flows from [episode 2](../02-create-triggers/) first.
- Turn off *ASPA02 Request receipt* (episode 2's template flow), so new items don't send its receipt too.
- Your own mailbox and Teams, and connections for Microsoft Teams, Office 365 Users, Office 365 Outlook, SharePoint, Approvals and Dataverse.
- The purchase request table and the model-driven app *Contoso Buy* from the [Power Platform build-along](../../../power-platform-build/).
- Approvals: the first time the Approvals connector runs in a non-default environment, the system provisions a database, and the user who runs that first approval flow needs an administrator role in the environment. It can take a few minutes, so run one approval before you practise.

## Tasks

### Pick the right action (B1)

1. **Four ways to tell someone.**
   - Email: Office 365 Outlook, *Send an email (V2)*, for anything that should land in an inbox and stay there.
   - Teams: *Post message in a chat or channel*, when people work in Teams and a short message is enough.
   - Approvals: *Start and wait for an approval*, when you need a decision back.
   - A push to a phone: don't. Learn's important changes page says the Power Automate mobile app for iOS and Android is deprecated from 31 August 2026 and no longer receives the push notifications that *Send me a mobile notification* sends. Existing flows keep running, so a flow with that action doesn't fail: it notifies nobody. Replace it with Teams or *Send an email (V2)*. Approvals keep working through Teams, Outlook and the portal.

### One email with a table

2. **Build the low stock digest.** Edit *ASPA02 Weekday stock check*. After the filter and the count, add three actions (the inputs are in `src/expressions.md`):
   - **Select**, named *Shape low stock*: from the body of *Filter low stock*, map SKU, Item, Site, On hand and Reorder level. Learn's data operations guidance says Select also reduces the payload you send on.
   - **Create HTML table**, named *Low stock table*: from the output of *Shape low stock*, columns *Automatic*.
   - **Send an email (V2)**, named *Email low stock digest*: to you, the subject `ASPA low stock: <Low stock count> items below reorder level`, and the table's output as the body. Under **Show all**, set **Importance** to *High*.

   Name every action before anything refers to it. Publish.
3. **Test it.** **Test** > **Manually** > **Run flow**. Every step is green, and one email arrives: *ASPA low stock: 85 items below reorder level*, high importance, with a table of 85 rows. If the table shows up as raw tags, check that the email body is treated as HTML.
4. **Why not one email per row?** An email inside an *Apply to each* over the rows sends one email per row: 85 emails. Learn's guidance on platform limits adds the cost side: every trigger and action counts as a request, including those inside a loop, and it recommends Select and Filter array instead of loops when you're only reshaping data.

### A daily digest from Dataverse

5. **Build it.** In your solution, create the scheduled flow **ASPA03 Submitted requests digest**: starting tomorrow at 08:00, repeating every day. In the Recurrence, set the time zone to Lisbon, *At these hours* 8 and *At these minutes* 0. Add Dataverse **List rows** named *Submitted requests*: table *Purchase requests*, select columns `cpr_requestnumber,cpr_title,createdon`, filter rows `cpr_status eq 726060001` (use your own choice value for *Submitted*). Then a Select with three columns and a readable date from `formatDateTime`, a Create HTML table, and an email whose subject counts the rows. Publish.
6. **Associate it with the app.** The flow reads Dataverse on a schedule in support of *Contoso Buy*, so on its details page open **Associated apps and flows** > **Add association**, choose *Contoso Buy* and save. Learn's association page covers automated and scheduled flows.
7. **Test it now.** **Test** > **Manually** > **Run flow**: *List rows* returns only submitted requests, and the email arrives with a small table that includes the test request from episode 2.

### Teams from the Flow bot

8. **Post a message.** Edit *ASPA02 New equipment request*. After the summary, add Microsoft Teams **Post message in a chat or channel**, named **Tell Lab Admin in Teams**, as in the video (it posts the alert to the lab owner in Teams; in your tenant, that's you): **Post as** *Flow bot*, **Post in** *Chat with Flow bot*, the recipient you, and a message with the title, the category, the quantity, the site and the trigger's *Link to item*, so the reader can open the request in one click. Publish.
9. **Test it.** **Test** > **Manually**, and add the item *ASPA Safety glasses* (Safety and PPE, 12, Lisbon). In Teams, the **Workflows** chat has a message from the Flow bot. Select the link: the list item opens.

### A personal email from the user's profile

10. **Get the requester.** In the same flow, add Office 365 Users **Get user profile (V2)**, named *Get requester*, with the trigger's *Created By Email* as the user. Then **Send an email (V2)**, named *Email the requester*: to the *Mail* from *Get requester*, the subject `We received your request: <Title>`, and a body that starts with *Dear* and the display name. The **To** box searches the directory by default, so switch it to dynamic content for a value from an earlier step. Publish.
11. **Test it.** Add *ASPA Ear plugs box of 200* (Safety and PPE, 10, Porto). In the run, *Get requester* returned your profile, so the email greets you by your display name. In a real tenant it greets whoever created the item, and the same pattern gets a manager, a department or an office location.
12. **Configure it well (B2).** Open *Get requester*'s **Settings** tab and read its four sections: **General** (the action timeout), **Networking** (the retry policy: the default is exponential), **Run after** (episode 4) and **Security**. A user profile is personal data, so turn on **Secure outputs**. Add a note to the step: *Requester profile for the personal email*. Publish, then add *ASPA Safety helmets size M* (8, Lisbon): in the run view, *Get requester*'s outputs are hidden, and the email that used them still went out.

### An approval whose outcome changes the request

13. **Build it.** Create the automated flow **ASPA03 Request approval** with SharePoint *When an item is created* on *ASPA Equipment requests*. Add **Start and wait for an approval**, named *Approve request*: type *Approve/Reject - First to respond*, the title `Approve request: <Title>`, assigned to you, details with the category, quantity and site, the item link and its description. Add a **Condition**: *Outcome* is equal to *Approve*. If yes, SharePoint **Update item** sets the status to *Approved*; if no, to *Rejected*. After the condition, send an email with the outcome and the approver's comments. The comments come from a list of responses, so the designer wraps that part in an *Apply to each*; with *First to respond* there's one response. Publish.
14. **Approve it from the portal.** Add *ASPA Gas detector refill kit* (Safety and PPE, 2, Porto). In Power Automate, open **Approvals** > **Received**, approve with the comment *Approved for the Porto crew* and confirm. The condition took the true branch, and the item's status is *Approved*. The outcome email has the comment.
15. **Reject it from Teams.** Add *ASPA Ladder 5 m fibreglass* (Tools, 1, Porto) and answer in Teams, where approvals can be answered from an adaptive card: reject with the comment *Use the 3 m ladder in stock*. The run takes the false branch, and the status is *Rejected*. Two runs, two branches, each one checked.

### The gotcha

16. **Find the action, don't add it.** In *ASPA02 New equipment request*, add an action and search for *mobile notification*. *Send me a mobile notification* can still show up, and nothing stops you adding it. Close the panel without adding it.

## Checks

- One low stock email with 85 rows, high importance; not 85 emails.
- *ASPA03 Submitted requests digest* runs daily at 08:00 Lisbon time, is associated with *Contoso Buy*, and its test run sent one email.
- The Flow bot's message in the **Workflows** chat opens the list item.
- *Email the requester* greets by display name, and *Get requester*'s outputs are hidden in the run view.
- *ASPA03 Request approval* has one run on each branch, and the two items are *Approved* and *Rejected*.
- Quick check:
  - A flow emails one person per low stock row. What do you change? Replace the loop with Select and Create HTML table, then send one email.
  - Who posts the Teams message when *Post as* is *User*? The user signed in to the flow's Teams connection, generally its owner, so it looks as if that person wrote it.
  - An approval nobody answers: what happens after 30 days? The run times out, and the pending steps with it. Episode 4 handles that with *run after*.

## Reference tables

### Who posts the Teams message

| Post as | The message comes from |
|---|---|
| Flow bot | A generic sender, not tied to a person: suits notifications |
| User | The user signed in to the Teams connection, generally the flow's owner |
| A Copilot Studio agent | A specific agent |

**Post in** decides where: a channel, an existing group chat, or a direct chat with the Flow bot, which is where a personal alert belongs.

### Approval types

| Type | How it decides |
|---|---|
| Approve/Reject - Everyone must approve | All approvers must approve |
| Approve/Reject - First to respond | The first answer decides |
| Custom responses - Wait for all responses | Your own options; everyone answers |
| Custom responses - Wait for one response | Your own options; the first answer decides |
| Sequential approval | Approvers answer one at a time, in order |

The Approvals connector is a standard connector, and Learn's licensing FAQ says people who respond to approval requests don't need a premium licence. Approvers can answer from an Outlook email, a Teams adaptive card or the Power Automate portal. A run can last 30 days, including steps waiting for an approval; after that, the pending steps time out.

### What *configure actions* really means

- Name every action before other steps use it, so expressions read like sentences.
- Add a note to any step whose purpose isn't obvious: Learn's designer page recommends action notes.
- Use dynamic content for plain values and expressions for logic, a format or a default.
- Open the **Settings** tab: timeout, retry policy, run after, and secure inputs and outputs.

### A notification checklist

- Choose the channel by what the reader needs: an inbox for a record, a chat for a quick alert, an approval for a decision.
- Send one message with a table, never one per row.
- Name your actions, add notes, and secure outputs that carry personal data.
- Test, then read the message as the recipient would, on the device they'd use.

## Microsoft Learn pages used

- [APL-7002 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002)
- Actions and data: [data operations](https://learn.microsoft.com/power-automate/data-operations) · [use data operations](https://learn.microsoft.com/power-automate/guidance/coding-guidelines/use-data-operations) · [understand platform limits](https://learn.microsoft.com/power-automate/guidance/coding-guidelines/understand-limits) · [guided project: send automated emails](https://learn.microsoft.com/training/modules/create-manage-automated-processes-with-power-automate/3-exercise-build-flow-send-automated-emails) · [the designer](https://learn.microsoft.com/power-automate/flows-designer) · [limits and configuration](https://learn.microsoft.com/power-automate/limits-and-config)
- Teams and mobile: [send a message in Teams](https://learn.microsoft.com/power-automate/teams/send-a-message-in-teams) · [mobile app deprecation](https://learn.microsoft.com/power-platform/important-changes-coming#deprecation-of-the-power-automate-mobile-app) · [mobile overview](https://learn.microsoft.com/power-automate/mobile/overview-mobile)
- Approvals and users: [get started with approvals](https://learn.microsoft.com/power-automate/get-started-approvals) · [modern approvals](https://learn.microsoft.com/power-automate/modern-approvals) · [licensing FAQ](https://learn.microsoft.com/power-platform/admin/power-automate-licensing/faqs) · [manage user information](https://learn.microsoft.com/training/modules/manage-user-information/) · [associate a flow with an app](https://learn.microsoft.com/power-automate/associate-flow-to-app)

This series isn't affiliated with or endorsed by Microsoft. All lab data is fictional (Contoso).
