# Plan Integrations, Identity and Audiences

AB-620 Exam Prep, episode 2 of 14. Skills 1.1.1, 1.1.2 and 1.1.7: plan the integration with enterprise systems, the identity strategy and the audiences. The brief is a procurement assistant, the Contoso Procurement Concierge. The episode decides between knowledge, a tool or a connected agent for each need, and whose identity each one uses. It then plans sign-in and channels, and creates the solution before the first agent. Nothing uses Copilot Credits: the episode is design, read-only views and one solution.

- **Series plan, episode list and coverage table:** [AB-620 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-620

## What is here

| Path | What |
|---|---|
| `src/design/concierge-integrations.draft.yaml` | The first draft of the decision record. The checker fails it with two errors, on purpose |
| `src/design/concierge-integrations.yaml` | The fixed record: nine needs, each with what it asks for, its component, tool type, name and description, identity, status, and what would unblock it |
| `src/design/decision_record.py` | The checker. `check <record> [--notes]` checks a record against the rules on Microsoft Learn and exits 1 on any ERROR. `matrix <record>` prints one line per need |
| `src/scripts/ab620_lab.py` | Read-only lab check: the publisher, the solution AB620 Agent Lab, the agent (created in episode 3), the Contoso Procure tables and the threshold variables |
| `src/scripts/dvlite.py` | A minimal Dataverse Web API client |
| `tests/` | Tests for the checker (one per rule) and for the lab check, offline |

## Goal

For every need of an agent, decide whether it calls for knowledge, a tool or a connected agent. Decide whose identity it uses, and write names and descriptions that the agent can route by. Plan sign-in and channels for the audience. Have the solution and preferred solution ready before the first agent exists.

## Prerequisites

- Your development environment with Dataverse, and the publisher of the series (for example *Contoso Facilities Group*, prefix `cpr`). The lab check also reports the Contoso Procure tables from the Power Platform build-along ([1A](../../../power-platform-build/episodes/01a-plan-environments-solution/), [1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/)), used from episode 3.
- Access to Copilot Studio, for example a trial, and System Administrator in the environment.
- Python 3.10 or later: `pip install -r requirements.txt -r requirements-test.txt`. The Azure CLI for the lab check.

## Tasks

1. **Lab check, before.** Set the environment variables, then run the check:
   ```
   $env:DATAVERSE_URL = 'https://<your environment>.crm.dynamics.com'
   $env:DATAVERSE_ACCESS_TOKEN = az account get-access-token --resource $env:DATAVERSE_URL --query accessToken -o tsv
   python src/scripts/ab620_lab.py check
   ```
   The publisher is there. AB620 Agent Lab and the agent are *not created yet*.
2. **Harness.** Choose the harness for the brief. Microsoft Copilot fits longer, multistep work with reasoning, tools and files. Customer Conversation is for customers by chat or phone. Standard is for fixed topics and rules. The Concierge serves internal buyers with many tools, so it uses Microsoft Copilot.
3. **Knowledge, tool or connected agent.** For each need in the brief, ask what a good response looks like:
   - An answer from content calls for knowledge.
   - Current data or a change calls for a tool: a connector, an MCP server, a workflow, or Foundry, Fabric or Work IQ.
   - Specialist judgment calls for a connected agent.
4. **Check the draft.** Run `python src/design/decision_record.py check src/design/concierge-integrations.draft.yaml`. It fails with two errors. R2's description says neither what the tool does nor when to use it. R9's connected agent has a tool that uses maker-provided credentials.
5. **Fix it.** Compare with `src/design/concierge-integrations.yaml`:
   - R2 now says what it does, when to use it, what it returns, and that it doesn't change the request.
   - R9's tools use end-user credentials.
   Then run `check` on it (PASS) and `matrix`, and write the routing tests for episode 3, such as *Who owns PR-1042? → Purchase request lookup*.
6. **Identity.** For each tool, decide between end-user credentials (each user reaches only their own data) and maker-provided credentials (everyone reaches what the maker can). Note the two exceptions:
   - A workflow called by an agent runs its connector actions with the user's connections.
   - Sharing the parent agent is enough to invoke its connected agents, so a connected agent's maker-provided tools return the maker's data to anyone.
7. **Sign-in and channels.** On the Microsoft Copilot harness, sign-in is *No authentication* or *Authenticate with Microsoft*. Teams works in personal chats only. *Require secured access* removes the demo website.
8. **Where the agent lives.** In the admin center, read your environment's type and region (read only), and check it against Learn's data location list.
9. **Settings plan.** Write the Concierge's plan for episode 3:
   - Authenticate with Microsoft.
   - Allow other agents to connect: off.
   - Solution: AB620 Agent Lab, chosen before the first save. Schema name, solution and primary language are locked after the first save.
   - Channels: Microsoft Copilot and Teams.
10. **Solution.** In Copilot Studio, open *... > Solutions*. Create the unmanaged solution **AB620 Agent Lab** (unique name `AB620AgentLab`) with your publisher. Back on the list, use *Set preferred solution* to choose it.
11. **Lab check, after.** Run `python src/scripts/ab620_lab.py check` again: the solution is present, unmanaged, version 1.0.0.0, with 0 components. Then run the tests: `python -m pytest -q tests/python`.

## Checks

- The draft reports `FAIL  2 errors` and the final record reports `PASS  0 errors` in 9 needs.
- `matrix` lists R1 to R9, and what would unblock each blocked need.
- The lab check shows AB620 Agent Lab, and it is your preferred solution.
- Quick check:
  - A buyer asks for a request's current status: knowledge or tool? A tool.
  - An unshared connected agent with author authentication: safe? No; use user authentication on its tools.
  - Secured access on: is the demo website there? No; clients need a secret or a token.
- The tests report `23 passed`.

## Microsoft Learn pages used

- [AB-620 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-620)
- Harnesses: [overview](https://learn.microsoft.com/microsoft-copilot-studio/harnesses-overview) · [customer conversation](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/overview-customer-conversation) · [build a new agent](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/build-new-agent)
- Integration module: [identify capability](https://learn.microsoft.com/training/modules/design-integration-strategies-agents-github-copilot/2-identify-capability-business-need) · [compare agent tools](https://learn.microsoft.com/training/modules/design-integration-strategies-agents-github-copilot/3-compare-agent-tools) · [confirm identity and access](https://learn.microsoft.com/training/modules/design-integration-strategies-agents-github-copilot/4-confirm-identity-access) · [write capability descriptions](https://learn.microsoft.com/training/modules/design-integration-strategies-agents-github-copilot/5-write-capability-descriptions)
- Tools and knowledge: [Work IQ](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/add-work-iq) · [Foundry IQ](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/foundry-iq-connect) · [MCP server](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-add-mcp-server) · [workflow as a tool](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-add-workflow) · [connected agents](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/add-agent-connected)
- Identity and audiences: [end-user authentication](https://learn.microsoft.com/microsoft-copilot-studio/configure-enduser-authentication) · [agent identities](https://learn.microsoft.com/microsoft-copilot-studio/govern-agents-identities-overview) · [agent accounts](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-agent-account) · [identity strategy](https://learn.microsoft.com/training/modules/design-governance-security-strategy-copilot-studio/4-identity-authentication-strategy) · [settings](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/settings-overview) · [channels](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/publication-channels-overview) · [data location](https://learn.microsoft.com/microsoft-copilot-studio/data-location)
- ALM: [solutions](https://learn.microsoft.com/microsoft-copilot-studio/authoring-solutions-overview) · [agents and solutions](https://learn.microsoft.com/troubleshoot/power-platform/copilot-studio/lifecycle-management/agents-solution-mapping) · [ALM guidance](https://learn.microsoft.com/microsoft-copilot-studio/guidance/alm)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
