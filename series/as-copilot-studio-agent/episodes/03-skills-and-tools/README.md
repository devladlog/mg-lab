# Skills and Tools

DEVLADLOG Applied Skills: Build an Agent in Microsoft Copilot Studio, episode 3. It covers six tasks of the APL-6006 study guide.

From *Create and configure skills*:

- create or update a skill;
- delete a skill.

From *Add tools*, for a connector:

- add a tool to an agent;
- configure the tool's inputs;
- configure the tool's outputs;
- update the agent's instructions to reference the tool.

Contoso Vendor Desk gets three skills, each added a different way. One of them is rejected first by a small checker you run before uploading. Then the agent gets its first tool: a Dataverse lookup of vendor requests, with every input configured on purpose. The gotcha: a skill that fails its load check is **skipped without a word**, while the rest of the agent loads.

- **Series plan and episode list:** [Applied Skills: Copilot Studio agent](../../)
- **Lab script, policies and document builder:** [AS-CS lab](../../lab/)
- **Previous episode:** [Agent setup, model and knowledge](../02-agent-setup-model-knowledge/)

## What is here

| Path | What |
|---|---|
| `src/agent/skills-and-tools.md` | The settings sheet: everything the episode types into Copilot Studio, from the skill descriptions to every tool input |
| `src/skills/vendor-request-intake.md`, `src/skills/vendor-risk-summary.md` | The two skill files, with their front matter |
| `src/skills/incoming/` | The skill file as a colleague sent it: a name with capitals and no description, kept for `skillcheck` to reject |
| `src/skillcheck/skillcheck.py` | Checks skill files and ZIP packages against Learn's load rules before you upload them |
| `tests/` | Tests for `skillcheck` and the skill files (`python -m pytest -q tests`; needs PyYAML) |

## Goal

Add skills three ways, update one, and delete one safely. Catch a broken skill file before Copilot Studio skips it. Then add a connector tool whose fixed inputs are fixed and whose one conversational input is filled by AI. Finally, name the tool in the instructions so the agent uses it.

## Prerequisites

- **Contoso Vendor Desk** from [episode 2](../02-agent-setup-model-knowledge/), in its solution, on the Microsoft Copilot harness.
- Copilot Credits in your practice environment. See [what studying costs](../../#what-studying-costs). Creating a skill from blank, uploading one and configuring the tool on the canvas aren't on Learn's list of billed activities. Generating a skill with AI (natural-language authoring) and every Preview message are. Preview shows an estimate; Monitor has the final count.
- Python 3.10 or later with PyYAML, for `skillcheck`.
- The **Vendor Request** table in the agent's solution, with five rows. Create it step by step in the maker portal, using your publisher's prefix (the [lab script](../../lab/) uses `contoso`, with the choice value prefix 72700):

  | Column | Type | Schema name |
  |---|---|---|
  | Vendor name | Text, the primary column | `contoso_vendorname` |
  | Request number | Autonumber, format `VR-{SEQNUM:4}` | `contoso_requestnumber` |
  | Category | Choice: Hosting, Printing, Travel, Security, Other (in this order) | `contoso_category` |
  | Estimated annual cost | Currency | `contoso_estimatedannualcost` |
  | Justification | Multiple lines of text | `contoso_justification` |
  | Approval tier | Text | `contoso_approvaltier` |
  | Status | Choice: Submitted, Approved, Rejected (in this order) | `contoso_status` |

  Then run `python src/scripts/asa_lab.py seed` from the lab folder. It writes Fabrikam Cloud, Northwind Print, Adventure Works Travel, Contoso Security Labs and Litware Facilities as VR-0001 to VR-0005. Dataverse autonumbers start at 1000 by default (Learn), so the script sets the seed to 1 before it adds the rows; otherwise the first request would be VR-1000. `check` lists the table and its rows.

## Tasks

### Skills

1. **Keep the four components apart.** Learn's skills overview: *instructions* set general behaviour and load on every turn; *knowledge* is what the agent can read; *tools* are actions through connectors, APIs and MCP servers; *skills* are reusable, task-specific instructions that the orchestration activates when a request matches the skill's purpose. Keep the instructions to what always applies.
2. **Read a skill file.** Open `src/skills/vendor-request-intake.md`. The YAML front matter has two fields: the **name** (lowercase letters, numbers and hyphens, not starting or ending with a hyphen) and the **description**, which says what the skill does and when to use it. The description is in quotes because it contains a colon, and an unquoted colon breaks the YAML. Then come the Markdown instructions: steps, the format of the answer, edge cases and the tools to use, if any. The description is what the orchestration reads to decide.
3. **Create from blank.** On the **Build** tab, open **Skills** > **Add skill**. The three options are *Generate with AI*, *Create from blank* and *Upload a skill*. Choose **Create from blank**: name `vendor-request-intake`, the first description from the settings sheet, and the instructions from the skill file (everything after the front matter). Create it.
4. **Generate with AI.** Choose **Generate with AI** and describe the skill with the text in the settings sheet: a renewal reminder for budget owners that knows the 90-day rule. Answer Copilot's questions briefly. When it offers the skill, **view** it first, because a generated skill is a draft until you've read its name, description and every step. Then **add it to the agent**. This one uses Copilot Credits: it's natural-language authoring.
5. **Check before you upload.** From this episode's folder, run `python src/skillcheck/skillcheck.py src/skills/incoming`. It fails twice: the name has capital letters, and there's no description. Then run `python src/skillcheck/skillcheck.py src/skills`: both corrected files pass. Learn gives no maximum length for a description, so `skillcheck` only warns above a threshold of its own (300 characters, `--max-description`).
6. **Upload a skill.** **Add skill** > **Upload a skill**, and choose `src/skills/vendor-risk-summary.md`. Copilot Studio validates and adds it. Open it: the panel shows the name, the description and the instructions. For an uploaded skill, Learn's workflow is to edit the file in your own editor and use **Replace** in the skill's menu, which also has **Download**. Then **update** `vendor-request-intake`: replace its description with the new one from the settings sheet, which also covers a renewal with a changed scope. Save. That one sentence decides whether the skill is used for renewals at all.
7. **Delete a skill, after a download.** The generated renewal reminder overlaps with what the renewals policy already answers. **Download** it first: Learn says deleting a skill removes it permanently from the agent. The download is a Markdown file with the name and description in its front matter. Then select the **X** next to the skill in the components panel and confirm. Two skills remain; to bring the reminder back, upload the file you saved.

### A Dataverse lookup tool

8. **Add the tool.** **Tools** > **Add a tool**, tab **Connectors**: search for Microsoft Dataverse and choose **List rows**, which reads rows from a table in the current environment with a structured query. The tabs are *All*, *Connectors*, *Workflows* and *Skills*; the dialog may be titled *Tools* or *Plugins*. A tool that your organization's data policy blocks appears unavailable, and hovering it shows why. Confirm whose credentials the connection uses (task 13). Add it.
9. **Name it and configure the inputs.** Open the tool's details. Give it the name `Get vendor request status` and the description from the settings sheet, which says when to use it. Then the inputs, one by one:
   - **Table name**: a custom value, *Vendor Requests*: it never changes.
   - **Select columns**: a custom value, the six columns: request number, vendor name, category, estimated annual cost, approval tier and status.
   - **Filter rows**: **Dynamically fill with AI**, with the description from the settings sheet: an OData filter for one request number in the form `contoso_requestnumber eq 'VR-0003'`, and nothing else.
   - **Row count**: a custom value, 1. Leave the other inputs empty.
10. **The outputs and the permission.** The **Outputs** tab lists what the tool returns. Learn says outputs are read only: you can't configure or remap them. So for a connector tool, you shape the output where it's produced: here, with *Select columns*. Six columns in, six out. Then **Permissions**: a read-only lookup of a request the user names is a reasonable *Always allow*. Anything that creates, sends or changes something gets *Ask for approval* (episode 4).
11. **Name the tool in the instructions.** At the end of the agent's instructions, add the sentence from the settings sheet: use the *Get vendor request status* tool for a request number, ask for the number if it's missing, never guess a status. Learn's training says to type the tool's exact name, as it appears in the tools list. Save.
12. **Preview: two messages.** In Preview, send the two messages from the settings sheet:
    - *We'd like to onboard Tailspin Toys for brochure printing, about 9,000 euros a year. What do you need from me?* The activity trace shows whether the orchestration picked `vendor-request-intake`. The answer asks for the missing justification and names the procurement manager.
    - *What's the status of VR-0003?* The trace shows the tool call, with the filter the AI wrote as its input and the row as its output. The answer: Adventure Works Travel, travel, 18,500 euros, the procurement manager's tier, submitted.
13. **Whose account does the tool use?** Read Learn's page for end-user connections. A tool can use one shared connection for every user, or each user's own account. With the user's own account, users see a *Connection required* card in the chat (*Set up connection*, *Retry*, *Deny*), and a *Manage your connections* page lists the tools, flows and models that use their account. Connections are saved per agent and per channel.
14. **One minute on MCP.** Open the **MCP** tab of **Add a tool**: it lists Model Context Protocol servers published for your organization, and you can add a server by its URL. A server exposes several tools at once, and its owner defines their names, descriptions and inputs, which can influence your agent. Only connect to servers you trust, and review them regularly. Add nothing.

## Checks

- The components panel lists two skills, `vendor-request-intake` (with the renewal wording) and `vendor-risk-summary`, and the downloaded `vendor-renewal-reminder.md` is on your disk.
- `skillcheck` exits 1 on `src/skills/incoming` and 0 on `src/skills`.
- *Get vendor request status* has the table and the columns as custom values, *Filter rows* filled with AI, *Row count* 1, and *Always allow*.
- The instructions name the tool exactly, and the second Preview message shows a tool call with one row.
- Quick check (our own practice questions, not exam items):
  - You uploaded a skill, the agent works, but the skill isn't in the list. Why? It failed a load-time check: look at the front matter, the name, the description and the encoding.
  - A skill loads but is never used. What do you change? Its description: say plainly what it does and when to use it.
  - The agent shows fields it doesn't need. Can you remap the outputs? No, outputs are read only: change what the action returns, here *Select columns*.

## Reference tables

### Why an uploaded skill gets skipped

From Learn's troubleshooting table, and what `skillcheck` checks:

| Cause | `skillcheck` |
|---|---|
| Invalid YAML front matter (for example an unquoted colon) | error |
| Missing name, or a name that breaks the name rule | error |
| Missing description | error |
| A description that's too long (Learn: shorten it to a single line) | warning above 300 characters or on more than one line |
| A duplicate skill name | error |
| A SKILL.md that can't be read (save it as UTF-8 without a byte-order mark) | error |
| A ZIP package without SKILL.md | error |

Copilot Studio still loads the rest of the agent and skips the affected skill. After every upload, look for the skill in the components panel.

### Custom value or fill with AI?

| The value is | Input |
|---|---|
| The same on every call (a site, a list, a table, the columns) | Custom value |
| From the user or the conversation (a request number) | Dynamically fill with AI, with a clear name, a description and an example; the agent should ask when it's missing, not guess |

An AI-written filter is user input: someone could ask for every request instead of one. The input description guides the AI; it isn't a security boundary. What the tool can read is decided by its connection. For anything that writes, episode 4 uses a workflow with typed inputs and an approval.

## Microsoft Learn pages used

- [APL-6006 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-6006) · [Applied Skills candidate agreement](https://learn.microsoft.com/credentials/support/appliedskills-candidate-agreement)
- Skills: [overview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/skills-overview) · [create a skill](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/skills-create) · [add an existing skill](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/skills-add-existing) · [manage skills](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/skills-manage)
- The harness: [Microsoft Copilot harness FAQ](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) · [harness guidance](https://learn.microsoft.com/microsoft-copilot-studio/guidance/microsoft-copilot-harness-overview) · [Preview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/preview-overview)
- Tools: [available tools](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-available) · [add tools](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/add-tools-custom-agent) · [manage tools](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-manage) · [end-user connections](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/end-user-connections) · [add an MCP server](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-add-mcp-server)
- Training: [configure connector tools](https://learn.microsoft.com/training/modules/ground-extend-agents-knowledge-tools-skills/4-configure-connector-tools) · [add and configure a workflow tool](https://learn.microsoft.com/training/modules/automate-agent-tasks-workflows-copilot-studio/4-add-configure-workflow-tool)
- Dataverse: [List rows](https://learn.microsoft.com/power-automate/dataverse/list-rows) · [autonumber columns](https://learn.microsoft.com/power-apps/developer/data-platform/create-auto-number-attributes)

This series isn't affiliated with or endorsed by Microsoft. All lab data is fictional (Contoso).
