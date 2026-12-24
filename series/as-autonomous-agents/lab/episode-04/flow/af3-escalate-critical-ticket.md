# AF3 "Escalate critical ticket", version 1 (AS-4)

Version 2 in AS-5 adds Request for information after Respond to the agent.

## Trigger: When an agent calls the flow

| Input | Type | Description |
|---|---|---|
| TicketNumber | Text | Ticket number of the ticket to escalate: MT followed by four digits. |
| Reason | Text | Why the ticket is escalated, in a few words. |

## Actions

1. **List rows** Maintenance tickets; Filter rows `cpr_ticketnumber eq '<TicketNumber>'`; Row count 1; Select columns
   `cpr_maintenanceticketid,cpr_ticketnumber,cpr_title,cpr_site,cpr_agentnotes`.
2. **Condition** `Found`: `length(outputs('List_rows')?['body/value'])` is greater than 0.
   - True:
     1. **Update a row** Maintenance tickets, Row ID `first(outputs('List_rows')?['body/value'])?['cpr_maintenanceticketid']`:
        Escalated Yes; Agent notes `concat(coalesce(first(outputs('List_rows')?['body/value'])?['cpr_agentnotes'], ''), ' Escalated ', convertFromUtc(utcNow(), 'GMT Standard Time', 'dd MMM HH:mm'), ': ', <Reason>, '.')`
     2. **Respond to the agent**: Escalated `yes`; Message `concat(<TicketNumber>, ' escalated to the on-call manager.')`
     3. (after the response) **Post message in a chat or channel**, Flow bot, Channel, Contoso Facilities (lab), On-call:
        `concat('<b>Escalation ', <TicketNumber>, '</b> · Critical · ', first(...)?['cpr_title'], ' · ', first(...)?['cpr_site'], '<br>Reason: ', <Reason>, '<br>run ', workflow()?['run']?['name'])`
   - False: **Respond to the agent** with the same outputs: Escalated `no`; Message `No ticket with that number.`

Tool description: Escalates one existing Critical maintenance ticket to the on-call manager: marks it as escalated and
alerts the On-call channel. Use it when a ticket is Critical or becomes Critical. Don't use it to create tickets.
