# Design the Technical Architecture

AB-400 Exam Prep, episode 2 of 18. Objective 1.1, design the technical architecture, has nine sub-skills. This episode applies them to the brief of **Contoso Budget Guard**. It covers the five component categories, out of the box before code, where business logic lives, and standard, virtual or elastic tables. It also covers the impact of security features, identities for people and jobs, deterministic or agentic methods, the user experience options, and Foundry or Copilot Studio. A business rule with scope Entity is proved against the Web API.

- **Series plan, episode list and coverage table:** [AB-400 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-400

## What is here

| Path | What |
|---|---|
| `src/design/budget-guard-components.yaml` | The component map: each requirement (R1 to R8) with its categories, approach, whether out of the box covers it, and the episode that builds it |
| `src/design/prompt.txt` | The *AB400 Justification triage* prompt: a closed list of categories plus *Needs review*, a suggestion that a person confirms |
| `src/scripts/ab400_02_lab.py` | The lab helper. `check` reports what the episode builds (read only). `ensure-demo-row` creates the row for the sharing task. `probe-rule` posts a sole-source request with no justification straight to the Web API. `teardown [--dry-run]` deletes only the rows whose title starts with `AB400-02` |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client |
| `tests/` | Offline tests for the lab helper against an in-memory fake |

## Goal

Decompose a requirement before choosing a tool, and prove that a rule is enforced on the server. Build the security pieces for "analysts see their own business unit": a role at the right depth, an owner team and one shared row. Know when an elastic or virtual table is the right answer.

## Prerequisites

- Your development environment with the Contoso Procure tables and seed data from the Power Platform build-along ([1A](../../../power-platform-build/episodes/01a-plan-environments-solution/), [1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/)), and the empty solution **AB400 Lab** from episode 1, with the same publisher.
- System Administrator in that environment, and one extra test user who never needs to sign in (the episode uses a fictional persona, Alex Demo).
- Python 3.10 or later and the Azure CLI for the lab helper.

## Tasks

1. Read `src/design/budget-guard-components.yaml`. For each requirement, name its categories (data, logic, security, integration, UX) and ask Learn's three questions:
   - Does a standard feature model it?
   - Can configuration express it?
   - Does it reach a system with no connector?
2. In **AB400 Lab**, add the existing *Purchase request* table without all its objects. This creates a dependency on Contoso Procure, on purpose.
3. **Business rule (R2).** On *Purchase request*, create *AB400 Sole source needs justification*. The condition is *Sole source* equals Yes and *Justification* contains no data. The action is *Show error message* on Justification. Set the scope to **Entity**, then save and activate it.
4. **Probe it.** Set the environment variables, then run the probe:
   ```
   $env:DATAVERSE_URL = 'https://<your environment>.crm.dynamics.com'
   $env:DATAVERSE_ACCESS_TOKEN = az account get-access-token --resource $env:DATAVERSE_URL --query accessToken -o tsv
   python src/scripts/ab400_02_lab.py probe-rule
   ```
   You get an HTTP 4xx with your rule's message, and nothing is created. With the scope set to *All forms* the row would be created; the script says so and deletes its own probe.
5. **Elastic table (R3).** In AB400 Lab, create *Budget event* with type **Elastic** under advanced options. Find the columns Dataverse adds: *Time to live* (`ttlinseconds`) and *Partition ID*. Add *Event type* and *Amount*. 90 days is a time to live of 7,776,000 seconds.
6. **Virtual table (R5).** Start *New > Table > Virtual table* to see the connector choices, then cancel. Decide virtual table or connector for the supplier price list.
7. **Security (R4).** In the admin center, create the business unit **Contoso Finance** under the root. Create the role **AB400 Budget Analyst** with member's privilege inheritance set to *Team privileges only*. Give it these privileges:
   - Purchase request: read at business unit; create and write at user; append and append to at business unit.
   - Cost centre: read at organization.
   Create the owner team **Budget Approvers** in Contoso Finance, add your test user, and assign it the role.
8. **Share one row.** Run `python src/scripts/ab400_02_lab.py ensure-demo-row`. Share that row (owned by you, in the root business unit) read-only with the test user, then open **Check access** and read the reason.
9. **Governance and identities.** Read the environment's managed environment status and its data policies, and change nothing. Open *Settings > Users + permissions > Application users*: each one points at an app registration or a managed identity, and has roles like any user.
10. **Prompt (R6).** In the prompt builder, create *AB400 Justification triage* from `src/design/prompt.txt` and test it with the sample. Run it twice: the reason can be worded differently, which is what non-deterministic means.
11. Run `python src/scripts/ab400_02_lab.py check`, then the tests: `pip install -r requirements-test.txt` and `python -m pytest -q tests/python`.

## Checks

- `probe-rule` reports the rule's message and that nothing was created.
- `check` reports the solution, the activated rule, an *Elastic* table, the business unit, the team with its member, and the role.
- Check access shows that the test user can read the shared row because it was shared.
- You can name the five traps:
  - A form-scoped rule doesn't protect the API.
  - An elastic table won't roll back a PostOperation error, so validate in PreValidation.
  - A virtual table has no Dataverse row-level security.
  - A filter in one app isn't a security boundary.
  - A custom connector in the non-business data policy group breaks a flow that also uses business connectors, at run time.
- The tests report `4 passed`.

## Clean up (when the series is done)

`python src/scripts/ab400_02_lab.py teardown --dry-run`, then without `--dry-run`. Remove the business rule, the test user's team membership and the prompt in the portals. The table, unit, team and role stay for later episodes.

## Microsoft Learn pages used

- [AB-400 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-400) · [module: design Power Platform architectures](https://learn.microsoft.com/training/modules/design-power-platform-architectures/)
- Business rules: [create a business rule](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-create-business-rule) · [business rules on forms](https://learn.microsoft.com/power-apps/maker/model-driven-apps/create-business-rules-recommendations-apply-logic-form)
- Tables: [elastic tables (developers)](https://learn.microsoft.com/power-apps/developer/data-platform/elastic-tables) · [create elastic tables](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-elastic-tables) · [virtual tables](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-virtual-entities) · [virtual table limits](https://learn.microsoft.com/power-apps/maker/data-platform/limits-tshoot-virtual-tables)
- Security: [roles and privileges](https://learn.microsoft.com/power-platform/admin/security-roles-privileges) · [how access is determined](https://learn.microsoft.com/power-platform/admin/how-record-access-determined) · [group teams](https://learn.microsoft.com/power-platform/admin/manage-group-teams) · [check access](https://learn.microsoft.com/power-apps/user/access-checker) · [sharing limits](https://learn.microsoft.com/power-platform/admin/managed-environment-sharing-limits) · [data policies](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention) · [application users](https://learn.microsoft.com/power-platform/admin/manage-application-users) · [managed identity](https://learn.microsoft.com/power-platform/admin/managed-identity-overview)
- AI and UX: [Copilot geographical availability](https://learn.microsoft.com/power-platform/admin/geographical-availability-copilot) · [generative pages](https://learn.microsoft.com/power-apps/maker/model-driven-apps/generative-pages)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
