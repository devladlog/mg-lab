# AF2 "Get ticket status" (agent flow, solution AS Autonomous Lab)

Built in AS-3.

## Trigger: When an agent calls the flow

| Input | Type | Description |
|---|---|---|
| Number (renamed TicketNumber in the gotcha) | Text | Ticket number: MT followed by four digits, for example MT-0007. |

## Actions

1. **Microsoft Dataverse > List rows**, table *Maintenance tickets*; Select columns
   `cpr_ticketnumber,cpr_title,cpr_site,cpr_priority,cpr_status,cpr_sladue`; Filter rows
   `cpr_ticketnumber eq '<Number>'`; Row count `1`.
2. **Condition** `Found`: `length(outputs('List_rows')?['body/value'])` is greater than `0`.
   - True: **Respond to the agent**: Found `yes`; TicketNumber `first(outputs('List_rows')?['body/value'])?['cpr_ticketnumber']`;
     Title, Site the same way; Priority and Status from the formatted values
     `first(outputs('List_rows')?['body/value'])?['cpr_priority@OData.Community.Display.V1.FormattedValue']`
     (and `cpr_status@...`); SlaDue `convertFromUtc(first(outputs('List_rows')?['body/value'])?['cpr_sladue'], 'GMT Standard Time', 'dd MMM yyyy HH:mm')`;
     Message `concat(<number>, ' is ', <status>, ', priority ', <priority>, ', SLA due ', <sla>, ' Lisbon time.')`
   - False: **Respond to the agent** with the **same seven outputs**: Found `no`, TicketNumber = the input, the others
     empty, Message `No ticket with that number.`

Learn (Modify an existing flow to use with an agent): the response action can be used at multiple branches in the flow,
but must have the same outputs at each usage.

## Temporary change

A **Delay** of 2 minutes before List rows, published, tested once from the test chat, then removed and published again.
