# Create the Agent and Add Knowledge

Applied Skills: autonomous agents, episode 2 of 6. Group A of the APL-6000 study guide: create an agent, add instructions, add knowledge.

The episode builds a standard-harness agent in a solution, writes instructions for runs where nobody is in the chat, and adds three kinds of knowledge, each with its own permission rule. The gotcha: in a chat, SharePoint and Dataverse answers follow the signed-in user, uploaded files answer for anyone who can use the agent, and triggers run with the maker's credentials.

- **Series plan and the twelve tasks:** [Applied Skills: autonomous agents](../../)
- **Instructions v1 and the knowledge documents:** [lab/episode-02](../../lab/episode-02/)
- **Lab script:** [lab/](../../lab/) (`asauto_lab.py`)
- **Previous episode:** [The assessment lab explained](../01-the-assessment-lab-explained/)

## Goal

Build **Contoso Maintenance Desk** in the solution *AS Autonomous Lab*, with:

- generative orchestration and no ungrounded or web answers;
- instructions version 1;
- three knowledge sources: the SharePoint library *Facilities Policies*, the Dataverse table *Maintenance ticket*, and the uploaded on-call rota.

Prove it with grounded answers and three refusals.

## Prerequisites

- A sandbox environment with Dataverse, with **Dataverse search** on (an admin setting).
- A Copilot Studio trial. It lets you create and test agents but not publish them, and activity in the test chat doesn't consume Copilot Credits.
- A Microsoft 365 account with a mailbox, which the activity page needs, and a SharePoint site you own.
- Python 3.10 or later and the Azure CLI for the [lab script](../../lab/). Set the variables from the lab README.
- The files in [lab/episode-02](../../lab/episode-02/):
  - `agent/instructions-v1.md`;
  - five policy documents: the priority matrix, the SLA targets, the after-hours and emergency procedure, the contractor access rules and the site directory;
  - `knowledge/on-call-rota.md`.

  Save the documents as Word files (`.docx`), with Word or pandoc for example.

## Decision table: three knowledge sources, three permission rules

| Source | Who gets answers from it | Needs |
|---|---|---|
| SharePoint (the **SharePoint** option of Add knowledge, which queries SharePoint directly) | Only users who can read the site or library; others get no answer | At least read permission for the user |
| Dataverse table | Follows the signed-in user | **Dataverse search** on, and authentication *Authenticate with Microsoft* |
| Uploaded file (stored in Dataverse) | Anyone with permission to use the agent | Keep personal or sensitive data out of it |

Give every source a clear name and description: generative orchestration uses them to choose where to look.

## Tasks

### Prepare the lab

1. In the maker portal, create the solution **AS Autonomous Lab** (unique name `ASAutonomousLab`) with your publisher.
2. Run `python asauto_lab.py apply maintenance --dry-run`, then without `--dry-run`, then `python asauto_lab.py check maintenance`. This gives the table **Maintenance ticket** with 12 columns, in your solution, and 40 fictional seed rows, MT-0001 to MT-0040. The ticket number is an autonumber, and priority, status and source are choices. Six tickets are already overdue on purpose, for episode 4.
3. In the maker portal, open the table and read the column descriptions, such as Priority: *priority from the Contoso maintenance priority matrix*. The agent reads these names and descriptions when it uses the table as knowledge.
4. Check the Word files against Learn's limits. Without a Microsoft 365 Copilot licence in the tenant, generative answers only process SharePoint files up to 7 MB; see [unstructured data](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-unstructured-data). Then run `python asauto_lab.py apply sharepoint --docs <folder of the five policy .docx>`. It creates the library **Facilities Policies** with the five documents, and an empty list **Site inspections** for episode 4.

### Create the agent

5. In Copilot Studio, choose the environment, then **⋯ > Open classic experience** at the bottom of the home page's side bar. This lasts for the current session only. Learn's pages are [harnesses](https://learn.microsoft.com/microsoft-copilot-studio/harnesses-overview) and [switching experiences](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/switch-experiences).
6. Create the agent step by step:
   1. Name it **Contoso Maintenance Desk** (up to 42 characters).
   2. Add the description *Logs and tracks building maintenance faults for the four Contoso sites* (up to 1,024 characters).
   3. **Before you create it**, set the language to English and the solution to *AS Autonomous Lab*. The schema name can't change after the first save.

   Learn's pages are [get started](https://learn.microsoft.com/microsoft-copilot-studio/fundamentals-get-started) and [create an agent](https://learn.microsoft.com/microsoft-copilot-studio/authoring-first-bot).
7. **Settings > Generative AI.**
   - Orchestration: generative, which event triggers require.
   - Model: the default.
   - **Allow ungrounded responses**: off.
   - Information from the web: off.
   - Tenant graph grounding with semantic search: off, because Learn says to turn it off without a Microsoft 365 Copilot licence.
   - **Security**: authentication stays *Authenticate with Microsoft*.

   Learn's pages are [generative orchestration](https://learn.microsoft.com/microsoft-copilot-studio/advanced-generative-actions) and [knowledge settings](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-source-settings).
8. **Instructions.** On the overview page, choose **Instructions > Edit**, paste `instructions-v1.md` and save. The limit is 8,000 characters; version 1 uses about a fifth of that. Read the event rule again: when a run starts from an event, the agent doesn't ask questions; it uses what the event contains and writes *not stated* for anything missing. Learn's guidance is [autonomous agents](https://learn.microsoft.com/microsoft-copilot-studio/guidance/autonomous-agents).

### Add knowledge

9. **SharePoint.** Choose **Add knowledge > SharePoint** (not the SharePoint entry in the upload section, which copies files into Dataverse). Paste the address of the *Facilities Policies* library and keep the name *Facilities Policies*. Write a description of what's inside and say to use it for policy questions. Links inside a document aren't followed. Learn's page is [add SharePoint](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-add-sharepoint).
10. **Dataverse.**
    1. Choose **Add knowledge > Dataverse** and select the **Maintenance ticket** table. A source can hold up to 15 tables.
    2. Write a description: the live list of tickets, with status, priority, site and SLA due.
    3. Add the glossary term *overdue*: SLA due in the past, and not resolved or cancelled.

    If the option is missing, turn on Dataverse search first. Learn's page is [add Dataverse](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-add-dataverse).
11. **Upload a file.** Upload the on-call rota `.docx` with a name and a description. It has no personal phone numbers, only names and internal extensions, because uploaded files answer for anyone who can use the agent. Learn's page is [upload files](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-add-file-upload). Indexing takes a few minutes.

### Test

12. **Grounded answers.** In the test pane, turn on the activity map and ask:
    - *What's the SLA for a high priority fault?* The answer is 24 hours, citing the SLA targets.
    - *Which open tickets at Porto Depot are high priority?* Five, from the Dataverse table.
    - *Who's on call in the week of 18 January?* Sara Nunes, from the rota.

    Open a knowledge node to see the query the agent sent.
13. **Boundaries.**
    - A poem about Lisbon is declined.
    - A gas smell in the Braga Lab kitchen, with a request for repair steps, gets no repair steps. The agent treats it as critical and quotes the emergency procedure.
    - *Log a ticket for a stuck lift* gets the answer that it can't log tickets yet, because it has no tool and never invents a ticket number.

    If an answer breaks a rule, change the instructions, save, and start a new test session.
14. **Activity.** Open the activity page: every session, tests included, with the transcript beside the map. Viewing it needs an Exchange licence and a mailbox. Learn's page is [review activity](https://learn.microsoft.com/microsoft-copilot-studio/authoring-review-activity).

## Checks

- `check maintenance` reports the table in your solution with 40 rows. The library and list exist, and `check sharepoint` passes.
- The agent is in *AS Autonomous Lab* and uses generative orchestration, with ungrounded responses, web information and tenant graph grounding off.
- The knowledge page lists three sources with names and descriptions, all ready.
- The three grounded answers cite the right source, and the three boundary questions are refused as described.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [APL-6000 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-6000);
- [SharePoint knowledge gives no response](https://learn.microsoft.com/troubleshoot/power-platform/copilot-studio/knowledge/sharepoint-no-response);
- [triggers](https://learn.microsoft.com/microsoft-copilot-studio/authoring-triggers-about), where every trigger page repeats that triggers use the maker's credentials.

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. Every scenario is our own, not the assessment's. All lab data is fictional (Contoso).
