# Copilot, Copilot Studio or Foundry?

AB-100 Exam Prep, episode 3 of 17. This episode covers sub-skills 1.2.3 to 1.2.7 and 1.2.13. You place Microsoft Copilot, Copilot Studio and Microsoft Foundry on one line of increasing ownership, and see why the harness changes the bill. You build a procurement Concierge with a child agent and prove the routing in the activity map. Then you design the parts a trial can't run (a connected agent and a Foundry agent), set the rules and constraints, choose knowledge sources and sketch one agent across several Dynamics 365 apps.

- **Series plan, episode list and coverage table:** [AB-100 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-100

## What is here

| Path | What |
|---|---|
| `src/agents/concierge.yaml` | Everything the episode types into Copilot Studio: the Concierge's name, description, instructions and settings, the child agent *Policy answers* with its description, instructions and knowledge, and the two test questions |

## Goal

Pick the platform that meets a requirement with the least ownership. Build a front-door agent that hands policy questions to a specialist, and show the hand-off in the activity map. Then write down the rules, the knowledge choices and the multi-agent design in a form a reviewer can check.

## Prerequisites

- Your development environment with the empty solution **AB100 Architect Lab** from [episode 1](../01-ab100-exam-explained/).
- Copilot Studio access, for example a trial. A trial lets you test in the test chat but can't publish, so nothing in this lab is published. On the standard harness, billing starts after publishing, and Learn's billing FAQ says the agent's activity in the test chat doesn't consume Copilot Credits.
- Generative orchestration available in your environment.
- The two policy files from [episode 2](../02-requirements-data-readiness-ai-strategy/src/knowledge/): `CFG-POL-001 Purchasing policy v3 2026.docx` and `CFG-FIN-002 Payment terms guide.docx`. Leave version 2 of the policy out: it was replaced.

## Tasks

1. **Place the platforms.** Read the table of Microsoft AI platforms on the Cloud Adoption Framework's AI strategy page (see [Three platforms](#three-platforms) below). For Contoso's procurement front door, answer the [six questions](#six-questions-for-the-decision-matrix) and pick the option that meets the requirement with the least operational ownership.
2. **Open the classic experience.** On the Copilot Studio home page, switch to the classic experience. Learn says that's how you reach standard harness agents and agent flows, and the switch applies to the current session only.
3. **Set the preferred solution.** On the sidebar, select **…** > **Solutions** > **Set preferred solution** and choose **AB100 Architect Lab**, so new agents are created in it.
4. **Create the Concierge.** Create a new agent, skip the natural-language description and go straight to configuration. Copy the name, description and instructions from `src/agents/concierge.yaml`. Learn's advice for generative orchestration: give every agent, topic, tool and knowledge source a clear description, because that's what the orchestrator uses to choose.
5. **Set the constraints.** In the agent's settings, as listed under `settings` in the YAML file:
   - Generative orchestration: on.
   - *Allow ungrounded responses*: off. In a turn where the agent used no knowledge source and no tool, the response is blocked and the fallback topic runs. Learn warns that this doesn't guarantee the model never uses general knowledge: it only blocks answers that used no source at all.
   - *Use information from the Web*: off, because Contoso's rules aren't on the public web.
   - Content moderation: leave the default, High.
   - Tenant graph grounding with semantic search: leave it as it is. Learn notes it costs extra and needs a Microsoft 365 Copilot licence in the tenant.
   - Security: *Authenticate with Microsoft*, so knowledge that needs user permissions respects them.
6. **Add the child agent.** On the Concierge's **Agents** page, add a new child agent named *Policy answers*. Keep *When will this be used?* at the default, *The agent chooses - Based on description*, and copy the description, which is written for the orchestrator. Copy its instructions. In the child agent's **Knowledge** section, select **Add** and upload the two policy files, so they belong to the child agent only.
7. **Test the delegation.** In the test chat, ask the first test question: *I need a laptop for a new starter, about 3,000 euros. What approvals do I need?* Open the activity map. Then ask the follow-up: *And when will the supplier be paid?*
8. **Look at the knowledge dialog.** On the Concierge itself, open **Add knowledge** and look at the source types: files, public websites, SharePoint, Dataverse and connectors. Open public websites and read the ownership question: Learn says you must confirm which websites your organization owns before Bing searches them for the agent. Close the dialog without adding anything. The Concierge's only knowledge lives in its child agent, which keeps the main agent from answering policy questions with half the context and keeps the routing visible in the activity map.
9. **Design the connected agent.** Contoso wants *Request intake* as a separate agent that the finance team reuses, with its own settings. Check it against [Child or connected agent?](#child-or-connected-agent) below. Learn lists four requirements for connecting a Copilot Studio agent: it's in the same environment, it's published, *Let other agents connect to and use this one* is turned on in its **Settings** page, and you own it or it's shared with you. A trial can't publish, so on a trial this stays a design. With a licence that can publish, you'd open the main agent's **Agents** page, select **Add** next to **Add an agent** and choose the published agent from your environment. Write two more facts into the design: the main agent uses the latest *published* version of the connected agent, so an unpublished fix isn't live; and you control the connected agent's description locally in the main agent, so it doesn't change when the other team edits theirs.
10. **Place Foundry in the design.** Supplier risk scoring needs a custom model and its own evaluation pipeline, so the design gives it to a code-first Foundry agent that the Concierge calls as a connected agent. Copilot Studio can also connect agents over the Agent2Agent (A2A) protocol, Fabric data agents and agents built with the Microsoft 365 Agents SDK. Learn marks the Foundry, Fabric and Agents SDK options as preview. A Foundry agent needs an Azure resource, so the episode explains this step from Learn. Draw the pattern: the Concierge is the front door and the only agent users talk to; *Policy answers* is a child agent; *Request intake* is a connected agent; *Supplier risk* is a Foundry agent. Give each specialist a description the orchestrator can choose from, an owner and a test set.
11. **Prebuilt before custom.** Open the template gallery in Copilot Studio and read a help desk style template and an onboarding style template. Don't create one: decide whether a template saves real work or whether you'd remove its assumptions one by one. Then write Contoso's prebuilt list: Sales agent for the sellers, on the customer data they already keep in Dynamics 365; Service agent for client cases, with a person reviewing replies; Copilot in the finance and operations apps for Finance; and, for everyone, agents in Copilot Chat grounded in instructions and public websites. Only what's left over, the procurement rules and the request process, justifies the custom Concierge.
12. **Write the solution rules.** Write Contoso's rules as a list an auditor can check:
    - No ungrounded answers, and no web search for policy questions.
    - Every agent authenticates with Microsoft; every tool uses the least privilege that does the job.
    - Data policies are set per environment, and Legal makes the data residency decision for your environment's region before any pilot.
    - Every agent has a business owner, a test set that's rerun after each change, and a monthly cost limit.

    Add the Foundry constraints: content filters (guardrails) are set on each model deployment; the deployment type decides where data is processed (Global Standard: any geography where the model is deployed; Data Zone Standard: within the data zone); capacity is a quota in tokens and requests per minute; and each Foundry Tool (Language, Speech, Translator, Document Intelligence, Vision, Content Safety) has its own pricing and regions.
13. **Map knowledge to questions.** Fill in [Which knowledge for which question?](#which-knowledge-for-which-question) for Contoso, and mark the cases where [generative answers are the wrong tool](#when-generative-answers-are-the-wrong-tool).
14. **Extend or build.** Run three Contoso scenarios of your own through [the decision tree](#extend-microsoft-copilot-or-build-custom), and check each against [what Copilot Chat includes](#what-copilot-chat-includes).
15. **Span Dynamics 365.** Sketch one agent that answers *Does this customer with an open complaint also have overdue invoices?* Sales and Customer Service keep their data in Dataverse, so the agent reads both with the same Dataverse knowledge and security model. Finance and supply chain data is in the finance and operations database: the agent reaches it through virtual entities (live data exposed as Dataverse tables) or native Dataverse tables that dual-write keeps in sync. Read the Learn page on finance and operations data as knowledge (preview) and note its two prerequisites: Copilot for finance and operations apps enabled in the environment, and the virtual entities enabled and visible.
16. **Keep the agent.** Episodes 8, 12 and 15 build on the Concierge, so don't delete it.

## Checks

- In the activity map, the Concierge hands the first question to *Policy answers*: it doesn't search the policy itself. The answer cites CFG-POL-001 version 3. 3,000 EUR is in the 2,500.01 to 25,000 EUR band, so the request needs the line manager and Finance (and two written quotes), and because it's IT hardware, an IT review before Finance approval.
- The same child agent answers the follow-up from CFG-FIN-002: 30 days from the invoice date.
- No answer cites version 2 of the policy.
- **Settings** > **Agent details** > **View solution** shows **AB100 Architect Lab**.
- Your design names each specialist's type (child, connected or Foundry), owner and test set.
- Quick check (pause and answer before you open the answers):
  1. The intake agent will be reused by the Concierge and by a separate finance agent, and it needs its own authentication settings. Child agent or connected agent?
  2. Contoso's warehouse staff have Copilot Chat but no Microsoft 365 Copilot licence, and the agent answers from SharePoint files. What does the design need?
  3. Auditors require every answer from the Concierge to carry the citation of its source, even when a connected agent produced it. What risk do you flag?

  <details><summary>Answers</summary>

  1. A connected agent: Learn's child agent criteria exclude agents that need their own authentication or are reused across agents. It must be published before the Concierge can call it.
  2. Agents over shared tenant data, such as SharePoint files, are pay-as-you-go for users without a Microsoft 365 Copilot licence. So the tenant needs a pay-as-you-go billing policy, connected to the SharePoint agents service for SharePoint knowledge, or the users need licences.
  3. Learn lists it as a known limitation: citations might not always be kept when an agent passes its output back to the calling agent. Test for it, and if the requirement is strict, keep the knowledge in a child agent or in the main agent.

  </details>

## Decision tables

### Three platforms

From the Cloud Adoption Framework's AI strategy page:

| Platform | What it's for | Main cost factor |
|---|---|---|
| Microsoft Copilot | Individual efficiency, with AI grounded in work and web context; extensibility tools add specialized knowledge and agents | Licence |
| Copilot Studio | A managed SaaS platform to create and deploy agents with low code or natural language | Copilot Credits |
| Microsoft Foundry | A managed Azure platform to build custom AI applications and agents | Model usage |

Approve the solution that meets the requirements with the least operational responsibility: more customization means more specialized skills and more operational ownership. Ways to extend Microsoft Copilot: declarative agents (instructions, knowledge, optional actions), Agent Builder inside Copilot for business users, Copilot Studio agents published to Microsoft Copilot and Teams, and the Agents Toolkit in Visual Studio Code for professional developers.

### Six questions for the decision matrix

1. Who uses it, and where do they already work? Employees in Teams and Outlook pull toward Microsoft Copilot; customers on a website pull toward Copilot Studio.
2. Which data, and whose permissions apply? Public data and instructions are the cheapest case; tenant data brings licensing and access control into the design.
3. Which actions, and how autonomous? Answering questions is one thing; creating records or reacting to events without a user is another.
4. Which channel?
5. Which licences do the users already have?
6. Which skills does the team that runs it have today?

### Harnesses and billing

| Harness | For | Billing |
|---|---|---|
| Standard | Rule-based agents and agent flows, with topics and paths you define | Starts after publishing. Activity in the test chat doesn't consume Copilot Credits |
| Microsoft Copilot | Reasoning-heavy, multi-step work, with files, skills and memory | Credits from the moment you start building: creating with natural language, previewing and testing, and evaluations all consume credits |
| Customer Conversation | Customers over voice and chat, with escalation to people | Customer conversations, by complexity and modality (digital or voice) |

A trial licence lets you test in the test chat, but it can't publish.

### Child or connected agent?

| Use a child agent when | Use a connected agent when |
|---|---|
| It serves one intent or one task, managed by one developer or a small team | Other agents reuse it |
| It doesn't need its own settings, authentication or deployment | It needs its own settings, authentication or lifecycle |
| It won't be published on its own | It's published and maintained on its own |

Split a big agent when it starts confusing its own tools: Learn's rule of thumb is more than 30 to 40 choices of action, or fewer if their descriptions are similar.

### What multi-agent costs

- Latency: the main agent's orchestration picks a connected agent, which then runs its own orchestration.
- More to test, manage and govern.
- Citations might not survive the hand-back to the calling agent.
- Child and connected agents respect the main agent's setting for general knowledge. A connected agent that blocks ungrounded responses can discard an answer, and the main agent doesn't substitute a fallback, so the user gets nothing for that turn.

Agent2Agent (A2A) is how agents call other agents across platforms; the Model Context Protocol (MCP) is how agents call tools. For both, ask who owns the other side, how it authenticates and what happens when it changes.

### Knowledge sources, compared

| Source | What Learn says |
|---|---|
| Public websites | Searched through Bing, filtered to the sites you list. Confirm which websites your organization owns |
| Files uploaded to the agent | Stored in Dataverse |
| SharePoint | Graph search with the user's own Microsoft Entra authentication |
| Dataverse | Retrieval over your tables, with the user's authentication |
| Connectors | Enterprise data indexed by Microsoft Search |

User authentication means the agent only shows content that this user can access. With generative orchestration, an agent can use up to 25 websites or SharePoint URLs in its generative answers; with more than 25 knowledge sources, it filters them by their descriptions before searching.

### Which knowledge for which question?

| Contoso question | Source | Why |
|---|---|---|
| Purchasing rules | The policy files the Procurement Office owns | The wording matters and the documents have versions |
| Supplier status and payment terms | The supplier register in Dataverse, with the user's own permissions | They change every week; an exported document would be stale |
| Catalog items and prices | Dataverse | Not a price list in a file |
| Public regulations, such as waste handling rules | A short list of public websites Contoso trusts, with web search otherwise off | Public, but only from trusted sites |

The rule behind the map: ground each answer in the system that owns the fact.

### When generative answers are the wrong tool

| Need | Use |
|---|---|
| Exact legal wording | A topic with authored message nodes, which always say the same thing |
| Something done on data | A tool or an agent flow, not a generated promise |
| A count or a total | A query on the data, not a summary of rows |
| An official source (answers carry a distinctive indication) | Official sources aren't compatible with generative orchestration: if a scenario needs both, one has to give |

### Extend Microsoft Copilot or build custom?

1. Employees who already work in Microsoft 365: extending Microsoft Copilot puts the agent where they work.
2. Instructions and public websites only: a declarative agent in Copilot Chat is included at no extra cost.
3. Shared tenant data: the users need a Microsoft 365 Copilot licence, or the tenant needs pay-as-you-go billing.
4. Customers on a website or a phone line, or an agent that acts on events without a user in the chat: Copilot Studio.
5. Custom models, multi-model routing, or a code-first runtime with its own deployment pipeline: Microsoft Foundry.

### What Copilot Chat includes

- Declarative agents grounded in instructions and public websites are included with Copilot Chat Basic, Microsoft 365 Copilot Basic and Premium.
- Agents that use shared tenant data are pay-as-you-go for Basic users, and those agents are turned off by default.
- The Premium licence includes the use of agents and grounds responses in web and organizational data through Microsoft Graph and Work IQ.
- Basic users can't use organizational data through Graph: they upload a file with the prompt, work with open content in Teams or Outlook, or use a pay-as-you-go agent.

When a scenario mentions users without Copilot licences and an agent over SharePoint files, the hidden question is billing.

### When Foundry is the right call

- Custom or fine-tuned models, several models, or a model router that chooses per request.
- Code-first agents: Foundry Agent Service, or frameworks such as the Microsoft Agent Framework, LangGraph and the OpenAI Agents SDK.
- Your own evaluation and deployment pipeline, versioned like any other code.
- Azure controls on every resource: role-based access, keyless authentication with Microsoft Entra ID, private networking.

### Exam traps

- Multi-agent isn't automatically better: the scenario has to justify the extra latency, testing and governance.
- A connected Copilot Studio agent must be published, and the main agent uses its latest published version.
- Turning off *Allow ungrounded responses* blocks answers that used no source; it isn't a guarantee.
- Copilot Chat agents over tenant data aren't free.

## Explained, not built

- The connected Copilot Studio agent (task 9): connecting needs a published agent, and a trial can't publish.
- The Foundry connected agent (task 10): it needs an Azure resource.
- The finance and operations knowledge (task 15): it needs a finance and operations environment.
- The templates (task 11) are read, not created.

## Microsoft Learn pages used

- [AB-100 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-100)
- Cloud Adoption Framework: [AI strategy](https://learn.microsoft.com/azure/cloud-adoption-framework/ai/strategy)
- Copilot Studio: [harnesses](https://learn.microsoft.com/microsoft-copilot-studio/harnesses-overview) · [switch between experiences](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/switch-experiences) · [usage-based billing](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/billing-credit-overview) · [licensing](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing) · [billing and licensing FAQ](https://learn.microsoft.com/microsoft-copilot-studio/faq-billing-licensing) · [add other agents](https://learn.microsoft.com/microsoft-copilot-studio/authoring-add-other-agents) · [child agents](https://learn.microsoft.com/microsoft-copilot-studio/add-agent-child-agent) · [connect a Copilot Studio agent](https://learn.microsoft.com/microsoft-copilot-studio/add-agent-copilot-studio-agent) · [Microsoft Copilot harness FAQ](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/faqs-copilot-harness) · [knowledge source settings](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-source-settings) · [knowledge in Copilot Studio](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-copilot-studio) · [generative orchestration](https://learn.microsoft.com/microsoft-copilot-studio/advanced-generative-actions)
- Microsoft 365 Copilot: [manage agents in Copilot Chat](https://learn.microsoft.com/copilot/manage/manage-agents-copilot-chat) · [Copilot overview](https://learn.microsoft.com/copilot/plan/copilot-overview)
- Microsoft Foundry: [model router](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router) · [Foundry Tools](https://learn.microsoft.com/azure/ai-services/what-are-ai-services)
- Dynamics 365: [finance and operations data as knowledge](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/copilot/chat-with-fno-data)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
