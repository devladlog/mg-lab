# The Business Value of Power Platform

PL-900 Exam Prep, episode 2 of 11. Skill area 1, describe the business value of Microsoft Power Platform (5–10%), covers seven skills. Each one is shown on the finished Contoso Facilities lab of this series: Power Apps, Power Automate, Dataverse, connectors, Power Pages, Copilot and generative AI, and Copilot Studio. The episode ends with how PL-900 words its value questions.

- **Series plan, episode list and coverage table:** [PL-900 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/pl-900

## Goal

Answer the exam's "which product meets this need?" questions for every skill in group 1. Find each product in your own environment, and know the licensing rule that follows a connector's tier.

## Prerequisites

- An environment with Dataverse, for example a [standard trial environment](https://learn.microsoft.com/power-platform/admin/trial-environments) or a sandbox (the one from episode 1).
- The episode tours the lab built in episodes 3 to 10. The steps below work in any environment. When you have built the lab, repeat them on your own copy.
- Optional: a Power Pages trial and a Copilot Studio trial, to open those two homes.

## Tasks

1. In the study guide, read group 1. Its seven skills all start with *describe the value of*. Write one line for each: the product, and the business need it meets.
2. **Power Apps.** Open make.powerapps.com and play a canvas app and a model-driven app; after episode 5, use the lab's Contoso Fix-It and Facilities Hub. Note the difference. In a canvas app the maker designs every screen. In a model-driven app the data model drives the views, forms and responsive layout.
3. **Power Automate.** In *My flows*, open a cloud flow's run history. Then open *Approvals > History* and note who answered, when and with what comment.
4. **Dataverse.** Open a table, such as Account or the lab's Facility request. Look at its typed columns, choices, relationships and business rules. Then, in the Power Platform admin center, open the environment's security roles and the *Basic User* role. Read the privileges per table (create, read, write) and their levels (user, business unit, organization).
5. **Connectors.** On Learn's [connector reference](https://learn.microsoft.com/connectors/connector-reference/), filter by standard and by premium. Read the premium icon. In a solution, open *New > Automation > Custom connector* to see where a custom connector starts: from blank, or from an OpenAPI definition or a Postman collection. Don't create one.
6. **Power Pages.** Open the Power Pages home and *Create a site* to see the templates. Stop there. Copilot site creation isn't available for the first site you ever create.
7. **Copilot.** On the Power Apps home, find *describe the app you need* and *start with a plan*, and under *More*, the AI hub (prompts and AI models). Submit nothing. In the admin center, open the Copilot area.
8. **Copilot Studio.** Open Copilot Studio and an agent's test chat; after episode 9, use the lab's Contoso Facilities Helper. Ask one question answered from knowledge and one that uses a tool.
9. Fill in the table below from memory, then check it against the episode.

| The need, as the exam words it | The answer |
|---|---|
| Customers or partners need a website with business data | Power Pages |
| A repetitive task in an old desktop app with no API | A desktop flow (RPA) |
| Related business data with security and rules in every app | Dataverse |
| Employees ask questions answered from policy documents | A Copilot Studio agent |
| A flow must call your in-house REST API | A custom connector (plus the on-premises data gateway for data inside the network) |
| SharePoint, Outlook and Teams in an app | Standard connectors, covered by Microsoft 365 licences |
| Dataverse or ServiceNow in an app | Premium connectors, which need a premium licence |

## Checks

- You can answer the episode's quick check. A partner portal on Dataverse data needs Power Pages. SharePoint, Outlook and Teams are standard connectors. Automating an old app with no API needs a desktop flow.
- You can name the four traps:
  - Power Pages is for external-facing sites; for an internal team, an app with SharePoint is the usual intranet answer.
  - A Microsoft 365 licence covers standard connectors only.
  - Desktop flows automate user interfaces, while cloud flows use connectors and APIs.
  - Power BI is no longer in the PL-900 outline.
- EXAM vs TODAY: Power Apps Vibe closes after 31 December 2026. Copilot in the cloud flow designer and AI app descriptions were retired on 30 November 2026.

## Microsoft Learn pages used

- [PL-900 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/pl-900)
- Power Apps: [overview](https://learn.microsoft.com/power-apps/powerapps-overview) · [AI overview for canvas apps](https://learn.microsoft.com/power-apps/maker/canvas-apps/ai-overview) · [Copilot in model-driven apps](https://learn.microsoft.com/power-apps/maker/model-driven-apps/add-ai-copilot) · [application modernization](https://learn.microsoft.com/power-platform/guidance/adoption/application-modernization)
- Power Automate: [types of flows](https://learn.microsoft.com/power-automate/flow-types) · [licensing types](https://learn.microsoft.com/power-platform/admin/power-automate-licensing/types)
- Dataverse: [what is Dataverse](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-intro) · [why choose Dataverse](https://learn.microsoft.com/power-apps/maker/data-platform/why-dataverse-overview)
- Connectors: [custom connectors](https://learn.microsoft.com/connectors/custom-connectors/) · [create one from blank](https://learn.microsoft.com/connectors/custom-connectors/define-blank) · [connector reference](https://learn.microsoft.com/connectors/connector-reference/)
- Power Pages: [introduction](https://learn.microsoft.com/power-pages/introduction) · [capabilities](https://learn.microsoft.com/power-pages/capabilities) · [design studio](https://learn.microsoft.com/power-pages/getting-started/use-design-studio) · [create a site with Copilot](https://learn.microsoft.com/power-pages/getting-started/create-site-copilot) · [site generation FAQ](https://learn.microsoft.com/power-pages/faqs-generate-site)
- AI: [geographical availability of Copilot](https://learn.microsoft.com/power-platform/admin/geographical-availability-copilot) · [AI Builder models](https://learn.microsoft.com/ai-builder/build-model) · [what is Copilot Studio](https://learn.microsoft.com/microsoft-copilot-studio/fundamentals-what-is-copilot-studio)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
