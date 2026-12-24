# AF4 "Overdue tickets digest" (AS-4)

## Trigger: When an agent calls the flow (no inputs)

## Actions

1. **List rows** Maintenance tickets; Select columns `cpr_ticketnumber,cpr_title,cpr_site,cpr_priority,cpr_sladue`;
   Filter rows `cpr_sladue lt @{utcNow()} and cpr_status ne 726060004 and cpr_status ne 726060005` (Resolved and
   Cancelled values from asauto_lab.py check); Sort by `cpr_sladue asc`.
2. **Respond to the agent**: Count (Text) `string(length(outputs('List_rows')?['body/value']))`; Message
   `concat('Overdue digest: ', string(length(outputs('List_rows')?['body/value'])), ' open tickets are past their SLA. Posted to Facilities Ops.')`
3. (after the response) **Create HTML table** from `outputs('List_rows')?['body/value']`, custom columns: Ticket
   `item()?['cpr_ticketnumber']`, Title `item()?['cpr_title']`, Site `item()?['cpr_site']`, Priority
   `item()?['cpr_priority@OData.Community.Display.V1.FormattedValue']`, SLA due
   `convertFromUtc(item()?['cpr_sladue'], 'GMT Standard Time', 'dd MMM HH:mm')`.
4. **Post message in a chat or channel**, Flow bot, Channel, Contoso Facilities (lab), Facilities Ops:
   `concat('<b>Overdue maintenance tickets: ', string(length(outputs('List_rows')?['body/value'])), '</b><br>', body('Create_HTML_table'))`

Tool description: Posts the list of open maintenance tickets whose SLA due time has passed to the Facilities Ops
channel and returns how many there are. Use it for the daily overdue digest. It changes no ticket.
