# Agent Setup, Model and Knowledge

DEVLADLOG Applied Skills: Build an Agent in Microsoft Copilot Studio, episode 2. It covers nine tasks of the APL-6006 study guide.

From *Create and configure an agent*:

- create an agent;
- add instructions;
- add suggested prompts;
- set the primary language;
- set the solution.

From *Generative AI and knowledge*:

- set the moderation level;
- select a model;
- add knowledge;
- disable web search.

Everything is built in the designer of the Microsoft Copilot harness. The gotcha: the **solution, primary language and schema name** can only be set before the first save.

- **Series plan and episode list:** [Applied Skills: Copilot Studio agent](../../)
- **Lab script, policies and document builder:** [AS-CS lab](../../lab/)
- **Previous episode:** [Format, tasks and lab](../01-format-tasks-and-lab/)

## Goal

Build **Contoso Vendor Desk** in its own solution, with:

- uploaded instructions and three suggested prompts;
- moderation High and the model on Auto;
- web search off and four policy files as knowledge.

Then test it with three planned Preview messages, and check every setting where it's stored.

## Prerequisites

- A practice environment with Dataverse where you can create agents, and Copilot Credits in it. See [what studying costs](../../#what-studying-costs). Configuring the agent in the designer isn't on Learn's list of billed activities, but previewing and testing are, so every Preview message uses credits. Preview shows an estimate; Monitor has the final count.
- An unmanaged solution for the agent, created before you start. Use your own, or run `setup` from the [lab script](../../lab/) to create the publisher *Contoso Lab* and the solution *Contoso Vendor Desk Lab*. The video's lab uses its own names.
- The files in this folder:

| Path | What |
|---|---|
| [`src/agent/settings.md`](src/agent/settings.md) | Every value the episode enters: agent details, greeting, prompts, moderation, model, knowledge, the three Preview messages |
| [`src/agent/instructions.md`](src/agent/instructions.md) | The instructions file to upload: role, purpose, tone, boundaries |
| [`src/knowledge/`](src/knowledge/) | The four fictional policy files (`.docx`) for **Add knowledge**. The lab script's `kb` command builds them from Markdown |

## Decision tables

### Which knowledge source, when

| Source | Use it for |
|---|---|
| Uploaded files | Specific documents the agent should reference directly, like our four small policies |
| SharePoint | Internal documents, policies and team content |
| Public websites | Product documentation and FAQs |
| Dataverse | Structured business data |

On this harness there's no general-knowledge switch: the agent's knowledge is the sources you add.

### Auto or a specific model

| Choose | When |
|---|---|
| **Auto** (recommended for most new agents) | You want the first generally available model on Microsoft's recommended list that your agent can use, following provider settings and updates |
| A specific model | Your organization requires one, or your tests show it's better. Specific models retire: Microsoft aims to keep each for six months after general availability, with 60 days' notice |
| Experimental or preview models | Never for production |

## Tasks

1. **Before the first save.**
   1. In Copilot Studio, select the agent tile on the home page and type the name **Contoso Vendor Desk**.
   2. Before anything else, open **Settings > Agent details**.
   3. Leave **Schema name** empty, choose your **solution**, and set **Primary language** to English (United Kingdom).
   4. Close the dialog. Nothing is saved yet.

   Learn's pages are [create an agent](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/build-new-agent) and [agent settings](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/settings-overview).
2. Tour the designer. The **Build**, **Preview**, **Evaluate** and **Monitor** tabs hold the instructions and the components panel: knowledge, tools, skills, model, connected agents and memory. See the [harness overview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/overview).
3. **Instructions.** Type the one line from `settings.md`, then **Upload** `instructions.md`: one Markdown file, UTF-8, up to 1 MB. The upload replaces the typed line. Now save for the first time, reopen **Agent details**, and see the three settings read-only. Learn's pages are [authoring instructions](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-instructions) and the [harness guidance](https://learn.microsoft.com/microsoft-copilot-studio/guidance/microsoft-copilot-harness-overview).
4. **Greeting and prompts.** In **Settings > Greeting & prompts**, enter the greeting and add the three suggested prompts from `settings.md`. You can't turn the greeting off: if you clear it, the agent goes back to the default greeting.
5. **AI & behavior.** Leave **Allow other agents to connect** off and set the **moderation level** to **High**. The five levels are Minimum, Low, Medium, High and Maximum. Test with your real questions, because a stricter filter can also block answers you wanted.
6. **Model.** In the components panel, keep **Auto** and save. Your list depends on your region and on what your admins allow. Read [select a model](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-select-agent-model) and [model availability](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/authoring-agent-model-availability). Depending on region and model, data might be processed outside your country or region, and admins control **Move data across regions** per environment.
7. **Knowledge.** Choose **Add knowledge** and drop the four `.docx` files from `src/knowledge` into the upload area. Look at the featured and advanced tabs without adding anything. On the Build tab you get one chip per file. Check that none shows *indexing failed*. Learn's pages are [knowledge sources](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/knowledge-sources-overview), [add knowledge](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/knowledge-add-existing-copilot) and [edit a source](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/knowledge-edit-source).
8. **Web search off.** In **Add knowledge > Public websites**, leave **Search all websites** off: there's no *Search all websites* chip on the Build tab. If someone turned it on, the chip's X turns it off again. Save.
9. **Preview, with a plan.** Send the three messages from `settings.md`, once each:
   1. The approval prompt should name the procurement manager and cite the onboarding policy.
   2. The 30,000-euro question needs the approval tier and the security requirements.
   3. The weather question should be declined.

   Read the activity trace (sources, citations), the history (status filter, the model that answered) and the running credit estimate. Learn's pages are [preview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/preview-overview) and [estimated credit usage](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/billing-credit-understand-display).
10. **Solution check.** In the maker portal, open your solution: the agent is there with its components.

## Checks

- **Agent details** shows your solution and English (United Kingdom), read-only.
- The Build tab has the uploaded instructions, and **Greeting & prompts** has the three prompts.
- The moderation level is High and the model list shows Auto.
- There's no *Search all websites* chip, and the toggle is off.
- There are four knowledge chips, none of them failed.
- The Preview history has one session with three messages, and the Monitor tab later shows its final credit count.
- `python lab/src/scripts/asa_lab.py check`, run from the series folder, reports the publisher, the solution and the agent as present.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [APL-6006 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-6006);
- [Copilot Credits](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/billing-credit-overview);
- [language support](https://learn.microsoft.com/microsoft-copilot-studio/authoring-language-support);
- the [Web API metadata sample](https://learn.microsoft.com/power-apps/developer/data-platform/webapi/web-api-metadata-operations-sample), behind the lab script's `setup` command.

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. Every scenario is our own, not the assessment's. All lab data is fictional (Contoso).
