# DEVLADLOG Exam Prep: MB-820 Business Central Developer

The series plan for Exam **MB-820: Developing Solutions with Microsoft Dynamics 365 Business Central** (Microsoft Certified: Dynamics 365 Business Central Developer Associate), skills measured as of **20 November 2026**. Episode 1 explains the exam; fourteen build-along episodes in Visual Studio Code grow one fictional AL solution, **Contoso Equipment Rental**; episode 16 reviews everything with practice questions written for this series. The code of the Contoso app is added here as the series grows.

- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-820
- **Certification:** [Dynamics 365 Business Central Developer Associate](https://learn.microsoft.com/credentials/certifications/d365-business-central-developer-associate/)
- **Course:** [MB-820T00-A](https://learn.microsoft.com/training/courses/mb-820t00) (5 days)
- **Videos:** https://www.devladlog.com/videos/ · [YouTube](https://www.youtube.com/@momentogalatico?sub_confirmation=1)

## Who it's for

Developers preparing for MB-820 who are new to AL (C#/.NET developers, Power Platform pro-developers, Dynamics 365 consultants moving to Business Central), and Business Central developers who want the 2026 outline: namespaces, telemetry, APIs, Copilot capabilities and agents.

## The exam at a glance

| | |
|---|---|
| Exam | MB-820: Developing Solutions with Microsoft Dynamics 365 Business Central (intermediate) |
| Certification | Dynamics 365 Business Central Developer Associate (no prerequisite); one of the associate routes to AB-100 |
| Skills measured as of | 20 November 2026; no newer outline announced; not on the retirement list (checked 23 December 2026) |
| Score and time | 700 or more to pass; 100 minutes, or 120 if labs are possible; usually 40 to 60 questions |
| Exam day | Five minutes of break time built in, the clock keeps running, and after a break earlier questions are closed; Microsoft Learn opens inside the exam with no extra time |
| Renewal | Every 12 months, free online assessment on Microsoft Learn |

## Skill areas and episodes

| Skill area | Weight | Episodes |
|---|---|---|
| 1. Design Business Central solutions | 5–10% | 2 |
| 2. Install, develop, and deploy for Business Central | 10–15% | 3, 4 |
| 3. Develop objects by using AL | 30–35% | 6, 7, 8, 9 |
| 4. Develop user experiences and logic by using AL | 15–20% | 5, 10 |
| 5. Test and monitor AL code | 10–15% | 11, 12 |
| 6. Integrate Business Central with other applications | 15–20% | 13, 14, 15 |

What changed on 20 November 2026: XMLports are out of the outline; Copilot is in (build a Copilot capability, build Copilot user experiences, create agents); integration weighs more, design and objects a little less (objects are still the biggest area). Material written before 20 November 2026 may teach the old outline.

## Episodes

| # | Episode | Skills | Materials |
|---|---|---|---|
| 1 | Business Central developer exam explained | Overview | [task card and Learn pages](episodes/01-exam-explained/) |
| 2 | Business Central architecture and app types | S1–S6 | [task card](episodes/02-architecture-and-app-types/) · [sketch](episodes/02-architecture-and-app-types/src/al/ContosoEquipmentRental/) · [workspace builder](lab/) |
| 3 | AL dev environment: VS Code, app.json, workspaces | S7–S11 | [task card and AL workspace](episodes/03-al-dev-environment/) |
| 4 | Create, debug and deploy an AL extension | S12–S17 | coming |
| 5 | AL language essentials: data, code and errors | S53–S62 | coming |
| 6 | Tables, pages, enums, Role Centers, control add-ins | S18–S22 | coming |
| 7 | Reports and layouts in AL: Word, Excel, RDLC | S23–S30 | coming |
| 8 | Codeunits, events, interfaces, scheduled tasks | S31–S35 | coming |
| 9 | Queries and permission sets in AL | S36–S44 | coming |
| 10 | Profiles, views, onboarding and design patterns | S45–S52 | coming |
| 11 | Testing AL code with the Test Toolkit | S63–S65 | coming |
| 12 | Telemetry with Application Insights | S66–S68 | coming |
| 13 | REST from AL: HttpClient, JSON, isolated storage | S69–S71, S75 | coming |
| 14 | Business Central APIs: pages, queries, actions | S72–S74 | coming |
| 15 | Copilot and agents in Business Central with AL | S76–S78 | coming |
| 16 | Original practice questions and final review | All | coming |

AL essentials come early (episode 5), because every later demo uses variables, records and errors; otherwise the series keeps the order of the outline. Each episode's folder, with its AL code, is added here before the episode is published.

## Coverage: every skill to an episode

The IDs (S1 to S78) are ours; Microsoft Learn doesn't number the skills.

| # | Group | Skill (Learn wording) | Episode | Also in |
|---|---|---|---|---|
| S1 | 1 Architecture | Extend the Business Central core solution | 2 | 8 |
| S2 | 1 Architecture | Plan the update lifecycle for customizations of Business Central | 2 | 4 |
| S3 | 1 Architecture | Differentiate Business Central online and Business Central on-premises features | 2 | 9, 15 |
| S4 | 1 Apps | Differentiate between the base application and system applications | 2 | 3 |
| S5 | 1 Apps | Differentiate between types of apps, including connect, add-on, library, and dependency applications | 2 | 3, 14 |
| S6 | 1 Apps | Validate an app for Microsoft Marketplace submission | 2 | 3 |
| S7 | 2 Dev environment | Install and configure the development environment | 3 | 1 |
| S8 | 2 Dev environment | Manage configuration files for an AL extension | 3 | 4, 12 |
| S9 | 2 Dev environment | Manage AL extensions within a workspace | 3 | 11 |
| S10 | 2 Dev environment | Manage namespaces and cross-app dependencies | 3 | 8 |
| S11 | 2 Dev environment | Enable code analysis | 3 | 2 |
| S12 | 2 Create/debug/deploy | Debug an extension by using Visual Studio Code | 4 | 8 |
| S13 | 2 Create/debug/deploy | Deploy an extension | 4 | 2 |
| S14 | 2 Create/debug/deploy | Create or modify an extension | 4 | 6 |
| S15 | 2 Create/debug/deploy | Manage multilanguage development | 4 | 7 |
| S16 | 2 Create/debug/deploy | Maintain extensions | 4 | 8 |
| S17 | 2 Create/debug/deploy | Implement debug configuration, including snapshot and attach | 4 |  |
| S18 | 3 Tables and pages | Develop Role Center pages | 6 | 10 |
| S19 | 3 Tables and pages | Build and extend page objects | 6 | 14 |
| S20 | 3 Tables and pages | Build and extend tables | 6 | 10 |
| S21 | 3 Tables and pages | Build and extend enums | 6 | 8 |
| S22 | 3 Tables and pages | Develop control add-ins | 6 |  |
| S23 | 3 Reports | Substitute a report | 7 |  |
| S24 | 3 Reports | Create a report layout | 7 |  |
| S25 | 3 Reports | Create document reports | 7 |  |
| S26 | 3 Reports | Design the data model of a report | 7 | 9 |
| S27 | 3 Reports | Implement multilanguage reports | 7 |  |
| S28 | 3 Reports | Create report triggers, functions, and processing-only reports | 7 |  |
| S29 | 3 Reports | Develop the report request page | 7 |  |
| S30 | 3 Reports | Extend reports by using report extension objects | 7 |  |
| S31 | 3 Codeunits | Create and access codeunits | 8 | 5 |
| S32 | 3 Codeunits | Create events and triggers | 8 | 6 |
| S33 | 3 Codeunits | Implement interfaces | 8 | 11 |
| S34 | 3 Codeunits | Create installation and upgrade codeunits | 8 | 15 |
| S35 | 3 Codeunits | Create and manage scheduled tasks | 8 | 12 |
| S36 | 3 Permissions | Create and extend permission sets | 9 |  |
| S37 | 3 Permissions | Override entitlements by using inherent permissions | 9 |  |
| S38 | 3 Permissions | Troubleshoot permission sets | 9 | 11 |
| S39 | 3 Queries | Link and join data items | 9 |  |
| S40 | 3 Queries | Apply filters to query objects | 9 |  |
| S41 | 3 Queries | Retrieve data from multiple tables by using queries | 9 |  |
| S42 | 3 Queries | Aggregate data by using query objects | 9 | 14 |
| S43 | 3 Queries | Use a query to create a report | 9 |  |
| S44 | 3 Queries | Create query objects | 9 | 14 |
| S45 | 4 UI and onboarding | Create profiles | 10 |  |
| S46 | 4 UI and onboarding | Use and create views | 10 |  |
| S47 | 4 UI and onboarding | Develop the UI by using the user assistance model | 10 | 6 |
| S48 | 4 UI and onboarding | Integrate assisted setup | 10 |  |
| S49 | 4 Standards | Implement the data process model | 10 | 6 |
| S50 | 4 Standards | Differentiate functional table types and characteristics | 10 | 6 |
| S51 | 4 Standards | Apply document patterns | 10 | 8 |
| S52 | 4 Standards | Implement master data standards and design patterns | 10 | 6 |
| S53 | 4 Extend with AL | Create custom procedures | 5 | 8 |
| S54 | 4 Extend with AL | Declare data types | 5 |  |
| S55 | 4 Extend with AL | Manage files | 5 | 13 |
| S56 | 4 Extend with AL | Manipulate data by using code | 5 | 8 |
| S57 | 4 Extend with AL | Implement the basics of AL programming | 5 |  |
| S58 | 4 Extend with AL | Implement built-in functions | 5 |  |
| S59 | 4 Extend with AL | Declare variables | 5 |  |
| S60 | 4 Extend with AL | Manage errors | 5 | 13 |
| S61 | 4 Extend with AL | Limit access by using access modifiers | 5 | 3 |
| S62 | 4 Extend with AL | Implement statements | 5 |  |
| S63 | 5 Tests | Test applications | 11 | 9 |
| S64 | 5 Tests | Install and run the Test Toolkit | 11 | 9 |
| S65 | 5 Tests | Develop test codeunits and procedures | 11 | 9 |
| S66 | 5 Telemetry | Monitor and analyze telemetry | 12 |  |
| S67 | 5 Telemetry | Configure telemetry | 12 | 2 |
| S68 | 5 Telemetry | Create custom telemetry events | 12 |  |
| S69 | 6 REST | Apply HTTP classes and their functions | 13 | 15 |
| S70 | 6 REST | Get data from and send data to an external REST service | 13 |  |
| S71 | 6 REST | Create and parse JSON files | 13 | 15 |
| S72 | 6 APIs | Develop APIs | 14 |  |
| S73 | 6 APIs | Create and manage OData bound and unbound actions | 14 |  |
| S74 | 6 APIs | Improve API performance by using Read Scale-Out | 14 |  |
| S75 | 6 APIs | Protect sensitive data by using Isolated Storage | 13 | 14, 15 |
| S76 | 6 Copilot | Build Copilot capability | 15 |  |
| S77 | 6 Copilot | Build Copilot user experiences | 15 |  |
| S78 | 6 Copilot | Create agents | 15 |  |

## How to use the series

- Watch an episode, then do the Learn module it names while the topic is fresh.
- Build the same Contoso app yourself: reading AL is not the same as getting it to compile and run.
- Take the practice assessment near the end, and use the topics you miss to decide which episodes to watch again.
- Stay away from collections of so-called real exam questions.

## The lab: Contoso Equipment Rental

A fictional company that rents projectors, scissor lifts and generators. Three AL projects in one Visual Studio Code workspace: a small **library app** with a pricing interface and JSON helpers, the **main app** with its tables, pages, posting and reports, and a separate **test app**. They run against an **online sandbox** inside a Business Central online trial.

Why an online sandbox ([development sandboxes compared](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-sandbox-overview)): a locally hosted container is free but needs Docker with Windows containers, at least 6 GB of memory and about 15 GB of disk; an online sandbox is part of the Business Central subscription, trials included. The price is in the details: extensions published from Visual Studio Code are removed when the sandbox is updated. And Copilot capabilities run only online.

## What you need

- A Business Central online trial with a sandbox environment (or a container, if your machine runs Windows containers).
- Visual Studio Code with the AL Language extension ([get started with AL](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-get-started)).
- For episode 12: an Azure subscription with Application Insights.

## Rules of this series

- Not affiliated with or endorsed by Microsoft. No real exam questions: the practice questions are our own. No guaranteed pass.
- Facts checked on Microsoft Learn on 23 December 2026. All lab data is fictional (Contoso).
