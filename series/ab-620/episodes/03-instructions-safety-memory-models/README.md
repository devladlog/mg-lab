# Agent Instructions, Safety, Memory and Models

AB-620 Exam Prep, episode 3. It covers skills 1.4.1 to 1.4.4 of domain 1:

- reference tools and knowledge from the agent instructions;
- configure safety and access;
- turn on memory;
- choose a model.

The episode builds the **Contoso Procurement Concierge** on the Microsoft Copilot harness, with a credit budget for every Preview message. The gotcha: naming a policy in the instructions doesn't fetch it. The agent can't open what its knowledge can't retrieve.

- **Series plan and episode list:** [AB-620 Exam Prep](../../)
- **Previous episode:** [Plan integrations, identity and audiences](../02-plan-integrations-identity-audiences/)

## Goal

Create the Concierge in the solution *AB620 Agent Lab* before the first save. Check its instructions against its real components before uploading them. Add the policies as SharePoint knowledge and a Dataverse lookup tool, remove Work IQ, and set sign-in, moderation, the greeting, memory and the model. Test with two planned Preview prompts.

## Prerequisites

- A Dataverse environment with the solution **AB620 Agent Lab** (episode 2) and the Contoso Procure tables of [Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/), with its seed data.
- **Copilot Credits** in that environment, for example a pay-as-you-go billing plan for Copilot Studio. Configuring on the canvas and in settings isn't on Learn's list of billed activities. Previewing and testing, creating with natural language and evaluations are, so each Preview prompt uses credits. Preview shows an estimate; Monitor has the final count.
- A SharePoint site where you can create a folder and upload files.
- Python 3.10 or later with [`requirements.txt`](requirements.txt), plus the Azure CLI for the lab check.

| Path | What |
|---|---|
| [`src/instructions/concierge-instructions.md`](src/instructions/concierge-instructions.md) | The instructions to upload: role, how to answer, boundaries; tools and knowledge named exactly |
| [`src/instructions/concierge-instructions.draft.md`](src/instructions/concierge-instructions.draft.md) | The first draft, which the check rejects |
| [`src/agent/concierge.yaml`](src/agent/concierge.yaml) | What the agent has at the end of the episode: knowledge, tool, removed Work IQ, memory, model |
| [`src/knowledge/`](src/knowledge/) | Eight fictional Contoso procurement policies, CFG-PRC-01 to CFG-PRC-08, in Markdown |
| [`src/scripts/check_instructions.py`](src/scripts/check_instructions.py) | Compares the instructions with the agent's components and the policy titles. It checks the Learn limits (one UTF-8 .md up to 1 MB) and warns above 1,200 words |
| [`src/scripts/make_policy_docs.py`](src/scripts/make_policy_docs.py) | Turns the policies into Word files with descriptive names and titles, such as *CFG-PRC-02 Three Quotes Rule.docx* |
| [`src/scripts/ab620_lab.py`](src/scripts/ab620_lab.py) | Lab checks: `check`, `sample` (a seed request to ask about), `requests`, `cleanup` |
| [`tests/python/`](tests/python/) | Offline tests of the check and the lab script |

## Decision tables

### Agent settings on this harness

| Tab | What it holds |
|---|---|
| Agent details | Schema name, solution, primary language: read-only after the first save |
| AI & behavior | Moderation level (Minimum, Low, Medium, High, Maximum), *Allow other agents to connect* |
| Safety & access | Authentication (*No authentication*, or *Authenticate with Microsoft*), web channel security (Secret 1 and Secret 2), user feedback |
| Greeting & prompts | The greeting: say it's an AI agent, what it helps with, that it can be wrong, and where a person decides |

### Memory: what to know

| Question | Answer |
|---|---|
| Where is it turned on? | The **Memory** toggle in the Build tab's components panel |
| Who sees a memory? | Only that user. Memories are kept per tenant, environment, agent and user |
| Is memory a source of authority? | No. It can't grant a permission, bypass an approval or answer a policy question |
| Memory off: are memories deleted? | No. Saving and use stop; memories are deleted after 28 days of inactivity, or in the portal |

## Tasks

1. **Create the agent.** Go to **Agents > New agent** and type **Contoso Procurement Concierge**. Then, under **Settings > Agent details** and *before the first save*, check that the solution is *AB620 Agent Lab*. Create the agent step by step, because natural-language creation is billed. Learn's pages are [build a new agent](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/build-new-agent) and [settings](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/settings-overview).
2. **Check the instructions.** Run this check on the draft:

   ```
   python src/scripts/check_instructions.py src/instructions/concierge-instructions.draft.md --manifest src/agent/concierge.yaml --knowledge src/knowledge
   ```

   It fails: a tool isn't named exactly, and a travel policy the agent can't retrieve is referenced. Run it on `concierge-instructions.md`: it passes and prints the word count.
3. **Upload.** In the Build tab, choose **Instructions > Upload**. The file replaces the current instructions, and the instructions load on every turn. Learn's page is [authoring instructions](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-instructions).
4. **Knowledge.** Run `python src/scripts/make_policy_docs.py src/knowledge out`. Upload the eight Word files to a SharePoint folder named **AB620 Procurement Policies**, then add the folder under **Knowledge > Add knowledge > SharePoint** as *Procurement policies*. Learn's pages are [knowledge sources](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/knowledge-sources-overview) and [add knowledge](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/knowledge-add-existing-copilot).
5. **The tool.** Choose **Add a tool > Connectors > Microsoft Dataverse > List rows from selected environment** on Purchase Requests.
   - Name it **Purchase request lookup**, the exact name from the instructions.
   - Write a description that says when to call it.
   - Leave the inputs filled by the AI.
   - Set the permission to *Always allow*, since it's read only.

   In Preview it runs with your connection. For users, end-user credentials mean each buyer sees what their Dataverse role allows.
6. **Work IQ.** It's added to every new agent on this harness. Read its workloads and write settings, then remove it. Learn's page is [Work IQ](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/add-work-iq).
7. **Two Preview prompts, once each.**
   1. Get a request number with `python src/scripts/ab620_lab.py sample`.
   2. Ask *do I need three quotes for a 4,000 euro furniture order?* The answer cites the Three Quotes Rule.
   3. Ask for the status of the sample request: the trace shows the lookup tool.

   Learn's pages are [preview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/preview-overview), [testing](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-test-bot) and [the activity trace](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-activity-trace).
8. **Agent limit.** After that first use, look at the per-agent limit in the Power Platform admin center: **Licensing > Copilot Studio > Manage agents**. An agent must consume some credits before it can get a limit, and an Azure budget alerts without stopping usage. Learn's pages are [managing usage](https://learn.microsoft.com/power-platform/admin/manage-usage-microsoft-copilot-harness), [credits](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/billing-credit-overview) and [the credit display](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/billing-credit-understand-display).
9. **Safety and access.** Make these settings, then save and publish:
   - **Authenticate with Microsoft**;
   - leave the web channel secrets alone;
   - turn user feedback on;
   - set moderation to the level your policy needs;
   - write a greeting that discloses what the agent is.

   Learn's pages are the training units on [content moderation](https://learn.microsoft.com/training/modules/plan-responsible-ai-strategy-copilot-studio/3-configure-content-moderation), [guardrails and transparency](https://learn.microsoft.com/training/modules/plan-responsible-ai-strategy-copilot-studio/5-design-guardrails-transparency) and the [governance model](https://learn.microsoft.com/training/modules/design-governance-security-strategy-copilot-studio/2-understand-governance-model).
10. **Memory.** Turn **Memory** on and save. In Preview, state a harmless preference, such as answers in three lines. Start a new chat, ask a policy question, then open the memory portal and delete the memory. Learn's pages are the [memory overview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/memory-overview) and [managing memory](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/memory-manage).
11. **Model.** Keep **Auto**, which picks the first generally available model on Microsoft's list within your provider settings. If you compare with a specific model, send the same question once in a new chat and compare duration, model and estimate in the history. Learn's page is [select a model](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-select-agent-model). Preview and experimental models need an environment setting, and experimental ones also need *Move data across regions*.
12. **Monitor.** Open the Monitor tab. Its credit figure is the accurate one, processed a few times a day.

## Checks

- `python -m pytest tests/python -q` passes. `ab620_lab.py check` shows the publisher, the solution and the agent as present.
- The draft instructions fail the check and the final ones pass.
- The Concierge has one knowledge source and one tool, and no Work IQ.
- The policy answer cites its policy, and the status answer shows the lookup tool in the trace.
- You can answer the quick check:
  - The solution can't change after the first save; fix it from the solution explorer.
  - Memory off doesn't delete memories.
  - Auto skips a provider's models when the provider isn't allowed.

## Microsoft Learn pages used

All the pages linked in the tasks. Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
