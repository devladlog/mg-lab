# Contact Center Setup: Workspace, Users, Roles, Capacity

AB-250 Exam Prep, episode 2 of 16. It covers six skill bullets of *Deploy Dynamics 365 Contact Center* (15–20%):

- 1.1.1 Configure the Copilot Service workspace;
- 1.2.4 Manage an omnichannel environment;
- 1.3.1 to 1.3.4: configure user settings, create user accounts, manage security roles (including custom roles and personas), and manage capacity profiles.

In this episode Contoso Care goes from an empty trial to a staffed contact center. The gotcha: a custom role works for Contact Center only once it's mapped to a persona, and mapping a persona doesn't give anyone access to the app.

- **Series plan, episode list and coverage table:** [AB-250 Exam Prep](../../)
- **Seed script and fictional data:** [AB-250 lab](../../lab/)
- **Previous episode:** [AB-250 explained](../01-ab-250-explained/)

## Goal

Set up your own Contact Center trial the way the rest of the series needs it:

- a lab solution;
- fictional customers;
- five representatives with licences, roles and bookable resources;
- a custom role on the agent persona, with app access;
- default presence;
- the capacity profiles Chat 3 and Voice 1.

You should also know which admin center owns which setting.

## Prerequisites

- A **Dynamics 365 Contact Center trial** ([trial FAQ](https://learn.microsoft.com/dynamics365/contact-center/implement/contact-center-trial-faq)). It lasts 30 days, with one 30-day extension. It expires after 14 days without use and can't be reactivated, it can't be reset, and its sample data can't be deleted in bulk.
- Your user needs System Administrator plus the Omnichannel administrator, supervisor and agent roles in the trial. In this lab one person plays all three parts.
- Five test users in your Microsoft 365 tenant who never need to sign in. The episode calls them Alex, Sam, Jordan, Riley and Taylor.
- For the seed: Python 3.10 or later and the Azure CLI. See the [lab README](../../lab/).

## Decision tables

### Which admin center owns which setting

| Admin surface | Owns |
|---|---|
| Copilot Service admin center | Workstreams, queues, routing rules, channels, experience profiles, Copilot features, users' Omnichannel settings |
| Power Platform admin center | The environment lifecycle (copy, reset, restore), capacity, data loss prevention policies, solution import, users and security roles in the environment |
| Microsoft 365 admin center | User accounts and licences |
| Teams admin center | Voice policies, calling plans, direct routing, Operator Connect |
| Azure portal | Azure Communication Services, app registrations |

A common mistake is to look for voice channel settings in Teams. They live on the voice workstream in the Copilot Service admin center.

### Which role for which user

| Role | Who |
|---|---|
| Basic User and App Profile User | Every Contact Center user |
| Omnichannel administrator | Admin tasks (plus System Administrator to manage user roles and privileges) |
| Omnichannel supervisor | Monitor, assign, transfer |
| Omnichannel agent | Handle conversations |
| App Profile Manager Administrator | Create and assign app profiles |
| Productivity tools user or administrator | Scripts, macros, the productivity pane |
| Customer Service Representative | Work with cases |
| Omnichannel API access | Service integrations only, **never** supervisors or representatives |

### What environment operations break

| Operation | What you redo |
|---|---|
| Reset, restore, or a move to another tenant | Provision the channels or enable unified routing again |
| Copy | Replace the chat widget snippet on your website, disconnect the Azure Communication Services resource in the copy (one environment per resource), and rebuild the record routing configuration, which isn't copied |
| Move to another geography | The organization URL and the voice webhook endpoints change |

## Tasks

### The environment

1. In the Power Platform admin center, open your trial environment. Read its type, region and expiry date, the **Dynamics 365 apps** list with a status for each app, and where copy, reset and restore live. Then read [managing Contact Center environments](https://learn.microsoft.com/dynamics365/contact-center/implement/restore-environment) and [copying an environment with omnichannel](https://learn.microsoft.com/dynamics365/customer-service/implement/copy-environment-with-omnichannel), and fill in the last table from memory.
2. Open the **Copilot Service admin center**. It has been renamed twice: Customer Service admin center, then Contact Center admin center. Tour the home page (setup status, errors, warnings and recommendations), **Customer support**, **Support experience** and **Operations**, then search admin settings for *capacity*. Learn's page is [the admin center](https://learn.microsoft.com/dynamics365/contact-center/administer/cc-admin-center).
3. Go to **Channels > Manage channels**. In the trial every channel is already provisioned: the boxes are checked and greyed out. Read [provision channels](https://learn.microsoft.com/dynamics365/contact-center/implement/provision-channels) for what happens if you turn all of them off.

### The lab solution and data

4. In Power Apps, create the unmanaged solution **ContosoCareLab** with a new publisher, **Contoso Care Lab**, prefix **ccl**. Set it as the **preferred solution**.
5. Seed the fictional data with the [lab script](../../lab/):
   1. Run a dry run.
   2. Run it for real. You get 12 accounts, 40 contacts and 60 cases.
   3. Run it again: nothing is written twice.

   The trial's sample data stays where it is.

### Users and roles

6. In the Microsoft 365 admin center, select your five test users, choose **Manage product licences**, and assign the Contact Center trial licence. The trial FAQ says to add users to a trial there.
7. In the Power Platform admin center, go to **Users > Add user**. Add the five users with **Basic User**, **App Profile User** and **Omnichannel agent**. Learn's page is [add users and assign roles](https://learn.microsoft.com/dynamics365/customer-service/implement/add-users-assign-roles).
8. **A custom role.**
   1. In **Security roles**, copy **Omnichannel agent** as **Contoso Care Tier 2**. The copy already has the agent privilege, `prvAgent`. A custom role must keep the privilege that matches its persona: `prvAgent`, `prvSupervisor` or `prvAdmin`.
   2. Widen one privilege for the tier-two need, and save.
   3. Assign the role to one of your representatives, next to Omnichannel agent: a custom role adds to the built-in agent role, it doesn't replace it.
9. **Persona mapping.** In the Copilot Service admin center, go to **User management > Role persona mapping**. Select the **agent** persona and add **Contoso Care Tier 2**. Learn's pages are [role persona mapping](https://learn.microsoft.com/dynamics365/customer-service/administer/role-persona-mapping) and [persona privileges](https://learn.microsoft.com/dynamics365/customer-service/implement/persona-privilege-mapping).
10. **App access.** On the apps page, open the **Copilot Service workspace** tile, choose **⋯ > Manage roles**, and add Contoso Care Tier 2. If your forms are restricted to certain roles, also enable the role on those forms. Learn's page is [manage apps](https://learn.microsoft.com/power-platform/admin/manage-apps).

### User settings and capacity

11. On a representative's user record, open the **Omnichannel** tab.
    1. Set a **default presence**. Without one, the application uses Available.
    2. Leave the capacity field empty: it's for unit-based capacity, and you use either units or profiles in an environment, not both.
    3. Create the **bookable resource**. Without one, unified routing can't assign the user work or give them a capacity profile.

    Do the same for the other representatives. Learn's page is [users and user profiles](https://learn.microsoft.com/dynamics365/customer-service/administer/users-user-profiles).
12. Create two **capacity profiles**:
    - **Chat 3**: work item limit 3, reset frequency **Immediate**, assignment blocking off.
    - **Voice 1**: limit 1, with assignment blocking **on**. A representative on a call gets no other work, and their presence becomes Busy - DND.

    You can't change the reset frequency later; you'd have to recreate the profile. Add your representatives to the profiles. Learn's page is [capacity profiles](https://learn.microsoft.com/dynamics365/customer-service/administer/capacity-profiles).
13. In **enhanced user management**, give one experienced representative a **custom limit of 4** on Chat 3. A custom limit applies to new assignments only and stays until you clear it, and the sync can take up to 15 minutes.

### The workspace

14. Open the **Copilot Service workspace** as a representative.
    1. Open a record from the home session: a new session starts.
    2. Open a related record, such as the contact's account: it adds a tab to that session.
    3. Try global search and the site map.

    The limits are up to 9 sessions and 10 tabs per session. Learn's pages are the [workspace overview](https://learn.microsoft.com/dynamics365/customer-service/implement/csw-overview) and [presence](https://learn.microsoft.com/dynamics365/contact-center/use/manage-presence-status).
15. In **Support experience > Workspaces**, check that your users are on the **default experience profile** and that **All active channels** is on. Learn lists it among the prerequisites for presence to load.
16. Read about the **Contact Center workspace**, the newer conversation-focused desk. It opens from a regional portal that must match your environment's region. Learn's pages are the [overview](https://learn.microsoft.com/dynamics365/contact-center/use/ccw-overview) and [setup](https://learn.microsoft.com/dynamics365/contact-center/administer/set-up-contact-center-workspace).

## Checks

- The seed's second run reports `accounts 0, contacts 0, cases 0` and `already present 112`.
- Each representative has Basic User, App Profile User and Omnichannel agent, and a bookable resource. The tier-two representative also has Contoso Care Tier 2.
- **Role persona mapping** shows Contoso Care Tier 2 under the agent persona, and the role can open the Copilot Service workspace.
- Chat 3 and Voice 1 exist with the settings above, and the custom limit shows the arrows icon in enhanced user management.
- You can name the four things to check when no conversations arrive after sign-in: the Omnichannel agent role, Available presence, queue membership and a suitable capacity profile. Queues come in episode 3.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [AB-250 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-250);
- the training module [configure core capabilities of Contact Center](https://learn.microsoft.com/training/modules/configure-core-capabilities-contact-center/), with its units on the [admin center](https://learn.microsoft.com/training/modules/configure-core-capabilities-contact-center/2-explore-copilot-service-admin-center), the [workspace](https://learn.microsoft.com/training/modules/configure-core-capabilities-contact-center/3-configure-copilot-service-workspace) and [users](https://learn.microsoft.com/training/modules/configure-core-capabilities-contact-center/6-manage-users-contact-center);
- [Contact Center modes](https://learn.microsoft.com/training/modules/explore-dynamics-365-contact-center/2-contact-center-modes-embedded-standalone-capabilities);
- [try Dynamics 365 Contact Center](https://learn.microsoft.com/dynamics365/contact-center/implement/try-dynamics365-contact-center);
- the [Customer Service admin center](https://learn.microsoft.com/dynamics365/customer-service/implement/cs-admin-center).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
