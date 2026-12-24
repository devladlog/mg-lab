# Cloud Flows from Zero to Pro: Triggers, Expressions, Data Operations

Power Platform Live, episode 9. Five Power Automate cloud flows built from zero in a solution, each one read back in its run history: an expression playground, a data pipeline (Parse JSON, Filter array, Select, Join, CSV and HTML tables), a loop compared with Select, XPath over an XML delivery note, and a Dataverse trigger with select columns and a trigger condition. The gotcha: Filter array compares text case-sensitively.

- **Guides on devladlog.com:** [Power Automate cloud flows](https://www.devladlog.com/articles/power-automate/2025-01-20-power-automate-cloud-flows-fundamentals/) · [Advanced expressions and functions](https://www.devladlog.com/articles/power-automate/2025-05-19-advanced-expressions-functions-techniques/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/flow/` | The five flow definitions, in the shape of flows exported from a solution |
| `src/samples/requests.json` | Five fictional purchase requests to paste into the manual trigger (one has the site `porto` in lower case) |
| `src/samples/delivery-note.xml` | A fictional supplier delivery note for the XML flow |
| `src/tools/runflow.py` | Runs a definition offline and prints every action's output and the number of actions that ran |
| `src/tools/flowsim09.py` | This episode's extensions to the simulator: more expression functions, `xml` and `xpath`, Join, Parse JSON schema checks, CSV tables |
| `tests/python/` | The simulator (`flowsim.py`) and the tests that run all five flows through it |

## Goal

Build five cloud flows in your own environment and prove, from the run history, that each one does what it should: expressions that survive missing values, a data pipeline without loops, a filter that doesn't drop rows because of letter case, and an automated flow that only runs when a request is submitted.

## Prerequisites

- A Power Platform environment where you can create solutions and cloud flows, for example a [standard trial environment](https://learn.microsoft.com/power-platform/admin/trial-environments) or a sandbox. Since 15 November 2026 the free Power Apps Developer Plan no longer creates a developer environment; standard trial environments remain available.
- The four manual flows use only built-in actions. The fifth flow uses the Dataverse connector (premium) and Office 365 Outlook, and needs a purchase request table with a request number, a total and a status choice. The table from [Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) has these columns (`cpr_requestnumber`, `cpr_total`, `cpr_status`); with your own table, change the names in the definition.
- Python 3.10 or later, for the offline runner and the tests.

## Tasks

1. **Expressions.** In a solution, create an instant cloud flow **PPL09 Expressions**, triggered manually, with one text input named *Requests JSON*. Add a Compose action named **Requests** with `json(triggerBody()?['text'])`, then one Compose per expression, as in `src/flow/PPL09Expressions.json`: `first`, `length`, `toUpper`, `substring`, `coalesce`, `formatDateTime`, `addDays`, `and`, `if`, `take` and `union`. Test it manually and paste the content of `src/samples/requests.json`.
2. **The question mark.** In a copy of the sample, delete the `neededBy` property of the second request. `outputs('Requests')[1]['neededBy']` now fails the action, because the property doesn't exist; `coalesce(outputs('Requests')[1]?['neededBy'], 'not set')` returns *not set*, for a missing property and for a null value alike.
3. **Data operations.** Create **PPL09 Data operations** with the same trigger and Requests action. Add **Parse JSON** with a schema generated from the sample, then make `number`, `site`, `total` and `status` required. Add two **Filter array** actions for submitted requests in Porto: one that compares `item()?['site']` with `'Porto'`, one that compares `toLower(item()?['site'])` with `'porto'`. Count both with `length`. Add **Select** (map mode, three columns, with `coalesce` for the missing date), a second Select in text mode for the request numbers, **Join** with `, `, **Create CSV table** and **Create HTML table**.
4. **The gotcha.** Test with the sample. Write down both counts before you read the next step.
5. **Schema check.** Test again with a copy of the sample where the second request has no `site`. The run must fail at Parse JSON, with a message that names the missing property.
6. **Loop or Select.** Create **PPL09 Loop or Select**: two variables (a float total and an array of numbers) filled in an **Apply to each**, and, in a parallel branch, two Select actions that return the same numbers. Compare the outputs and the number of actions in the run.
7. **XML.** Create **PPL09 Delivery note XML** with a text input. Convert it with `xml(...)`, then use `xpath` three times: `/delivery/line/sku/text()`, `sum(/delivery/line/qty)` and `string(/delivery/@supplier)`. Build a one-line summary with `join`. Test with `src/samples/delivery-note.xml`.
8. **A Dataverse trigger with a condition.** Create the automated flow **PPL09 Request submitted** with the Dataverse trigger *When a row is added, modified or deleted*: change type *Modified*, your purchase request table, scope *Organization*, select columns = the status column only. In the trigger's settings, add the trigger condition `@equals(triggerOutputs()?['body/cpr_status'], 726060001)` (use your own choice value for *Submitted*). Add a Compose with the summary and a *Send an email (V2)* to yourself.
9. **Test the trigger.** Create a request as a draft, then change its status to submitted, then edit another column of the same request. Read the run history.
10. **Concurrency, read only.** Open the trigger settings of the Dataverse flow and look at concurrency control without turning it on. On the loop flow, turn on concurrency for Apply to each with a degree of 5 and test again.
11. **Licensing.** If the Dataverse flow belongs to a Power Apps app, associate it with the app (flow details, *Associated apps*); otherwise its owner needs Power Automate Premium.
12. **Offline.** Run the definitions in a terminal:

    ```
    python3 src/tools/runflow.py src/flow/PPL09Expressions.json src/samples/requests.json
    python3 src/tools/runflow.py src/flow/PPL09DataOps.json src/samples/requests.json Count_exact_case Count_any_case Create_CSV_table Join_numbers
    python3 src/tools/runflow.py src/flow/PPL09LoopVsSelect.json src/samples/requests.json
    python3 src/tools/runflow.py src/flow/PPL09DeliveryNoteXml.json src/samples/delivery-note.xml
    ```

## Checks

- PPL09 Expressions: one green run; *First number* is `PR-02501`, *Number digits* is `02501`, *Needed or default* is `not set`, *Sites* is `["Porto", "Lisbon", "Faro"]`.
- PPL09 Data operations: *Count exact case* is **2** and *Count any case* is **3** (PR-02503 has the site `porto`). The CSV table has a header row and three lines; the joined numbers are `PR-02501, PR-02503, PR-02505`.
- The run with a request without a site fails at Parse JSON and skips everything after it.
- PPL09 Loop or Select: the loop and the Select branch list the same five numbers; the loop total is 6296.15; the loop alone runs 2 actions per item.
- PPL09 Delivery note XML: `Northwind Safety Supplies: 54 units, SKUs PPE-100, PPE-210, TL-330`.
- PPL09 Request submitted: one run for the change to submitted, no run for the draft or for the later edit.
- The tests pass: `pip install -r requirements-test.txt` and then `python -m pytest -q tests/python`.

## Microsoft Learn pages used

- [Overview of cloud flows](https://learn.microsoft.com/power-automate/overview-cloud)
- [Get started with triggers](https://learn.microsoft.com/power-automate/triggers-introduction)
- [Customize your triggers with conditions](https://learn.microsoft.com/power-automate/customize-triggers)
- [Optimize Power Automate triggers](https://learn.microsoft.com/power-automate/guidance/coding-guidelines/optimize-power-automate-triggers)
- [Use expressions in conditions](https://learn.microsoft.com/power-automate/use-expressions-in-conditions)
- [Reference guide to workflow expression functions](https://learn.microsoft.com/azure/logic-apps/expression-functions-reference)
- [Use data operations](https://learn.microsoft.com/power-automate/data-operations)
- [Use data operations (coding guidelines)](https://learn.microsoft.com/power-automate/guidance/coding-guidelines/use-data-operations)
- [Limits of automated, scheduled and instant flows](https://learn.microsoft.com/power-automate/limits-and-config)
- [Implement parallel execution](https://learn.microsoft.com/power-automate/guidance/coding-guidelines/implement-parallel-execution)
- [Understand platform limits](https://learn.microsoft.com/power-automate/guidance/coding-guidelines/understand-limits)
- [Flow runtime errors and recommendations](https://learn.microsoft.com/troubleshoot/power-platform/power-automate/flow-run-issues/flow-runtime-errors-recommendations)
- [Trigger flows when a row is added, modified or deleted](https://learn.microsoft.com/power-automate/dataverse/create-update-delete-trigger)
- [Associate flows with apps](https://learn.microsoft.com/power-automate/associate-flow-to-app)
- [Power Automate licensing FAQ](https://learn.microsoft.com/power-platform/admin/power-automate-licensing/faqs)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
