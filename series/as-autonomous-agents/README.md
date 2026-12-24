# DEVLADLOG Applied Skills: Enhance Agents with Autonomous Capabilities

A six-episode prep series for the Microsoft Applied Skills assessment **Enhance agents with autonomous capabilities** (study guide APL-6000): a 45-minute lab in Copilot Studio. Episode 1 explains the assessment; episodes 2 to 5 build all twelve tasks on one event-driven agent, **Contoso Maintenance Desk**; episode 6 is a timed practice run on a different, original scenario, with review questions.

- **Credential:** https://learn.microsoft.com/credentials/applied-skills/enhance-agents-with-autonomous-capabilities/
- **Study guide:** https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-6000
- **Learning path:** [Enhance autonomous agents](https://learn.microsoft.com/training/paths/enhance-autonomous-agents/) (three modules)
- **Lab script, documents and flow specifications:** [lab/](lab/)
- **Videos:** https://www.devladlog.com/videos/ · [YouTube](https://www.youtube.com/@momentogalatico?sub_confirmation=1)

## Who it's for

Makers and developers who have built a first Copilot Studio agent and a cloud flow, and who are preparing for the assessment or building event-driven agents at work.

## The assessment at a glance

| | |
|---|---|
| Credential | Microsoft Applied Skills: Enhance agents with autonomous capabilities (intermediate, Copilot Studio) |
| Format | A hands-on lab: 45 minutes, extra time on request; usually 12 to 16 tasks given as e-mails; any method or tool unless an e-mail says otherwise; one session, then submit |
| Scoring | Most tasks are worth one point; scored on the result, not on how you did it; the pass mark varies from lab to lab; no weights per skill area |
| Rules | Don't share, summarize or post assessment tasks; using AI to assist you in an assessment is misconduct; the lab tenant is only for the assessment |

## The twelve tasks and the episodes

The IDs are ours.

| # | Task (Learn wording) | Taught in | Practised in |
|---|---|---|---|
| A1 | Create an agent | 2 | 6 |
| A2 | Configure agent instructions | 2, 4, 5 | 6 |
| A3 | Add knowledge | 2 | 6 |
| B1 | Create an agent flow | 3, 5 | 6 |
| B2 | Configure alerts and notifications for the autonomous actions | 3, 4, 5 | 6 |
| B3 | Test agent flow execution | 3, 5 | 6 |
| B4 | Add an agent flow as a tool | 3 | 6 |
| C1 | Add and configure event triggers (Dataverse, Outlook, SharePoint, Microsoft Teams) | 4 | 6 |
| C2 | Schedule an agent to run by using a recurrence trigger | 4 | 6 |
| C3 | Configure payload instructions | 4 | 6 |
| D1 | Implement error handling in the agent flow | 5 | 6 |
| D2 | Configure human-in-the-loop interaction (message nodes, question nodes, Adaptive Cards) | 5 | 6 |

## Episodes

| # | Episode | Materials |
|---|---|---|
| 1 | The assessment lab explained | [task card](episodes/01-the-assessment-lab-explained/) |
| 2 | Create the agent and add knowledge | [task card](episodes/02-create-the-agent-and-add-knowledge/) · [instructions v1, knowledge documents](lab/episode-02/) |
| 3 | Agent flows as tools, with alerts | [task card](episodes/03-agent-flows-as-tools-with-alerts/) · [instructions v2, flow specifications AF1 and AF2](lab/episode-03/) |
| 4 | Event triggers and payloads | [instructions v3, AF3, AF4, trigger payloads](lab/episode-04/) |
| 5 | Error handling and human-in-the-loop | [instructions v4, AF1 v2, AF3 v2, the emergency topic](lab/episode-05/) |
| 6 | Timed 45-minute practice run and review | [practice brief, documents, reference build and self-check](lab/episode-06/) |

## Harnesses: why the classic experience

Copilot Studio builds agents on harnesses (Microsoft Copilot, Customer Conversation, standard), and the harness affects billing, features and capabilities. This credential's study guide talks about agent flows, payload instructions and topic nodes, which on Learn are standard harness features, so the series builds in the **classic experience** (*Open classic experience* applies to the current session). Its sister credential, *Build an agent in Microsoft Copilot Studio*, moved to the Microsoft Copilot harness on 13 November 2026.

## What it costs to practise

A Copilot Studio trial lets you create agents and test them in the test chat, but not publish; an expired trial can be extended by 30 days. Activity in the test chat doesn't consume Copilot Credits, and test runs from the flow designer or the test chat don't consume capacity. The whole series runs that way. Once an agent is published, each trigger payload is billed like a message (Learn's rates: an agent action 5 credits, agent flow actions 13 credits per 100).

## The lab: Contoso Maintenance Desk

A maintenance desk for the fictional Contoso Facilities Group, with four sites in Portugal. Fault reports arrive by e-mail, in a Teams channel and from site inspections in SharePoint; a priority change in Dataverse and a weekday schedule start the agent too. The agent has instructions, payload instructions and three knowledge sources. Four agent flows create tickets, look them up, escalate them and post an overdue digest. Every action leaves an alert in Teams, and critical tickets wait for an on-call manager's decision. Everything is built in a sandbox environment, with one account, in test mode.

## A study plan

1. Learn's learning path: three modules that match the study guide.
2. This series in order, building along in your own trial and sandbox.
3. The timed practice run in episode 6, to see whether 45 minutes is enough for you.
4. Before you book: run the connectivity check, and re-read the credential page and the study guide. Learn wins over anything in this series.

## Rules of this series

- Practice material built in a lab tenant with fictional Contoso data; our own scenarios, never real assessment tasks.
- No pass guarantee. Not affiliated with or endorsed by Microsoft.
