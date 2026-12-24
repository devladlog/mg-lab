# Cloud vs On-Prem, AI Tools, LCS, UDE and ALM

MB-500 Exam Prep, episode 2 of 17. Skill group 1, *Plan the architecture and solution design*, on the Microsoft Learn pages that define it: cloud versus on-premises, the unified environment types, Lifecycle Services after the February 2026 project freeze, asset libraries, software deployable packages versus unified packages, deploying from Visual Studio to a UDE, service updates, the Implementation Portal, and the four AI development tools side by side. The gotcha: a Power Platform *Developer* environment is not a unified developer environment.

- **Series plan and episode map:** [MB-500 Exam Prep](../../)
- **Written guide on devladlog.com:** [Dynamics 365 Finance & Operations: core modules and implementation fundamentals](https://www.devladlog.com/articles/dynamics-365/2025-02-10-dynamics-365-finance-operations-core-modules/)

## Goal

Answer the group 1 questions with a decision: which deployment option, which environment, which package format, which deployment from Visual Studio, and which AI tool for which job.

## Prerequisites

- Public Microsoft Learn pages for every task.
- Optional, for tasks 4 and 7: read access to the Power Platform admin center of a tenant with finance and operations environments.

## Decision tables

### Which environment for which job

| Job | Environment |
|---|---|
| Write and debug X++, one developer | UDE: a sandbox with `DevToolsEnabled` |
| Test, UAT, training, performance | USE: unified sandbox environment |
| Run the business | UPE: unified production environment |
| Learn the application as a user | Trial (subscription-based) |
| Develop with no cloud at all | Downloadable VHD (local one-box) |
| Data must stay on customer servers | On-premises, managed through Lifecycle Services |
| Existing cloud-hosted developer VM | Check in the code, replace it with a UDE |

### Which AI development tool for which job

| Need | Tool |
|---|---|
| Help me write X++ | GitHub Copilot in Visual Studio (a pair programmer; treat its X++ suggestions as drafts) |
| Extend the in-app Copilot of finance and operations apps | Copilot Studio |
| Agents run our own business logic | An AI tool class in X++ |
| Any agent uses the ERP's data, forms and actions | The Dynamics 365 ERP MCP server (which can call the same AI tool classes) |

Where they run: Copilot and AI agents are cloud only; not in LCS-deployed developer environments; the MCP server needs Tier 2 and above, or a UDE; AI tools are developed only in a UDE.

### Three environments that look right, and aren't

| Looks right | Why it isn't |
|---|---|
| Power Platform **Developer** environment type | Doesn't support any Dynamics 365 workload today; limited Dataverse schema for low-code work |
| Subscription-based **trial** | Doesn't support development with Visual Studio |
| **Cloud-hosted VM** from Lifecycle Services | Legacy: can't be migrated or copied to a unified environment, and the newer tools don't support it |

The answer to "where do I develop X++" is a sandbox with developer tools: a UDE.

### Package formats

| Target | Format |
|---|---|
| Environments managed in Lifecycle Services | Software deployable package |
| Unified environments | Unified package (convert with `ModelUtil.exe -convertToUnifiedPackage`) |

Lifecycle Services doesn't accept the unified format.

### Deploying from Visual Studio to a UDE

| Option | Synchronizes the database? |
|---|---|
| Deploy models | Optional |
| Build models with deploy to the connected environment | Optional |
| Incremental build from Solution Explorer (deploys only the changes) | Optional |
| Deploy model for project | **No**: the classic reason a new field compiles, deploys, and then fails at run time |
| Synchronize database | Yes, on its own (slow: runs for every module) |

## Tasks

1. Read [choose a deployment type](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/deployment/choose-deployment-type), the [on-premises overview](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/deployment/on-premises-overview) (five node types on Service Fabric) and the [cloud and on-premises comparison](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/get-started/cloud-prem-comparison). List the cloud-only features a developer should know.
2. Read [unified environment types](https://learn.microsoft.com/power-platform/admin/unified-experience/unified-environment-types-and-templates) and fill in the first decision table from memory.
3. Read the *before you begin* section of [deploying with an ERP-based template](https://learn.microsoft.com/power-platform/admin/unified-experience/tutorial-deploy-new-environment-with-erp-template): the licence and the 1 GB rule. Then find where capacity is checked: [capacity](https://learn.microsoft.com/power-platform/admin/capacity-storage) and [finance and operations storage capacity](https://learn.microsoft.com/power-platform/admin/finance-operations-storage-capacity).
4. Read the [Lifecycle Services freeze](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/lifecycle-services/lcs-project-creation-freeze) and [migrating LCS environments](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/lifecycle-services/migrate-lifecycle-services-environments-power-platform-admin-center): what keeps working, and what is one-way.
5. Read the [asset library](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/lifecycle-services/asset-library) page: scopes (Me, Project, Organization, Global), statuses (Draft, Published), and what import and copy do.
6. Read [build pipelines](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-pipelines) and [deploy from Visual Studio](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-innerloop); fill in the package and deployment tables from memory. Then read [deploy in admin mode](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-deploy-admin-mode) for when a deployment goes wrong.
7. Read [service updates for unified environments](https://learn.microsoft.com/power-platform/admin/unified-experience/manage-service-updates-unified-environments) and [database access for developers](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-product-db-access) (just-in-time credentials, allowed IPv4 addresses, System Administrator role).
8. Read the [Implementation Portal](https://learn.microsoft.com/dynamics365/guidance/implementation-portal/overview) pages: [sign up](https://learn.microsoft.com/dynamics365/guidance/implementation-portal/sign-up), [onboard a project](https://learn.microsoft.com/dynamics365/guidance/implementation-portal/onboard-project) from an environment group, [manage projects](https://learn.microsoft.com/dynamics365/guidance/implementation-portal/manage-projects) (at least two Project Admins) and [project reviews](https://learn.microsoft.com/dynamics365/guidance/implementation-portal/conduct-project-reviews).
9. Read the [ERP MCP server](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/copilot/copilot-mcp), [AI tools in X++](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/copilot/copilot-ai-plugins), [extend Copilot](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/copilot/extend-copilot) and [GitHub Copilot in Visual Studio](https://learn.microsoft.com/visualstudio/ide/ai-assisted-development-visual-studio); fill in the AI tools table from memory.

## Checks

- You can fill in all five tables above without looking.
- You can explain why *Deploy model for project* can leave a new field without its database column.
- You can say why a Power Platform Developer environment can't hold the finance and operations runtime.

## Microsoft Learn pages used

All the pages linked in the tasks, plus the [MB-500 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-500), [elastic compute](https://learn.microsoft.com/power-platform/admin/unified-experience/elastic-compute), [access instances](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/access-instances), the [UDE FAQ](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-faq) and [copying an LCS environment to a unified environment](https://learn.microsoft.com/power-platform/admin/unified-experience/tutorial-copy-lifecycle-services-environment-unified-environment). Facts checked on 23 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
