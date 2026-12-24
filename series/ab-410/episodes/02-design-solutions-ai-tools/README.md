# Design Power Platform Solutions with AI Tools

AB-410 Exam Prep, episode 2 of 13. This episode covers the five design skills (1.1.1 to 1.1.5). Contoso's supplier onboarding brief becomes requirements, components and an AI-first pattern for each step. The episode also evaluates built-in agents, recommends extensibility options and environment types, and sets an ALM strategy. AB410 Lab gets an environment variable and a connection reference, is exported as managed, and is imported into a test environment.

- **Series plan, episode list and coverage table:** [AB-410 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-410

## What is here

| File | What |
|---|---|
| [design-table.md](design-table.md) | The design: requirements with personas, components per requirement, a pattern per step, built-in agents, extensibility and who builds it, environment types |
| [alm-checklist.md](alm-checklist.md) | The ALM strategy in five lines, the default-solution rules, and what to check at each export and import |

## Goal

Turn a brief into a design the way AB-410 asks. Then put the first two ALM components in AB410 Lab and move it, managed, to a second environment.

## Prerequisites

- The development environment and the solution **AB410 Lab** from episode 1 (your own publisher and prefix, still without tables).
- A second environment with Dataverse for test, for example a sandbox or a [trial environment](https://learn.microsoft.com/power-platform/admin/trial-environments). You need the System Administrator or System Customizer role in both.
- Optional: a Copilot Studio trial, to look at the managed agent catalog.

## Tasks

1. **Requirements.** Read the brief in [design-table.md](design-table.md). For each requirement, write who needs it, how often, and what goes wrong today.
2. **Components and patterns.** Map each requirement to a component, then give each process step a pattern: human-assisted, agent-assisted or fully autonomous. Compare your table with sections 2 and 3.
3. **Plans.** Read Learn's plans pages: start with a plan, review each section, create a plan from a solution. Plans needs Dataverse, Copilot features turned on and an environment in an eligible locale. In the episode this part is explained, not built.
4. **Built-in agents.** In Copilot Studio, open *Agents > Install a managed agent* and read a catalog entry, such as Document Processor. Install nothing. In the Power Platform admin center, open your development environment's *Settings > Product > Features* and read the AI section. Change nothing.
5. **Extensibility and environments.** Decide, for Contoso, which extensions you need and who would build them (the episode's answer is none yet). In the admin center, open *New environment* and read the types. Then cancel.
6. **Environment variable.** In AB410 Lab, create *Approval threshold* (`<prefix>_ApprovalThreshold`, type Decimal number, default value 50000).
7. **Connection reference.** In AB410 Lab, create a connection reference for Dataverse that uses your connection.
8. **Export as managed.** *Export solution*: publish all changes, optionally run the solution checker, set the version to 1.0.0.1, and export as **managed**.
9. **Import into test.** In the test environment, open *Solutions > Import* and choose the managed zip. Choose your Dataverse connection for the connection reference, and set *Approval threshold* to 75000. After the import, the solution is managed, at version 1.0.0.1, and its components can't be edited there. Open the threshold's solution layers: there is one managed layer.
10. **Managed environments and pipelines.** Read the test environment's details: its type, and whether it is a managed environment. Read Learn's pipelines page: target environments must be managed environments. Careful: the first visit to *Pipelines* in a tenant provisions the platform host, so don't open it in a shared tenant unless you mean to.
11. **The gotcha.** Create a table from the *Tables* page, outside any solution. Its schema name carries the default publisher's prefix, and it sits in the default solution. Open the preferred solution dialog, then delete the scratch table.

## Checks

- Your design has a component for every requirement, a pattern for every step, and no component without a requirement.
- AB410 Lab in development is unmanaged and has the environment variable and the connection reference.
- AB410 Lab in test is managed, version 1.0.0.1, with *Approval threshold* = 75000.
- You can say why a managed solution can't be imported into the environment that holds its unmanaged source.
- You can say why business work never starts in the default solution.

## Microsoft Learn pages used

- Training: [design AI-powered solutions in Power Platform](https://learn.microsoft.com/training/modules/design-ai-powered-solutions-power-platform/) · [AI-first patterns](https://learn.microsoft.com/training/modules/design-ai-powered-solutions-power-platform/4-map-business-processes-ai-first-patterns) · [extensibility options](https://learn.microsoft.com/training/modules/design-ai-powered-solutions-power-platform/5-explore-extensibility-options)
- Plans: [overview](https://learn.microsoft.com/power-apps/maker/plan-designer/plan-designer) · [create a plan](https://learn.microsoft.com/power-apps/maker/plan-designer/create-plan) · [create a plan from a solution](https://learn.microsoft.com/power-apps/maker/plan-designer/create-plan-from-solution)
- Agents: [install a managed agent](https://learn.microsoft.com/microsoft-copilot-studio/authoring-install-agent)
- Environments and ALM: [environments overview](https://learn.microsoft.com/power-platform/admin/environments-overview) · [solution concepts](https://learn.microsoft.com/power-platform/alm/solution-concepts-alm) · [use solutions for your customizations](https://learn.microsoft.com/power-platform/alm/use-solutions-for-your-customizations) · [environment variables](https://learn.microsoft.com/power-automate/environment-variables) · [connection references](https://learn.microsoft.com/power-apps/maker/data-platform/create-connection-reference) · [pipelines](https://learn.microsoft.com/power-platform/alm/pipelines)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
