# Topic "Report an emergency" (AS-5)

Trigger: **The agent chooses** (generative orchestration). Description:

> Use when someone in the chat reports an emergency or a dangerous fault right now: smoke, fire, a gas smell, flooding,
> an injury, or a person trapped in a lift. Don't use it for ordinary faults, questions about policies, or e-mail and
> Teams events.

Nodes, in order:

1. **Message**: `Safety first: if anyone is in danger, call 112 now and move away from the area. I'll log this as Critical and alert the on-call manager.`
2. **Question**: `Is anyone hurt or in immediate danger?` Identify: Boolean (Yes/No). Save as `Topic.InDanger`.
3. **Condition** `Topic.InDanger = true`:
   - True: **Message** `Please call 112 now if you haven't yet. I'm continuing with the report.`
   - All other conditions: continue.
4. **Ask with Adaptive Card**: `report-an-emergency.card.json` (version 1.5, so it also renders in Teams). Outputs created
   from the card: `site`, `location`, `details`, `actionSubmitId`.
5. **Add a tool > Create maintenance ticket** (topic-level call). Inputs (Power Fx where marked =):
   - Title: `="Emergency at " & Topic.site & ": " & Left(Topic.details, 120)`
   - Site: `Topic.site`
   - Asset: `Topic.location`
   - Category: `Other`
   - Priority: `Critical`
   - Description: `=Topic.details & If(Topic.InDanger, " (someone is hurt or in danger)", "")`
   - ReportedBy: `System.User.DisplayName`
   - Source: `Chat`
   Outputs saved as Topic.TicketNumber, Topic.SlaDue, Topic.Status, Topic.Message.
6. **Condition** `Topic.Status = "error"`:
   - True: **Message** `I couldn't log the ticket: {Topic.Message} For anything urgent, call the facilities desk on extension 4400.` then **End all topics**.
   - All other conditions: continue.
7. **Add a tool > Escalate critical ticket**: TicketNumber `Topic.TicketNumber`; Reason `="Emergency reported in chat"`.
8. **Message**: `Ticket {Topic.TicketNumber} is logged as Critical, SLA due {Topic.SlaDue} (Lisbon time). The on-call manager has been alerted.`
