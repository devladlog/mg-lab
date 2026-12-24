# DEVLADLOG Applied Skills: Build an Agent in Microsoft Copilot Studio

A six-episode prep series for the Microsoft Applied Skills assessment **Build an agent in Microsoft Copilot Studio** (study guide APL-6006), significantly updated on 13 November 2026: it's now about agents on the **Microsoft Copilot harness**. Episode 1 explains the assessment; episodes 2 to 5 build all 21 tasks of the study guide once, step by step, in a real lab; episode 6 is a timed 45-minute practice run on an original scenario.

- **Credential:** https://learn.microsoft.com/credentials/applied-skills/build-an-agent-in-microsoft-copilot-studio/
- **Study guide:** https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-6006
- **Learning path:** [Create agents with the Microsoft Copilot harness in Microsoft Copilot Studio](https://learn.microsoft.com/training/paths/create-agents-github-copilot-harness-copilot-studio/)
- **Videos:** https://www.devladlog.com/videos/ · [YouTube](https://www.youtube.com/@momentogalatico?sub_confirmation=1)

## Who it's for

Makers and functional consultants preparing for the assessment, who want to build every task once in a real lab before they sit it.

## The assessment at a glance

| | |
|---|---|
| Credential | Microsoft Applied Skills: Build an agent in Microsoft Copilot Studio (intermediate; App Maker, Functional Consultant) |
| Replaces in practice | *Create agents in Microsoft Copilot Studio*, retired on 8 July 2026 (topics, trigger phrases, nodes, entities); Learn names no official successor |
| Format | A lab: a virtual machine connected to a live environment; typically 12 to 16 tasks given in emails; 45 minutes, a limited extension on request; no save and resume |
| Scoring | Points for tasks done right, usually one each; the pass mark varies; results within minutes in your Learn profile; one bar per skill area, no per-task feedback |
| Retakes | 72 hours after your last attempt; a launched lab counts as an attempt |
| Expiry | Applied Skills credentials don't expire |
| Rules | The candidate agreement forbids sharing, summarizing or recording any task, using AI in any way to assist you, and brain dumps |

## The 21 tasks and the episodes

Six groups, no percentage weights. The group IDs are ours.

| Group | Tasks | Episodes |
|---|---|---|
| G1 Create and configure an agent in Copilot Studio | 5 | 2 |
| G2 Configure generative AI and knowledge | 4 | 2 |
| G3 Create and configure skills | 2 | 3 |
| G4 Create and configure an agentic workflow | 5 | 4 |
| G5 Configure tools | 4 | 3, 4 |
| G6 Share and publish an agent | 1 | 5 |

| Group | Task (Learn wording) | Taught in | Practised in |
|---|---|---|---|
| G1 | Create an agent | 2 | 6 |
| G1 | Add instructions | 2, 3, 4 | 6 |
| G1 | Add suggested prompts | 2 | 6 |
| G1 | Set the primary language of the agent | 2 | 6 |
| G1 | Set the solution for the agent | 2 | 6 |
| G2 | Set the content moderation level for an agent | 2 | 6 |
| G2 | Select a model for an agent | 2 | 6 |
| G2 | Disable web search | 2 | 6 |
| G2 | Add knowledge sources | 2 | 6 |
| G3 | Create or update a skill | 3 | 6 |
| G3 | Delete a skill | 3 | 6 |
| G4 | Add and remove workflow steps | 4 | 6 |
| G4 | Configure workflow steps | 4 | 6 |
| G4 | Configure inputs and outputs | 4 | 6 |
| G4 | Interact with humans and agents | 4 | 6 |
| G4 | Monitor workflows | 4, 5 | 6 |
| G5 | Add a tool to an agent | 3, 4 | 6 |
| G5 | Configure inputs to a tool | 3, 4 | 6 |
| G5 | Configure outputs from a tool | 3, 4 | 6 |
| G5 | Update agent instructions to reference the tool | 3, 4 | 6 |
| G6 | Share an agent | 5 | 6 |
| — | Evaluate agent performance; configure the agent for production (in the credential overview, not the task list) | 5 |  |

## Episodes

| # | Episode | Materials |
|---|---|---|
| 1 | Copilot Studio Applied Skill: format, tasks, lab | [task card](episodes/01-format-tasks-and-lab/) |
| 2 | Agent setup, model and knowledge | [task card](episodes/02-agent-setup-model-knowledge/) · [lab script](lab/) |
| 3 | Copilot Studio skills and tools | [task card, skills and skillcheck](episodes/03-skills-and-tools/) |
| 4 | Agentic workflows: steps, humans, monitoring | coming |
| 5 | Share, publish and evaluate an agent | coming |
| 6 | Timed 45-minute practice run | coming |

## What studying costs

On the standard harness, billing starts after you publish. On the **Microsoft Copilot harness**, credits are charged from the moment you start building: previewing and testing an agent, creating something from a description, and generating and running evaluations. Workflows charge 0.13 credits per action plus their AI steps. Building on the canvas isn't on Learn's list of billed activities; describing the agent in natural language, testing in the preview and evaluations are. A Microsoft 365 Copilot licence doesn't cover any of this, and without credits there's no Preview and no test runs. So:

- Get Copilot Credits for your practice environment (for example a pay-as-you-go billing plan for Copilot Studio; the meter is one US cent per credit).
- Give every practice session a credit budget; rehearse clicks for free and send each prompt once. Azure budgets send alerts but don't stop consumption; Learn also documents a monthly limit per agent once it has used some credits.
- Watch the Preview tab's running estimate, and the Monitor tab for the final count.

## The lab we build

**Contoso Vendor Desk**, an agent for a fictional vendor management office, in its own solution: it answers from four fictional vendor policies; it gets three skills, each added a different way; it gets two tools, a Dataverse lookup of vendor requests and a workflow that submits a request, answers the agent at once and, for 25,000 euros or more, asks a finance approver by email; then it's evaluated, published to Teams and Microsoft 365, and shared with a colleague who can use it but not edit it.

## What you need

The learning path's prerequisites are a shopping list for your practice lab: an environment where you can create, evaluate and publish agents and workflows (a sandbox with Dataverse); Copilot Credits in that environment; a Microsoft 365 account with an Outlook mailbox and Teams; and permission to install an agent in Teams or Microsoft 365 Copilot.

## Study tips

- Study the harness learning path first. The study guide's supporting modules teach the older way (the standard harness, topics, agent flows), so treat them as background.
- Primary language and solution can only be set **before the first save**.
- Before you book: re-read the study guide the week you sit it, build all 21 tasks once by hand, run the connectivity check on your own computer, read every email first, and submit before you leave.

## Rules of this series

- Not affiliated with or endorsed by Microsoft. It never shows the real lab, and no series can guarantee a pass.
- All names, vendors and numbers are fictional (Contoso).
