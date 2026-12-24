# Email to Case: Record Rules, Resolution, Roles, Timeline

MB-230 Exam Prep, episode 2 of 12. Sub-skills 1.1.1 to 1.1.4. From an e-mail to a resolved case, in a Dynamics 365 Customer Service trial: a basic queue with its mailbox, a record creation and update rule, the activity monitor, the customizable resolve case dialog, a copied security role mapped to a persona, and the case timeline with highlights.

- **Series plan, episode list and coverage table:** [MB-230 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-230

## What is here

| Path | What |
|---|---|
| `src/emails/test-email.txt` | The fictional customer e-mail to send to the support queue: *Saddle clamp broke on a new City 3*, from Casey Morgan of Contoso Retail |

## Goal

Turn an incoming e-mail into a case with the right customer, in the right queue. Find out why when it doesn't happen. Then configure how a case is resolved, who may work it, and what its timeline shows.

## Prerequisites

- A Dynamics 365 Customer Service trial environment, and System Administrator in it. The episode's environment is called *MB230 Lab*, in the Europe region.
- A shared mailbox for support in your Microsoft 365 tenant, created by a tenant admin, for example *Contoso Bikes Support*. Approving its address for Dynamics 365 is an admin step.
- Your own Exchange Online mailbox, to send the test e-mail.
- Fictional data: at least the account **Contoso Retail** and the contact **Casey Morgan** (store manager) with your own e-mail address. Then the e-mail you send resolves to Casey. Create them yourself and own them, as you will own the queue.
- An unmanaged solution **MB230 Lab** with your own publisher (the series uses *Contoso Bikes*).

## Tasks

1. **Queue.** In the Copilot Service admin center, open *Customer support > Queues > Basic queues > Manage > New*. Create **Tier 1 Support**: public, with the shared mailbox address as incoming e-mail, and *Convert incoming email to activities* set to all e-mail messages. *Automatic work distribution* stays *No*, which makes it a basic queue.
2. **Mailbox.** In the Power Platform admin center, open *Settings > Email > Mailboxes*. The queue's mailbox must be approved. Then run *Test and Enable*: incoming and outgoing status should both show *Success*.
3. **Rule details.** Open *Case settings > Automatic record creation and update rules > Manage > New*. Create **Tier 1 email to case**: queue scope *track single queue*, queue Tier 1 Support, activity type e-mail. You can't switch a rule between single and multiple queue scope.
4. **Rule item.** Add one condition, *Not an automatic reply*: the subject doesn't begin with *Automatic reply*. A rule item needs at least one condition. The record to create is **Case**. Open the item's flow (named *ARC: <item name>*) and accept the connections.
5. **Advanced.** Read the settings: unknown senders, valid entitlement, and how long to wait after a connected case is resolved. Keep unknown senders off and wait one hour.
6. **Activate.** The rule's flow turns on with it, and the form becomes read-only. To change an active rule, deactivate it first.
7. **Send the e-mail.** From your mailbox, send `src/emails/test-email.txt` to the support address. A few minutes later, the case appears in Tier 1 Support with Casey Morgan as customer and e-mail as origin.
8. **Activity monitor.** On the customer support overview, open the activity monitor. Your e-mail is *Ready for Power Automate*. The other two states are *Failed* (read the reason and recommendation) and *Skipped*. After the hand-off, the flow run tells the rest.
9. **Resolve dialog.** Open *Case settings > Other settings > Manage*. Under *Resolve case dialog*, choose the **customizable** dialog.
10. **A new resolution value.** In the MB230 Lab solution, add the Case and Case Resolution tables without their components. On Case, add *Duplicate* to the status reason under the resolved state, and copy its value. On Case Resolution, add *Duplicate* to the resolution type with the same value. If the values differ, the dialog doesn't show them.
11. **The resolution form.** On the Case Resolution form, add *Billable time* together with *Total time*. Never add *Regarding*. Publish.
12. **Resolve.** On Casey's case, create a task (*call Casey back*) and leave it open, then resolve the case. The open-activity warning comes first.
13. **Role, persona and app.** In the Power Platform admin center, copy *Customer Service Representative* to **Contoso Seasonal Rep**. Under *User management > Role persona mapping*, add it to the *agent* persona. A copied role doesn't inherit a persona. On the apps page, give the role access to the Copilot Service workspace, using *Manage roles* on its tile.
14. **Timeline.** On the Case form *Case for multisession experience*, select the timeline. Show 15 records per page, with activities, notes and posts. Look at the card form for each activity type and at the sort date. Turn on timeline highlights at form level. That needs Copilot on in the app's settings and Dynamics 365 apps in the environment. Publish, then open the resolved case.

## Checks

- One e-mail made one case, in Tier 1 Support, with the right customer.
- The activity monitor shows the event as *Ready for Power Automate*.
- The resolve dialog shows *Duplicate* and *Billable time*.
- Contoso Seasonal Rep is mapped to the agent persona and can open the Copilot Service workspace.
- If no case appears, work through these checks in order:
  1. Is the e-mail in Dataverse? If not, check server-side sync, the mailbox and its approval.
  2. Is there an activity monitor event? If not, check the queue, that the rule is active, and the monitor options.
  3. Is the state *Skipped* or *Failed*? Read the reason and the recommendation.
  4. Is it *Ready for Power Automate*? Find the first failed action in the flow run.
  5. Did the flow succeed but there's still no case? It may be linked to an existing case.
- The gotcha: if a deactivated rule keeps creating cases, its *ARC:* flow is still on.

## Microsoft Learn pages used

- [MB-230 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-230)
- Queues and e-mail: [queues](https://learn.microsoft.com/dynamics365/customer-service/administer/set-up-queues-manage-activities-cases) · [connect to Exchange Online](https://learn.microsoft.com/power-platform/admin/connect-exchange-online) · [approve e-mail](https://learn.microsoft.com/power-platform/admin/associate-email-address) · [common e-mail errors](https://learn.microsoft.com/troubleshoot/dynamics-365/customer-service/email/common-email-error-messages)
- Record creation: [automatically create or update records](https://learn.microsoft.com/dynamics365/customer-service/administer/automatically-create-update-records) · [set up the rules](https://learn.microsoft.com/dynamics365/customer-service/administer/set-up-rules-to-automatically-create-or-update-records) · [activity monitor](https://learn.microsoft.com/dynamics365/customer-service/administer/manage-activity-arc) · [FAQ](https://learn.microsoft.com/dynamics365/customer-service/administer/arc-faqs) · [cases created after deactivation](https://learn.microsoft.com/troubleshoot/dynamics-365/customer-service/automatic-record-creation/cases-auto-generated-with-automatic-record-creation-deactivated)
- Resolution: [modify the resolve case dialog](https://learn.microsoft.com/dynamics365/customer-service/administer/modify-case-resolution-dialog) · [enhanced case management](https://learn.microsoft.com/dynamics365/customer-service/administer/add-enhanced-case-management) · [resolve, cancel or reassign](https://learn.microsoft.com/dynamics365/customer-service/use/customer-service-hub-user-guide-resolve-cancel-reassign-a-case) · [case configuration](https://learn.microsoft.com/dynamics365/customer-service/administer/case-enh-config)
- Roles and timeline: [role persona mapping](https://learn.microsoft.com/dynamics365/customer-service/administer/role-persona-mapping) · [create or edit a security role](https://learn.microsoft.com/power-platform/admin/create-edit-security-role) · [timeline control](https://learn.microsoft.com/power-apps/maker/model-driven-apps/set-up-timeline-control) · [timeline highlights](https://learn.microsoft.com/dynamics365/customer-service/use/use-timeline-highlights-with-generative-ai)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
