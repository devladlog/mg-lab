# Agent Flows as Tools, with Alerts

Applied Skills: autonomous agents, episode 3 of 6. Group B of the APL-6000 study guide, in its wording: **B1** create an agent flow, **B2** configure alerts and notifications for the autonomous actions, **B3** test agent flow execution, **B4** add an agent flow as a tool.

In episode 2, the maintenance agent answered questions and correctly refused to log a ticket, because it had no way to do it. Now it gets two tools. The first is an agent flow that creates a ticket in Dataverse and tells the facilities team in Teams; the second looks a ticket up. You test both in the flow designer, add them to the agent, and then meet the two mistakes that break agent flow tools most often.

- **Series plan and the twelve tasks:** [Applied Skills: autonomous agents](../../)
- **Instructions v2 and the flow specifications AF1 and AF2:** [lab/episode-03](../../lab/episode-03/)
- **Lab script:** [lab/](../../lab/) (`asauto_lab.py`)
- **Previous episode:** [Create the agent and add knowledge](../02-create-the-agent-and-add-knowledge/)

## Goal

Turn a fault report into a real ticket: an agent flow that writes a Dataverse row through strict lookups, answers the agent in real time, and then posts a Teams alert that a person can trace back to the run. Add a second flow that looks a ticket up. Then prove both in the designer and in the test chat.

## Prerequisites

- **Contoso Maintenance Desk** from [episode 2](../02-create-the-agent-and-add-knowledge/) in the solution *AS Autonomous Lab*, with instructions v1, its three knowledge sources, and the table *Maintenance ticket* with the 40 seed tickets from the [lab script](../../lab/). Agent flows aren't supported in Dataverse for Teams environments.
- A Copilot Studio trial. Activity in the test chat and test runs from the flow designer don't consume Copilot Credits.
- A Teams team for the alerts with the channels *Facilities Ops* and *On-call*; the series calls the team *Contoso Facilities (lab)*.
- The choice values of your table: run `python asauto_lab.py check maintenance` from the lab folder. The specifications use the publisher prefix 72606; if the check prints other values, use those.

## Tasks

### Create the ticket flow (B1)

1. **The four rules.** Learn lists what an agent flow needs to be a tool:
   - it starts with the trigger **When an agent calls the flow** and answers with the action **Respond to the agent**;
   - the response is in real time, so the action's *Asynchronous response* setting stays off;
   - it's **published** before you add it;
   - it responds within the 100-second action limit. Slower work goes after the response: Learn says those actions keep running, up to the flow run limit of 30 days.
2. **Create it from the agent.** On the agent's **Tools** page, select **Add a tool**, and under *Create new* choose **Agent flow**. The designer opens with the two required cards. Name the flow **Create maintenance ticket** and give it the description from AF1: what you'll recognize in the tools list and in the activity map.
3. **Eight inputs, each with a description.** Add the eight text inputs from the AF1 table: Title, Site, Asset, Category, Priority, Description, ReportedBy and Source. The agent fills them on its own and reads the descriptions to do it, so the descriptions matter more than the names. The site description ends with *If the report names another place, pass it exactly as written*: the flow, not the model, decides what a valid site is (episode 5 shows why).
4. **The map: labels in, choice values out.** Between the two cards, add a **Compose** renamed *Choice values* and paste the JSON map from AF1: sites, priorities, sources and SLA hours (4, 24, 72 and 168, from the SLA targets document). Add a second Compose, *SLA due*, that adds the priority's hours to the current time. Each lookup uses square brackets without a question mark, which is strict: if a label isn't in the map, the expression fails instead of quietly writing an empty value. A ticket with no priority is worse than a failed run, because nobody notices it.
5. **Add a new row.** Add Microsoft Dataverse **Add a new row** on the *Maintenance tickets* table. Title, asset, category, description and reported by come straight from the inputs. Enter the site, priority and source lookups in the expression editor, where you can pick the input from dynamic content inside the expression. Status is *New*, the SLA due date is the *SLA due* output, and *Escalated* is *No*.
6. **Respond to the agent, in real time.** The response returns four text outputs: the ticket number from the new row, the SLA due time converted from UTC to Lisbon time and formatted for people, the status *created*, and a message the agent can use as it is (expressions in AF1). In the card's **Settings** > **Networking**, check that **Asynchronous response** is off. That's the default for a flow created from Copilot Studio, but Learn's page on modifying existing flows warns that an asynchronous flow makes the agent fail.

### Alerts for the autonomous actions (B2)

7. **Put the trace in the flow.** When the agent does something on its own, a person should see it without opening Copilot Studio. Learn's guidance for autonomous agents: don't rely on instructions to prevent unauthorized actions, and keep audit logging and monitoring. An instruction like *always tell the team* works most of the time; a Teams post inside the flow runs every time a ticket is created, from any trigger. Put it after the response, so the agent never waits for Teams.
8. **Post the alerts.** After **Respond to the agent**, add a Compose, *Alert text*, with the `concat()` expression from AF1: the ticket number in bold, priority, site and category, the title, the source, the SLA due time in Lisbon time, and the run identifier `workflow()?['run']?['name']`. Then Microsoft Teams **Post message in a chat or channel**: post as **Flow bot** in the channel *Facilities Ops*. Add a **Condition**: if the priority is *High* or *Critical*, a second post goes to *On-call*, starting with *On-call attention*. Teams accepts simple HTML, so bold and line breaks work.

### Test it (B3)

9. **Test in the designer.** Save, then **Test** > **Manually**: the designer asks for the eight inputs, exactly what the agent would send. Enter a lift stuck between floors at Lisbon HQ, category *Lifts*, priority *High*, source *Desk*, and run the flow. Every card turns green, and each one opens to show its inputs and outputs. After the response, the Teams posts arrive in *Facilities Ops* and, because the priority is high, in *On-call*.
10. **Run history and the flow checker.** The run history lists the test run with its status and duration: a few seconds, far below 100. The run identifier in the Teams post matches this run. The **flow checker** shows no errors or warnings; it's the quickest way to catch an expression typo. In the maker portal, the table has a new row with the next ticket number, high priority, status *New* and an SLA due time.

### Add it as a tool (B4)

11. **Publish, add and describe.** Publish the flow: a draft can't be added. On the agent's **Tools** page, **Add a tool** > **Flow**: the flow is listed because it has the right trigger and response (if a flow is missing from this list, check those two cards first). **Add and configure**, and give the tool the description from AF1: generative orchestration reads it to decide when to call the tool.
12. **Point the instructions at the tool.** Add the *Tools* paragraph from `lab/episode-03/agent/instructions-v2-tools.md` below the *Knowledge* paragraph of version 1. Type **/** in the editor to insert each tool as a reference, so the name in the text is the tool itself. *Once* matters: when an agent retries a step, a second call means a duplicate ticket and a second alert.
13. **The agent logs its first ticket.** In the test chat, report: *The cold room door at Braga Lab won't close properly and the alarm keeps beeping. Sara, lab manager.* The activity map shows the call to *Create maintenance ticket*. Open the tool node: site Braga Lab, asset the cold room door, category *Building*, a priority from the matrix, source *Chat*, reported by Sara. The answer quotes the ticket number and the SLA due time from Dataverse and the flow.
14. **The status tool.** Build **Get ticket status** from AF2: one text input, *Number*; Dataverse **List rows** filtered on the ticket number, returning at most one row; and a condition on whether anything came back. On the yes branch, a response with seven outputs (found, ticket number, title, site, priority, status and SLA due, with the formatted labels for priority and status). On the no branch, a second response with **the same seven outputs**: Learn says the response action can be used in several branches, but with the same outputs in each. Publish it, add it as a tool and add its line to the instructions.
15. **Ask about tickets.** In the test chat, ask *What's the status of MT-0007?*: the map shows the status tool with seven outputs, and the answer quotes them. Ask about *MT-9999*: the no branch runs, and the agent says there's no such ticket instead of guessing. The Dataverse knowledge from episode 2 could also answer status questions; the tool is more precise for one exact ticket, and its description tells the orchestrator when to prefer it.

### The two gotchas

16. **Rename an input, break the tool.** Rename the input *Number* to *TicketNumber* and publish. Ask the same question: the agent fails with *binding key not found*. Learn's agent error reference: when an agent flow's inputs change (added, removed or renamed), remove the tool and add it again, so Copilot Studio has the correct list of inputs. Remove *Get ticket status* from the tools, add it again, and ask once more.
17. **The 100-second limit.** Add a **Delay** of 2 minutes before *List rows* (a stand-in for a slow contractor system) and publish. Ask for a status: after about 100 seconds the agent gives up with *flow action timed out*. The flow may still be running in the background, but the agent has already told the user it failed. Remove the delay and publish again. The fix for a slow step is to return what the agent needs first and do the slow part after **Respond to the agent**, as the ticket flow's alerts already do.
18. **Both flows in the solution.** Open *AS Autonomous Lab*: the agent and both agent flows are there, with connection references for Dataverse and Teams. Agent flows are included in solutions, with drafts, versioning, export and import. If a flow is missing, use **Add existing** > **Automation** > **Cloud flow** before you export.

## Checks

- *Create maintenance ticket* and *Get ticket status* are published and listed under the agent's tools, and the instructions reference both with **/**.
- The designer test created a ticket and posted to *Facilities Ops* and *On-call*, and the post's run identifier matches the run history.
- In the test chat, the Braga Lab report created a ticket, MT-0007 returned its status, and MT-9999 returned *found: no*.
- You reproduced *binding key not found* and fixed it by removing and re-adding the tool.
- Quick check:
  - A flow isn't offered under **Add a tool** > **Flow**. What do you check first? Its trigger and response cards, and that it's published.
  - Where do you put a slow action? After **Respond to the agent**.
  - Why post the alert from the flow and not from the instructions? The flow runs it every time, from any trigger; instructions aren't a control.

## What a tool call costs, once published

From Learn's billing rates for the standard harness: when generative orchestration calls a flow, that's one agent action (5 Copilot Credits), plus the flow's own actions at 13 credits per 100 actions. The ticket flow runs about ten actions, so the flow part is around one credit per ticket. In the test chat and in designer tests, none of it is billed. The expensive surprises in agent flows are prompts and reasoning models, which Learn meters separately, even in tests.

## Microsoft Learn pages used

- [APL-6000 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-6000)
- Agent flows: [create an agent flow](https://learn.microsoft.com/microsoft-copilot-studio/advanced-flow-create) · [agent flows as tools](https://learn.microsoft.com/microsoft-copilot-studio/flow-agent) · [modify an existing flow for an agent](https://learn.microsoft.com/microsoft-copilot-studio/flow-modify-use-with-agent) · [agent flows overview](https://learn.microsoft.com/microsoft-copilot-studio/flows-overview)
- Orchestration and guidance: [generative orchestration](https://learn.microsoft.com/microsoft-copilot-studio/advanced-generative-actions) · [autonomous agents guidance](https://learn.microsoft.com/microsoft-copilot-studio/guidance/autonomous-agents)
- Errors and billing: [agent error codes](https://learn.microsoft.com/troubleshoot/power-platform/copilot-studio/authoring/error-codes) · [billing rates and management](https://learn.microsoft.com/microsoft-copilot-studio/requirements-messages-management) · [billing and licensing FAQ](https://learn.microsoft.com/microsoft-copilot-studio/faq-billing-licensing)

This series isn't affiliated with or endorsed by Microsoft. All lab data is fictional (Contoso).
