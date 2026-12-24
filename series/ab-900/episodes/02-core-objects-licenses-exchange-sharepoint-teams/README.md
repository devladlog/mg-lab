# Licenses, Exchange, SharePoint and Teams: Core Objects

AB-900 Exam Prep, episode 2 of 12. Skill group 1.1, the core objects of Microsoft 365 services. It covers licenses and service plans, domains and org settings, and admin roles. In four admin centers it builds the Contoso objects that later episodes reuse: a shared mailbox and a distribution list; a communication site with a library, a folder, three fictional files and site permissions; and a team with a standard and a private channel. It ends with the Teams policies.

- **Series plan, episode list and coverage table:** [AB-900 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-900

## What is here

| Path | What |
|---|---|
| `src/files/` | The three fictional files: a travel policy, an onboarding guide and a salary bands sheet with invented numbers. The salary sheet comes back as the oversharing example in episodes 6 and 8 |
| `src/scripts/make_files.py` | Turns them into `Contoso travel policy.docx`, `Contoso onboarding guide.docx` and `Contoso salary bands 2027.xlsx`. Local only. Needs `pip install python-docx openpyxl` |
| `src/scripts/Get-LicenseInventory.ps1` | The tenant's products and the service plans of the base product, read with Microsoft Graph PowerShell (read-only, `LicenseAssignment.Read.All`) |

## Goal

For each need, know which object meets it and which admin center configures it. Have the Contoso lab objects in your own tenant for episodes 6, 8, 10 and 11.

## Prerequisites

- A Microsoft 365 trial or lab tenant. Use an account with Global Administrator, or with the narrower License, Exchange, SharePoint and Teams Administrator roles. It needs a license that includes the Exchange Online, SharePoint and Teams service plans, such as Business Basic or Business Standard.
- PowerShell 7 with `Microsoft.Graph.Identity.DirectoryManagement`, and Python 3.10 or later with python-docx and openpyxl.
- Don't use a production tenant. The objects below are new, and the policies are only viewed.

## Tasks

1. **Licenses.** In the Microsoft 365 admin center, open *Billing > Licenses*, then one product and its assignments. Then open one user's *Licenses and apps*, expand *Apps*, and read the service plans as switches. Run `./src/scripts/Get-LicenseInventory.ps1` and match its service plan names to those switches.
2. **Domains, org settings, roles.** Open *Settings > Domains*. The tenant's initial, Microsoft-provided domain can't be removed. Then open *Settings > Org settings* and its three tabs. In *Roles > Role assignments*, find the least privileged role for each admin center, and the AI Administrator role.
3. **Exchange.** In the Exchange admin center, open *Recipients > Mailboxes > Add a shared mailbox*. Create **Contoso Copilot Feedback** and add yourself. Look at the delegation tab: *Read and manage* (full access) and *Send as*. Then open *Recipients > Groups > Add a group*, choose **Distribution**, and create **Contoso Pilot Updates** with yourself and the shared mailbox as members.
4. **SharePoint.** In the SharePoint admin center, create a **communication site**, **Contoso HR Policies**. Inside it, create a document library **Policies** and a folder **2027**. Run `python src/scripts/make_files.py out` and upload the three files to the folder.
5. **Site permissions.** In *Settings > Site permissions*, add a test user, or a fictional persona such as Alex Demo, to the site's **Visitors** (Read). Open *Advanced permissions settings* and match the default groups to their levels (table below).
6. **Teams.** In the Teams admin center, open *Teams > Manage teams > Add*. Create a private team, **Contoso Copilot Pilot**, with a standard channel **Prompt library** and a private channel **Finance pilot**. A team created there doesn't add its owner as a member, so check the members tab. Then find the team in the Microsoft 365 admin center under *Teams & groups*: it is a Microsoft 365 group.
7. **Teams policies.** View the global (org-wide default) meeting, messaging, app setup and teams policies. Save nothing: they are tenant-wide, and a change can take up to 24 hours to apply.
8. Answer the episode's three practice questions without notes.

| Need | Object |
|---|---|
| One inbox that several people read and answer | Shared mailbox (no license up to 50 GB; its users need their own licensed mailboxes) |
| Email, calendar, files and a team for a group | Microsoft 365 group |
| Send one message to many people | Distribution list |
| Mail to a list that also grants permissions | Mail-enabled security group |
| Membership from attributes, such as department | Dynamic distribution group |

| SharePoint group | Default level | What it allows |
|---|---|---|
| Owners | Full Control | Everything, including permissions |
| Members | Edit | Add, edit and delete lists and items |
| Visitors | Read | View pages and items, download |

## Checks

- The Exchange admin center lists Contoso Copilot Feedback and Contoso Pilot Updates.
- The SharePoint admin center lists Contoso HR Policies, which has Policies > 2027 with the three files.
- The Teams admin center lists Contoso Copilot Pilot, with one standard and one private channel.
- Your test persona is in Visitors with Read.
- You can name the five traps:
  - A shared mailbox needs no license up to 50 GB.
  - A distribution list has no shared inbox.
  - A user can have a license assigned while a service plan inside it is off.
  - Access to a group-connected team site is managed in the Microsoft 365 group.
  - A team created in the Teams admin center doesn't add its owner as a member.
- Keep the objects. Episodes 6, 8, 10 and 11 use them.

## Microsoft Learn pages used

- [AB-900 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-900)
- Licenses: [assign licenses to users](https://learn.microsoft.com/microsoft-365/admin/manage/assign-licenses-to-users) · [group licenses](https://learn.microsoft.com/microsoft-365/admin/manage/manage-group-licenses) · [service plan reference](https://learn.microsoft.com/entra/identity/users/licensing-service-plan-reference)
- Domains: [remove a domain](https://learn.microsoft.com/microsoft-365/domains/remove-a-domain)
- Exchange: [about shared mailboxes](https://learn.microsoft.com/microsoft-365/admin/email/about-shared-mailboxes) · [shared mailboxes in Exchange Online](https://learn.microsoft.com/exchange/collaboration-exo/shared-mailboxes)
- SharePoint: [permission levels](https://learn.microsoft.com/sharepoint/understanding-permission-levels)
- Teams: [channels overview](https://learn.microsoft.com/microsoftteams/teams-channels-overview) · [manage teams](https://learn.microsoft.com/microsoftteams/manage-teams-in-modern-portal) · [policies](https://learn.microsoft.com/microsoftteams/teams-policies) · [private channels](https://learn.microsoft.com/microsoftteams/private-channels)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
