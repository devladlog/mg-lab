# AF1 "Create maintenance ticket" (agent flow, solution AS Autonomous Lab)

Built in AS-3. Error handling is added in AS-5. Choice values come from
`python ..\..\asauto_lab.py check maintenance` (publisher prefix 72606); if the check prints other values, use those.

## Trigger: When an agent calls the flow (all inputs Text)

| Input | Description (typed in the input's description field) |
|---|---|
| Title | Short summary of the fault, under 200 characters. |
| Site | Contoso site: Lisbon HQ, Porto Depot, Braga Lab or Coimbra Office. If the report names another place, pass it exactly as written. |
| Asset | The equipment or room with the fault, or not stated. |
| Category | One of Electrical, Plumbing, HVAC, Fire safety, Gas, Lifts, Building, IT and AV, Other. |
| Priority | One of Low, Normal, High, Critical, from the Contoso Maintenance Priority Matrix. |
| Description | What the reporter wrote, in their words. |
| ReportedBy | Name or e-mail address of the reporter, or not stated. |
| Source | One of Email, Teams, Inspection, Chat, Desk. |

## Actions, in order

1. **Compose**, renamed `Choice values`:

```json
{
  "Sites": { "Lisbon HQ": "Lisbon HQ", "Porto Depot": "Porto Depot", "Braga Lab": "Braga Lab", "Coimbra Office": "Coimbra Office" },
  "Priority": { "Low": 726060000, "Normal": 726060001, "High": 726060002, "Critical": 726060003 },
  "Source": { "Email": 726060000, "Teams": 726060001, "Inspection": 726060002, "Chat": 726060003, "Desk": 726060004 },
  "SlaHours": { "Low": 168, "Normal": 72, "High": 24, "Critical": 4 }
}
```

2. **Compose**, renamed `SLA due`: `addHours(utcNow(), outputs('Choice_values')['SlaHours'][triggerBody()?['<Priority>']])`
   (insert the Priority input from dynamic content inside the expression editor; the key name differs per flow).
3. **Microsoft Dataverse > Add a new row**, table *Maintenance tickets*:
   - Title: Title input
   - Site: `outputs('Choice_values')['Sites'][<Site>]`  (strict lookup: an unknown site fails the action, used in AS-5)
   - Asset, Category, Description, Reported by: the inputs
   - Priority: `outputs('Choice_values')['Priority'][<Priority>]`
   - Source: `outputs('Choice_values')['Source'][<Source>]`
   - Status: New (from the dropdown)
   - SLA due: `outputs('SLA_due')`
   - Escalated: No
4. **Respond to the agent** (outputs, all Text):
   - TicketNumber: `outputs('Add_a_new_row')?['body/cpr_ticketnumber']`
   - SlaDue: `convertFromUtc(outputs('SLA_due'), 'GMT Standard Time', 'dd MMM yyyy HH:mm')`
   - Status: `created`
   - Message: `concat('Ticket ', outputs('Add_a_new_row')?['body/cpr_ticketnumber'], ' created for ', <Site>, ', priority ', <Priority>, '. SLA due ', <SlaDue output expression>, ' Lisbon time.')`
   - Settings > Networking > Asynchronous response: **Off** (default for flows created in Copilot Studio; check it)
5. **After Respond to the agent** (the agent doesn't wait for these):
   - **Compose**, renamed `Alert text`:
     `concat('<b>New maintenance ticket ', outputs('Add_a_new_row')?['body/cpr_ticketnumber'], '</b> · ', <Priority>, ' · ', <Site>, ' · ', <Category>, '<br>', <Title>, '<br>Source: ', <Source>, ' · SLA due ', convertFromUtc(outputs('SLA_due'), 'GMT Standard Time', 'dd MMM yyyy HH:mm'), ' (Lisbon) · run ', workflow()?['run']?['name'])`
   - **Microsoft Teams > Post message in a chat or channel**: Post as Flow bot; Post in Channel; Team Contoso Facilities (lab); Channel Facilities Ops; Message `outputs('Alert_text')`
   - **Condition** `Priority is High or Critical`: Priority input is equal to `High`, OR Priority input is equal to `Critical`
     - True: **Post message in a chat or channel** (Flow bot, Channel, Contoso Facilities (lab), On-call): `concat('<b>On-call attention</b><br>', outputs('Alert_text'))`

## Tool settings (Tools > Add a tool > Flow > Create maintenance ticket > Add and configure)

- Description: Creates a new maintenance ticket in Dataverse and returns its ticket number and SLA due time. Use it once
  for every new fault report, from any source. Don't use it for questions about existing tickets.
- Inputs: filled dynamically by the agent, using the input descriptions above.
