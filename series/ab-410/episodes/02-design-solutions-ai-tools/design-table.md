# Supplier Onboarding: the design table (AB-410 episode 2)

Contoso Facilities Group onboards suppliers by e-mail and spreadsheets. This is the episode's design, from the brief to the lifecycle. All names are fictional.

## 1. Requirements, with people in them

| Who | Needs | How often | What goes wrong today |
|---|---|---|---|
| Buyer | Capture a supplier at a trade fair, on a phone, in seconds | Daily, at fairs | Leads get lost |
| Procurement lead | One place for every application, its documents and its stage, with reminders when documents expire | Daily | Documents expire unnoticed |
| Finance reviewer | A recorded approval for large or high-risk suppliers | Weekly | Nobody can prove who approved what |
| Supplier (later phase) | Upload their own documents instead of e-mailing them | Per application | Documents arrive by e-mail, in any format |

## 2. Requirements mapped to components

| Requirement | Component | Episode |
|---|---|---|
| Structured data with relationships, security and auditing | Dataverse tables | 3 |
| A back office for many records, forms, views and dashboards | Model-driven app: Supplier Onboarding Hub | 5 |
| A focused, phone-first experience for buyers | Canvas app: Supplier Scout | 6, 7 |
| Notifications, approvals and schedules | Cloud flows | 8, 9 |
| Steps that need reading or judgement, such as summarizing an application | Prompts and prompt columns, and an agent where conversation helps | 4, 10, 11 |
| An external site for suppliers | Power Pages: named as an option, not built | — |

Not on the list, on purpose: custom code, an external database, a separate reporting tool. Every extra component is something to secure, license and maintain.

## 3. A pattern for each step (Learn's three AI-first patterns)

| Step | Pattern | How |
|---|---|---|
| Intake | Fully autonomous | A flow creates the record and notifies the owner |
| Document check | Agent-assisted | AI reads and summarizes; a buyer handles what's unclear |
| Risk review | Human-assisted | A prompt column prepares a summary; a person reads it |
| Approval | Human decision, recorded | An approval flow |
| Expiry reminders | Fully autonomous | A scheduled flow |

The hand-offs, where a step moves from automation to a person, are where the design effort goes.

## 4. Built-in agents before custom ones

| Built-in option | What it gives | What it needs |
|---|---|---|
| Managed agents in Copilot Studio (for example Document Processor) | Prebuilt agent solutions, installed from *Agents > Install a managed agent* | Connections to authenticate, configuration to complete |
| AI in model-driven apps | Form fill assistance, natural language grid and view search, row summaries | The environment's feature settings; Power Apps premium licence for Power Apps model-driven apps |
| Agents in Power Pages | Site agents | A trial, then Copilot Studio capacity |

Build a custom agent only for what these don't cover.

## 5. Extensibility, and who builds it ("no cliffs")

| Need | Extension | Built by |
|---|---|---|
| An external API that isn't in the connector catalog | Custom connector (reusable in Power Apps, Power Automate, Copilot Studio and Logic Apps) | A developer, in IT or at an ISV |
| A control that doesn't exist | Power Apps component framework (PCF) | A developer |
| Server-side rules on every channel, named business operations | Dataverse plug-ins, custom APIs | A developer |
| A specialized model | Bring your own model in prompt builder | An AI or ML engineer |
| A pro-code agent | Microsoft 365 Agents SDK | A developer |

For Contoso so far: none of these. Every requirement is covered by built-in components.

## 6. Environments

| Type | Use it for |
|---|---|
| Production | The live solution: backed up, supported |
| Sandbox | Test and user acceptance; can be copied and reset |
| Trial | Short evaluations that expire |
| Developer | One maker's own work; now managed environments only (unmanaged developer environments are deprecated) |
| Default | Everyone's personal productivity, never business solutions |

Contoso: development (unmanaged solution), a sandbox for test, production; each with Dataverse, in a region where the planned AI features are available.
