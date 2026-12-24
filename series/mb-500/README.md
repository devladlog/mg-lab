# DEVLADLOG Exam Prep: MB-500 Finance and Operations Apps Developer

A study series for Exam **MB-500: Developing Finance and Operations Apps with Dynamics 365**, which earns Microsoft Certified: Dynamics 365: Finance and Operations Apps Developer Associate. Seventeen episodes follow the skills measured as of **18 December 2026**, in the order of the study guide, so you can tick the outline off as you go. Episode 1 explains the exam and the lab; episodes 2 to 16 cover the seven skill groups, building one X++ module for the fictional Contoso Facilities Group; episode 17 reviews everything with 18 original practice questions.

- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-500
- **Certification:** [Dynamics 365: Finance and Operations Apps Developer Associate](https://learn.microsoft.com/credentials/certifications/d365-finance-and-operations-apps-developer-associate/)
- **Course:** [MB-500T00-A](https://learn.microsoft.com/training/courses/mb-500t00) (5 days)
- **Videos:** https://www.devladlog.com/videos/ · [YouTube](https://www.youtube.com/@momentogalatico?sub_confirmation=1)

On this page: [episode map](#episode-map) · [coverage table](#coverage-every-skill-to-an-episode) · [lab notes](#lab-notes)

## Who it's for

Developers preparing for MB-500: X++ developers, .NET and Power Platform developers moving to Dynamics 365 finance and operations apps, and technical consultants who want the developer view of Finance and Supply Chain Management.

## The exam at a glance

| | |
|---|---|
| Exam | MB-500: Developing Finance and Operations Apps with Dynamics 365 |
| Certification | Dynamics 365: Finance and Operations Apps Developer Associate (no prerequisite certification); one of the associate routes to AB-100 |
| Skills measured as of | 18 December 2026: seven groups, 81 skills (checked on Microsoft Learn on 23 December 2026) |
| Time | 100 minutes, or 120 if the exam may contain labs; usually 40 to 60 questions; five minutes of break time built in, and after a break earlier questions are locked |
| Passing score | 700 or greater |
| Microsoft Learn during the exam | Available; the clock keeps running. Look up details, never whole concepts |
| Renewal | Every 12 months, free online assessment on Microsoft Learn |

## Skill groups and episodes

| Skill group | Weight | Episodes |
|---|---|---|
| 1. Plan the architecture and solution design | 10–15% | 2 |
| 2. Apply developer tools | 10–15% | 3, 4 |
| 3. Design and develop AOT elements | 10–15% | 5, 6 |
| 4. Develop and test code | 20–25% | 7, 8, 9, 10 |
| 5. Implement reporting | 5–10% | 11 |
| 6. Integrate and manage data solutions | 15–20% | 12, 13, 14 |
| 7. Implement security and optimize performance | 10–15% | 15, 16 |

What the 18 December 2026 changes mean for study: architecture and developer tools gained weight, AOT elements and reporting lost weight; class skills now sit in *Develop and test code*, and workspaces in *Create and extend UI elements*. The change log gives the direction of each change, not the old percentages: study from today's outline.

## Episode map

| # | Episode | Group | What the lab gets | Materials |
|---|---|---|---|---|
| 1 | MB-500 explained: skills, format and the lab we build | All | | [task card](episodes/01-mb-500-explained/) |
| 2 | Cloud vs on-prem, AI tools, LCS, UDE and ALM | 1 | | [task card and decision tables](episodes/02-architecture-ai-tools-alm/) |
| 3 | Visual Studio for X++: models, DB sync, debugging | 2 | Model ContosoFacilities, prefix Cpr, EDTs, an enum | [task card and decision table](episodes/03-visual-studio-models-db-sync-debugging/) |
| 4 | X++ source control: Azure DevOps, Git, TFVC, GitHub | 2 | | [task card, teaching repository and scripts](episodes/04-source-control-azure-devops-git-tfvc-github/) |
| 5 | Tables, views, queries, maps and data entities | 3 | Tables, a view, a query, a map, data entities | coming |
| 6 | Forms, menus, labels, custom controls, workspaces | 3 | Labels, forms, a workspace, a custom control | coming |
| 7 | X++ fundamentals: CRUD, transactions, exceptions | 4 | Contract logic | coming |
| 8 | Classes, Chain of Command and event handlers | 4 | Pricing classes, Chain of Command, an event handler | coming |
| 9 | SysOperation, batch jobs and query objects | 4 | The renewal job | coming |
| 10 | Workflow, SysExtensionSerializer and unit tests | 4 | Approval workflow, unit tests, task recording | coming |
| 11 | SSRS, Excel and reporting datastores | 5 | Contract expiry report, Excel template | coming |
| 12 | Integration patterns, services, REST, SOAP, Key Vault | 6 | A custom service, REST and SOAP calls, Key Vault | coming |
| 13 | Data management: projects, mapping, composite entities | 6 | Data projects, recurring import, change tracking | coming |
| 14 | Dual-write, virtual entities and Power Platform | 6 | A virtual entity, dual-write, a business event, AI tools in X++ | coming |
| 15 | Security: privileges, duties, roles and XDS | 7 | Privileges, a duty, a role, an XDS site policy | coming |
| 16 | Performance: caching, set-based X++, Trace Parser | 7 | Caching, a set-based renewal, an index, Trace Parser | coming |
| 17 | Final review: 18 original practice questions | All | | coming |

Airtime follows the weights: four episodes for code and testing, three for integration and data, one for architecture (mostly concepts); episode 17 adds questions where airtime is short.

## Coverage: every skill to an episode

| Group | Skill (Learn wording) | Episode | Also in |
|---|---|---|---|
| 1 | Differentiate between the cloud and on-premises versions of finance and operations apps | 2 | 1 |
| 1 | Differentiate AI development tools used to extend finance and operations apps | 2 | 14 |
| 1 | Manage environments by using Lifecycle Services tools and components | 2 |  |
| 1 | Perform activities that require asset libraries | 2 |  |
| 1 | Manage package deployments between environments | 2 | 4 |
| 1 | Manage UDE developer environments in Power Platform admin center | 2 | 3 |
| 1 | Manage environments by using the Implementation Portal | 2 |  |
| 2 | Create and manage extension models | 3 | 10 |
| 2 | Manage metadata by using Application Explorer | 3 |  |
| 2 | Synchronize and troubleshoot data dictionary changes with the application database | 3 | 5 |
| 2 | Create elements by using element designers | 3 | 5, 6 |
| 2 | Perform debugging activities | 3 | 7 |
| 2 | Create, check out, review, and check in code | 4 |  |
| 2 | Maintain project artifacts | 4 |  |
| 2 | Compare code and resolve version conflicts | 4 |  |
| 3 | Create and extend forms | 6 |  |
| 3 | Create and extend menus and menu items | 6 | 9, 11 |
| 3 | Create and use label files | 6 |  |
| 3 | Create custom controls and style sheets | 6 |  |
| 3 | Create and extend operational workspaces | 6 |  |
| 3 | Create and extend tables | 5 |  |
| 3 | Create and extend views, queries, and maps | 5 | 9 |
| 3 | Create and extend data entities | 5 | 13 |
| 3 | Differentiate between tables, maps, views, queries, and data entities | 5 |  |
| 4 | Implement common structured programming constructs of X++ | 7 |  |
| 4 | Create, read, update, and delete (CRUD) data | 7 |  |
| 4 | Implement transaction scope, including by using exception handling | 7 |  |
| 4 | Implement global functions in X++ | 7 |  |
| 4 | Resolve best practice warnings | 7 |  |
| 4 | Assess the extensibility of code and apply design patterns | 7 | 8 |
| 4 | Create and extend classes | 8 |  |
| 4 | Add methods to a class | 8 |  |
| 4 | Add attributes or modifiers to a class | 8 |  |
| 4 | Implement variable scoping | 8 |  |
| 4 | Implement inheritance and abstraction concept | 8 |  |
| 4 | Implement attribute classes | 8 |  |
| 4 | Implement Chain of Command (CoC) | 8 |  |
| 4 | Implement event handler classes and delegates | 8 |  |
| 4 | Implement the SysOperation framework | 9 |  |
| 4 | Implement the SysExtensionSerializer framework | 10 |  |
| 4 | Implement query objects and the QueryBuilder class | 9 |  |
| 4 | Implement the batch framework | 9 | 12 |
| 4 | Implement the workflow framework | 10 |  |
| 4 | Create unit tests by using the SysTest framework and Task recorder | 10 |  |
| 4 | Run unit tests in Test Explorer | 10 |  |
| 5 | Create and modify report data sources and supporting classes | 11 |  |
| 5 | Implement reporting security requirements | 11 | 15 |
| 5 | Differentiate among reporting datastores | 11 |  |
| 5 | Determine when to use a specific reporting tool or platform | 11 |  |
| 5 | Create, modify, and deploy reports in finance and operations apps by using SSRS | 11 |  |
| 5 | Create and modify finance and operations apps reports by using Microsoft Excel | 11 | 13 |
| 6 | Contrast data integration patterns | 12 |  |
| 6 | Select an appropriate data integration API | 12 |  |
| 6 | Differentiate between synchronous and asynchronous patterns | 12 |  |
| 6 | Consume external web services by using RESTful APIs and Simple Object Access Protocol (SOAP) | 12 |  |
| 6 | Implement custom services | 12 |  |
| 6 | Implement Batch OData API | 12 |  |
| 6 | Set up a data project, including entity sequencing and recurring data jobs | 13 |  |
| 6 | Generate and modify field mapping between source, staging, and target | 13 |  |
| 6 | Import and export data using entities between finance and operations apps and other systems | 13 |  |
| 6 | Import and export data using composite and aggregate data entities | 13 |  |
| 6 | Monitor the status and availability of entities | 13 |  |
| 6 | Enable change tracking for entities | 13 |  |
| 6 | Integrate Microsoft Dataverse with finance and operations apps by using dual-write | 14 |  |
| 6 | Integrate Microsoft Dataverse with finance and operations apps by using virtual entities | 14 |  |
| 6 | Integrate Microsoft Power Platform with finance and operations apps | 14 | 12 |
| 6 | Integrate finance and operations apps with Microsoft Excel by using OData | 13 | 11 |
| 6 | Implement Azure Key Vault | 12 |  |
| 7 | Create privileges and add permissions | 15 | 11 |
| 7 | Create and extend duties and roles | 15 |  |
| 7 | Implement security policies | 15 |  |
| 7 | Implement Extensible Data Security (XDS) policies | 15 |  |
| 7 | Apply caching mechanisms for tables and forms | 16 |  |
| 7 | Implement global cache and singleton | 16 |  |
| 7 | Create and modify temporary tables for optimization purposes | 16 | 11 |
| 7 | Assess when to use set-based queries or row-based queries | 16 | 7 |
| 7 | Modify queries to optimize performance | 16 |  |
| 7 | Create and modify indexes for tables and views | 16 | 5 |
| 7 | Capture traces, and analyze traces by using Trace Parser | 16 |  |
| 7 | Optimize performance for data entities, data source queries, and reports | 16 |  |
| 7 | Implement Async and Sandbox frameworks | 16 |  |

## Lab notes

**The story.** Maintenance contracts for Contoso Facilities Group, a fictional company that runs its back office on Dynamics 365 Finance. Facility maintenance is outsourced to vendors under contracts per site; contracts need approval, renewal, reporting, an integration with a supplier risk service, an app on Dataverse, and row-level security per site. Every element lives in the model **ContosoFacilities** and starts with **Cpr**.

**The data.** Microsoft's demo data, company USMF, plus six fictional facility sites and around forty contracts with the existing demo vendors, and a larger generated set only for the performance episode.

**Where X++ development happens: a unified developer environment (UDE).** A sandbox environment provisioned for one developer's X++ work with the Power Platform CLI and Visual Studio. It replaces the cloud-hosted developer VMs from Lifecycle Services, has a single application server that never scales, and isn't meant for multi-user development, performance testing or large data migrations.

- **A free trial can't run X++.** Subscription-based trials for Finance and Supply Chain Management are great for learning the application as a user, but they don't support development with Visual Studio.
- **What a UDE needs:** a licence that grants finance and operations apps (for example Dynamics 365 Finance or Supply Chain Management, or the Dynamics 365 Operations Application Partner Sandbox for partners and ISVs); at least 1 GB of available Operations and Dataverse database capacity; PowerShell to provision it (the admin center can't create one today); and on your machine Visual Studio 2022 with the Power Platform tools, 16 GB free, and the System Administrator role in the environment. Episode 2 walks the route.
- **Lifecycle Services is closed to new cloud projects** since 16 February 2026 (unless Microsoft approves an exception); new customers use the Power Platform admin center.
- Later episodes also use Azure DevOps (with the finance and operations tools), an Azure subscription for Key Vault, and Entra app registrations for OData and services.

## Rules of this series

- Every product fact comes from Microsoft Learn, with the date it was checked.
- The practice questions are our own, written around our lab, never real or reconstructed exam questions. No dumps, no pass guarantees.
- Not affiliated with or endorsed by Microsoft. All lab data is fictional (Contoso).
