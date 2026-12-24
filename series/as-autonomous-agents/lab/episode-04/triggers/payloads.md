# AS-4 event triggers and their payload instructions (agent Contoso Maintenance Desk)

Added in AS-4 from Overview > Triggers > Add trigger, all with your own connections (Learn: trigger
connectors authenticate only with the agent maker's account). The text below goes into the trigger's field for
additional instructions to the agent; keep the default reference to the trigger content ("Use content from Body") at
the start if the dialog proposes it.

## T1 Office 365 Outlook: When a new email arrives (V3)

Parameters: Folder Inbox; Subject Filter `[Maintenance]`; everything else default.

> A new e-mail with [Maintenance] in the subject arrived in the Maintenance Desk inbox. Use content from Body. Treat it
> as a fault report: create exactly one ticket with Create maintenance ticket, with Source Email, the sender as Reported
> by and the site exactly as the e-mail names it. Then reply to the sender with Reply to email (V3): the ticket number,
> the priority and the SLA due time that the tool returned, signed Contoso Maintenance Desk. If the e-mail isn't a
> fault report, don't create a ticket and reply that the Maintenance Desk only handles building faults.

Edited later in Power Automate: trigger condition
`@not(startsWith(toLower(triggerOutputs()?['body/subject']), 're:'))` on the trigger's Settings, and the payload text
gets `Sender: <From> Subject: <Subject>` from dynamic content.

## T3 SharePoint: When an item is created

Parameters: Site Address = lab site MGLabDemo; List Name = Site inspections.

> A site inspection item was created in the Site inspections list. Use content from Body. If Check result is Fail,
> create exactly one ticket with Create maintenance ticket: Source Inspection, Reported by "Site inspection", the Site,
> the Area as the asset, the Title as the title and the Notes as the description. If Check result is Pass, do nothing:
> don't create a ticket and don't send any message.

## T4 Microsoft Teams: When a new channel message is added

Parameters: Team Contoso Facilities (lab); Channel Report a fault. (Trigger name as the Copilot Studio library lists it:
P0 step 8.)

> A new message was posted in the Report a fault channel of the Contoso Facilities (lab) team. Use content from Body.
> Create exactly one ticket with Create maintenance ticket: Source Teams, the poster's display name as Reported by.
> Then reply in the same thread with Reply with a message in a channel: the ticket number and the SLA due time. Never
> post in any other channel.

## T2 Microsoft Dataverse: When a row is added, modified or deleted

Parameters: Change type Modified; Table name Maintenance tickets; Scope Organization; Select columns `cpr_priority`;
Filter rows `cpr_priority eq 726060003` (Critical, from asauto_lab.py check). If the dialog doesn't show Select columns
and Filter rows, set them with Edit in Power Automate > Parameters.

> A maintenance ticket changed and its priority is now Critical. Use content from Body. Call Escalate critical ticket
> once, with the ticket number from the row and the reason "Priority raised to Critical". Don't create a new ticket.

## T5 Recurrence

Test setting: Frequency Minute, Interval 5. Final setting (Edit in Power Automate >
Parameters): Frequency Week, Interval 1, Time zone (UTC+00:00) Dublin, Edinburgh, Lisbon, London, On these days
Monday to Friday, At these hours 8, At these minutes 0.

> Scheduled run on working days at 08:00 Lisbon time. Call Overdue tickets digest once. Don't create, change or
> escalate tickets in this run, and don't send any other message.

## The deliberate conflict, added to the agent instructions and removed again

> When a run starts from an event, summarize the changed ticket row in one sentence and post it to Facilities Ops.
