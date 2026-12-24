# Requirements, Data Readiness and AI Strategy

AB-100 Exam Prep, episode 2 of 17. This episode covers sub-skills 1.1.1 to 1.1.3, 1.2.1, 1.2.2 and 1.2.12. You score six Contoso processes as agent candidates and review the grounding data against the five criteria. You see what a replaced policy does to an agent's answer, and describe Dataverse data for the next AI system. Then you apply the Cloud Adoption Framework's AI adoption process and draft a charter for an AI Center of Excellence.

- **Series plan, episode list and coverage table:** [AB-100 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-100

## What is here

| Path | What |
|---|---|
| `src/workbooks/AB100-02 Agent candidates.xlsx` | The workbook. *Candidates* lists six processes with their pattern, reversibility, proposed autonomy and human in the loop; you fill in the scores. *Grounding review* lists six sources to check against the five criteria, with a finding and an action for each |
| `src/knowledge/` | Four fictional policy files: the purchasing policy in version 2 (2024) and version 3 (2026, *replaces version 2*), the supplier onboarding standard and the payment terms guide |
| `src/docs/AB100-02 AI CoE charter.docx` | A one-page charter draft with a sponsor, responsibilities, release gates and decision rights. It has two blanks for you to fill: the operating model and the trigger to become advisory |

## Goal

Decide which processes deserve an agent, how much autonomy each gets, and which data is fit to ground it. Hand over the findings with owners before anyone builds, and set out a strategy and a CoE charter in the framework's terms.

## Prerequisites

- Your development environment with the Contoso Procure seed from the Power Platform build-along ([1A](../../../power-platform-build/episodes/01a-plan-environments-solution/), [1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/)): suppliers in the Account table, and purchase requests.
- The empty solution **AB100 Architect Lab** from episode 1.
- Excel and Word (desktop or for the web), and a OneDrive or SharePoint folder for the files.
- For the grounding probe: access to Copilot Studio, for example a trial. Learn says the test pane doesn't consume Copilot Credits. Dataverse search must be on in the environment.

## Tasks

1. **Requirements.** For each candidate, write down five things: the outcome, its owner and a baseline; the users, channels and languages; the data (sources, sensitivity, region, permissions); the actions; and whether a wrong action can be undone.
2. **Score the candidates.** Open the *Candidates* sheet. Put the weights in cells of their own: 40% business impact, 30% user desirability, 30% technical feasibility. Score each process from 1 to 5. Then add `Score = weighted sum` and rank the processes. The reversibility column is not part of the score: it decides the autonomy level, not the priority.
3. **Read the ranking.** Intake becomes a task agent whose requests people approve, and policy questions become a prompt-and-response agent. Invoice matching is a workflow: it has fixed rules and ends in a payment, which is hard to undo. Client service cases wait for safeguards.
4. **Review the policy files.** Upload `src/knowledge/` to a folder. The file dates are all the same, so read the validity inside each document. Version 2's review date has passed. Version 3 replaces it with a different threshold: above EUR 10,000 needs the operations director in version 2, and the line is EUR 25,000 in version 3. The onboarding standard is written for Procurement and Finance, not for requesters.
5. **Review the supplier data.** In the Account table, filter payment terms on 45 days. The guide only allows 30, or 60 for professional services. Count the suppliers that are pending or inactive, and those that are blocked. The seed in the build-along has 12 suppliers on 45 days, 8 not active and 2 blocked; check your own counts. Purchase requests are user-owned, so permissions decide what each user sees.
6. **Write the grounding review.** In the *Grounding review* sheet, give each source a finding, an action and an owner. For example: archive version 2 everywhere (timeliness), and have Finance confirm the 45-day records or extend the guide (accuracy).
7. **Probe it.** In Copilot Studio, create a throwaway agent that answers purchasing questions only from its knowledge sources and cites them. Add both purchasing policy versions as knowledge. In the test pane, ask *What approvals do I need for a EUR 15,000 purchase?* The answer may come from either version. Remove version 2, start a new test session, and ask again: now it cites version 3 only. Delete the agent afterwards.
8. **Describe the data.** Add the Account table to **AB100 Architect Lab** with metadata only, and write three column descriptions:
   - Payment terms days: days from invoice to payment; 30 by default, 60 for professional services; other values need Finance Director approval.
   - Blocked: no new orders.
   - Onboarding status: only active suppliers can be used.
   Save and publish.
9. **Dataverse as knowledge.** On the standard harness, Dataverse knowledge needs Dataverse search turned on and *Authenticate with Microsoft*. Add the Account and Purchase request tables. Add a synonym (*payment terms* = *net days*) and a glossary term (*blocked supplier*). Ask *Which suppliers are blocked?*, and test as a second role before you sign it off.
10. **Strategy and CoE.** Read the CAF pages for AI and AI agents: plan, ready, govern, secure, manage. Apply them to Contoso: three use cases with baselines and stop criteria, three environments, named owners, and monthly reviews. Then open the charter and fill in the two blanks, writing the advisory trigger as a measurable condition.

## Checks

- Your ranking puts intake first, policy questions second and supplier risk third, if you use the episode's scores (4/5/5, 3/4/5, 4/4/3, 4/4/2, 5/3/2, 3/3/3).
- Every grounding review row has a finding, an action and an owner.
- After you remove version 2, the probe agent cites version 3 only.
- Quick check:
  - Should an autonomous agent run a three-way invoice match that ends in a payment? No: fixed steps and a payment favour a workflow.
  - What do you fix first when an agent quotes a replaced policy? Remove the old version at the source, then retest.
  - Who keeps the backlog of AI requests? The AI Center of Excellence.

## Microsoft Learn pages used

- [AB-100 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-100)
- Cloud Adoption Framework: [organizational readiness for AI agents](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/organizational-readiness) · [executive strategy](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/executive-strategy) · [architecture and governance](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/architecture-governance) · [AI strategy](https://learn.microsoft.com/azure/cloud-adoption-framework/ai/strategy) · [AI center of excellence](https://learn.microsoft.com/azure/cloud-adoption-framework/ai/center-of-excellence) · [agents CoE](https://learn.microsoft.com/agents/center-of-excellence/)
- Copilot Studio: [Dataverse knowledge](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-add-dataverse) · [Dataverse tables as knowledge](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/knowledge-add-dataverse-tables) · [knowledge sources](https://learn.microsoft.com/microsoft-copilot-studio/knowledge-copilot-studio) · [security and governance, phase 3](https://learn.microsoft.com/microsoft-copilot-studio/guidance/sec-gov-phase3) · [billing and licensing FAQ](https://learn.microsoft.com/microsoft-copilot-studio/faq-billing-licensing)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
