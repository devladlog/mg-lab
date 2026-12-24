# Design Solution Components and Monitoring

AB-400 Exam Prep, episode 3. It covers objective 1.2 of *Build Power Platform solutions* (15–20%), the eight sub-skills of *design solution components*:

- reusable Power Apps components (generative pages, code components, client scripts);
- plug-ins and custom APIs;
- custom connectors and MCP servers;
- automations;
- integrations;
- code apps;
- agents;
- monitoring with alerts and Application Insights.

The episode starts with contracts and then picks the right component for each job in Contoso Budget Guard. The gotcha: a form script, or a flow alone, never enforces a rule that must hold for every caller.

- **Series plan and episode list:** [AB-400 Exam Prep](../../)
- **Previous episode:** [Design the technical architecture](../02-design-technical-architecture/)

## Goal

Write and check a contract for every component before any code: inputs, outputs, errors, identity and telemetry. Then choose the component for each requirement, and design the first alert rules and the Application Insights traces.

## Prerequisites

- Python 3.10 or later with [`requirements-test.txt`](requirements-test.txt) to run the contract checker and its tests. No tenant is needed.
- For tasks 6 and 7: read access to the Power Platform admin center's **Monitor** area in an environment of your own. Alert rules need a **managed** environment.

| Path | What |
|---|---|
| [`src/design/contracts/`](src/design/contracts/) | Ten fictional component contracts: the plug-in, the custom API `cpr_ReserveBudget`, the budget check flow, the nightly snapshot function, the PCF gauge, the code app, the supplier connector, the ERP sync and the Budget Advisor agent |
| [`src/scripts/check_contracts.py`](src/scripts/check_contracts.py) | Checks every contract: each section is present, every input and output has a name and a type, and every error says how a caller sees it. `--strict` exits 1 while a contract has an open (TBD) item |
| [`tests/python/`](tests/python/) | Offline tests of the checker and the contracts |

## Decision tables

### Five components, five jobs

| Component | Runs | Best for | Pitfall |
|---|---|---|---|
| Generative page | Model-driven app | A first draft from a prompt | Taking it as final |
| Code component (PCF) | Browser, solution | UI beyond native controls | External calls make it premium |
| Client script | Browser, form events | Instant UX behaviour | Using it to enforce |
| Plug-in | Dataverse, table event | Logic that must always run | Blocking needlessly |
| Custom API | Dataverse, on demand | One rule, many callers | Copies of the rule |

Synchronous logic can stop a save. Asynchronous logic must happen, but not on the user's path, and its failures land as system jobs that someone must own.

### Four integration patterns

| Pattern | Direction | Best for | Pitfall |
|---|---|---|---|
| Custom connector | Platform ↔ API | One API definition, reused | HTTP calls per flow |
| MCP server | Agent ↔ Dataverse | Open questions over Dataverse | An action per question |
| Custom API in | External → Dataverse | One stable, typed entry point | Direct table writes |
| Webhook or queue | Dataverse → external | Events, sync or decoupled | Sync calls to flaky APIs |

### The phrase that decides

| The question says | The answer is |
|---|---|
| "Every caller", whichever app or integration | Server side: a plug-in, or a custom API backed by one |
| "Callable from several places" | A custom API |
| "No conversation involved" | A cloud flow |
| "When the user asks the agent" | An agent flow |
| "Last week's failure" | Application Insights (the plug-in trace log keeps 10 KB per run for 24 hours) |

## Tasks

1. **The contract first.** Read the module [design extensible solution components](https://learn.microsoft.com/training/modules/design-power-platform-components/). Then open `src/design/contracts/reserve-budget-api.yaml` and find the five parts. Its two errors are deliberately different: a broken request raises an exception (HTTP 400 for Web API callers), while an over-budget request returns `Reserved = false` with a reason.
2. Run `python src/scripts/check_contracts.py`. Expect *10 contracts: 9 complete, 1 open, 0 malformed*; the open one is the Budget Advisor agent's identity and telemetry, decided in episode 16. Then run it with `--strict` (exit 1) and `python -m pytest tests/python -q`.
3. **The user experience.** Read [generative pages](https://learn.microsoft.com/power-apps/maker/model-driven-apps/generative-pages), which can be authored only in some regions, and [code components](https://learn.microsoft.com/power-apps/developer/component-framework/overview). Fill in the first decision table from memory.
4. **The server.** Read the [event framework](https://learn.microsoft.com/power-apps/developer/data-platform/event-framework) and [custom APIs](https://learn.microsoft.com/power-apps/developer/data-platform/custom-api). Say when a step is synchronous PreValidation and when it's asynchronous PostOperation.
5. **Connectors and MCP.** Read [custom connectors](https://learn.microsoft.com/connectors/custom-connectors/), the [Dataverse MCP server](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-mcp) (billed when agents built outside Copilot Studio call it) and [code apps](https://learn.microsoft.com/power-apps/developer/code-apps/overview).
6. **Monitor, read only.** In the Power Platform admin center, open **Monitor**:
   - look at the products and their metric cards: for model-driven apps, app open success rate and session count; for code apps, data request success rate; for cloud flows, success rate;
   - open one app's resource pane. The **new alert rule** link appears only in managed environments.

   Learn's pages are [monitoring Power Apps](https://learn.microsoft.com/power-platform/admin/monitoring/monitor-power-apps) and [app performance](https://learn.microsoft.com/power-apps/maker/common/monitor-app-performance).
7. **Alert rules.** Read [alerts](https://learn.microsoft.com/power-platform/admin/monitoring/alerts). An alert rule has these parts:
   - a product and a scope (environment or resource);
   - a metric, a threshold and a severity;
   - e-mail to up to five people.

   Rules work only in managed environments, on daily aggregates (hourly is in preview). Open the alert rule panel and cancel. Then design Budget Guard's first three rules from the contracts' telemetry sections: the flow's success rate, the code app's data request success rate, and the agent's session success rate.
8. **Application Insights.** Read [exporting to Application Insights](https://learn.microsoft.com/power-platform/admin/set-up-export-application-insights), which needs managed environments, and [ILogger in plug-ins](https://learn.microsoft.com/power-apps/developer/data-platform/application-insights-ilogger). A plug-in gets `ILogger` from the service provider (`Microsoft.Xrm.Sdk.PluginTelemetry`) and writes structured traces: which rule fired, for which request, with which values.

## Checks

- The checker reports 10 contracts, 9 complete, 1 open, and the tests pass.
- You can answer the episode's four questions:
  - **C**: an over-budget rule for every save, which the code app also pre-checks, is a custom API backed by a plug-in, plus a synchronous step.
  - **B**: open questions about Dataverse data from an agent go to the Dataverse MCP server, cost included.
  - **B**: why a request was rejected eight days ago is in Application Insights traces written with ILogger.
  - **B**: several backend steps started by what a person told the agent are an agent flow.
- You can explain why you layer both: alerts are broad and shallow trip wires, and traces are narrow and deep.

## Microsoft Learn pages used

All the pages linked in the tasks, plus the [AB-400 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-400). Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
