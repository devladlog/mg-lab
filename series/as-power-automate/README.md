# DEVLADLOG Applied Skills: Create and Manage Automated Processes by Using Power Automate

A six-episode prep series for the Microsoft Applied Skills assessment **Create and manage automated processes by using Power Automate** (PL-7002, study guide APL-7002): a 45-minute lab in a live environment, with the tasks delivered as emails. Episode 1 explains the assessment from Microsoft Learn's own pages; episodes 2 to 5 build every task of the study guide step by step; episode 6 is a full timed practice run on an original scenario.

- **Credential:** https://learn.microsoft.com/credentials/applied-skills/create-and-manage-automated-processes-with-power-automate/
- **Study guide:** https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002
- **Learning path:** [Create and manage automated processes by using Power Automate](https://learn.microsoft.com/training/paths/create-manage-automated-processes-by-using-power-automate/)
- **Lab script and practice material:** [lab/](lab/)
- **Videos:** https://www.devladlog.com/videos/ · [YouTube](https://www.youtube.com/@momentogalatico?sub_confirmation=1)

## Who it's for

Makers, business users and Power Platform admins preparing for the assessment, and anyone who wants solid cloud flow basics: triggers, notifications, conditions, run after and testing.

## The assessment at a glance

| | |
|---|---|
| Credential | Microsoft Applied Skills: Create and manage automated processes by using Power Automate (intermediate) |
| Format | A lab: a virtual machine connected to a live environment; requirements arrive as emails in a simulated inbox; any method or tool unless the email says otherwise |
| Time | 45 minutes; an extension pop-up appears when fewer than 10 minutes remain; no save-and-come-back; reconnect within 15 minutes if the connection drops |
| Scoring | In most cases one point per task, scored on the result, not on the path; the pass mark depends on the lab; the report shows pass or fail and a chart per skill area |
| Retakes | 72 hours after your last attempt; a launched or cancelled lab counts as an attempt |
| Expiry | Applied Skills credentials don't expire |
| Rules | The candidate agreement forbids sharing, recording or summarizing assessment content, using AI in any way during the assessment, and braindump material |

## The eleven tasks and the episodes

The IDs are ours; the study guide publishes no weights.

| # | Task (Learn wording) | Episodes |
|---|---|---|
| | **Create triggers** | |
| A1 | Design a cloud flow by using a template | 2, 6 |
| A2 | Select an appropriate type of trigger | 1, 2, 6 |
| A3 | Upload a data source | 2, 6 |
| A4 | Create a recurrence trigger | 2, 3, 6 |
| A5 | Create an automated trigger | 2, 4, 6 |
| | **Create and configure actions for notifications** | |
| B1 | Create appropriate actions | 3, 4, 6 |
| B2 | Configure actions | 3, 4, 6 |
| | **Implement conditional logic** | |
| C1 | Configure conditions on when a trigger should run | 2, 3, 4, 6 |
| C2 | Configure conditions on when actions should run | 4, 6 |
| C3 | Configure run-after settings for an action | 4, 6 |
| C4 | Run a test execution for a cloud flow | 4, 5, 6 |

The learning path also covers approvals (episodes 3 and 4), sharing (5), troubleshooting and monitoring (5), and flows for user information and input (3, 5).

## Episodes

| # | Episode | Materials |
|---|---|---|
| 1 | The assessment explained: format, tasks and the lab | [task card](episodes/01-the-assessment-explained/) · [lab script](lab/) |
| 2 | Create triggers: templates, data sources, recurrence, automated | [task card](episodes/02-create-triggers/) |
| 3 | Actions for notifications: email, Teams and approvals | [task card and expressions](episodes/03-actions-for-notifications/) |
| 4 | Conditional logic: trigger conditions, conditions and run after | coming |
| 5 | Test, troubleshoot and share cloud flows | coming |
| 6 | Full timed practice run: 12 tasks in 45 minutes | [practice inbox](lab/src/practice/inbox.html) |

## Where to practise

- Microsoft 365 licences cover the standard connectors; a Power Automate trial gives you 90 days with premium connectors.
- New developer environments can't be created since 15 November 2026: use a sandbox or a standard trial environment.
- Before the day: run the Lab Orientation and Connectivity Check, allow third-party cookies in your browser, and use a laptop or desktop at 1024 by 768 or more.

## The lab we build

Ours, not Microsoft's: everything lives in one unmanaged solution in a development environment, on the fictional Contoso Procure data of the Power Platform build-along ([1B](../power-platform-build/episodes/01b-dataverse-model-real-data/)), plus a SharePoint site, OneDrive and a mailbox. Every flow, list, library and file starts with **ASPA**, so the [lab script](lab/) can check and remove exactly those things and nothing else. One account does everything: when a scenario has a requester or an approver, that account plays the person.

## Rules of this series

- We never show, rebuild or summarize the real assessment lab, and we never claim to know what comes up: every scenario is our own, and every flow is built step by step in the designer.
- Not affiliated with or endorsed by Microsoft. All data is fictional (Contoso).
