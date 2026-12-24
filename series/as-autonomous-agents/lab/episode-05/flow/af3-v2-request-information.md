# AF3 "Escalate critical ticket", version 2: a person decides (AS-5)

Starts from version 1 (AS-4). Respond to the agent stays where it is; the human step comes after it, so the tool still
answers the agent within seconds while the flow waits for the on-call manager.

## Added after the On-call post on the found branch

1. **Human review > Request for information** (Learn: "Request for information" under "Human review"; the category is
   called "Human in the loop" on the agent flows overview; P0 step 6 confirms it's listed):
   - Title: `concat('Dispatch a contractor for ', <TicketNumber>, '?')`
   - Message: `concat(first(outputs('List_rows')?['body/value'])?['cpr_title'], ' at ', first(outputs('List_rows')?['body/value'])?['cpr_site'], '. Reason: ', <Reason>, '. Do you approve a contractor visit now? Add notes for the desk.')`
   - Assigned to: your own address (you play the on-call manager)
   - Inputs: `Dispatch` (Yes/No, required), `Notes` (Text, optional)
2. **Update a row** Maintenance tickets, same Row ID: Agent notes
   `concat(coalesce(first(outputs('List_rows')?['body/value'])?['cpr_agentnotes'], ''), ' On-call manager: dispatch = ', string(<Dispatch>), '; ', coalesce(<Notes>, 'no notes'), '.')`
3. **Condition** `Dispatch approved`: Dispatch is equal to true
   - True: **Update a row**: Status Assigned (`726060001`)
4. **Post message in a chat or channel**, Flow bot, On-call:
   `concat('<b>', <TicketNumber>, '</b> on-call decision: ', if(<Dispatch>, 'contractor dispatched', 'no dispatch'), ' · ', coalesce(<Notes>, ''))`

Learn facts behind this step: the action pauses the run, sends the request by Outlook only, uses the first
response that arrives, can't send to users outside the tenant, and supports five input types (Text, Yes/No, Email,
Number, Date).

## Fallbacks if Request for information isn't listed (P0 step 6)

- Microsoft Teams > Post adaptive card and wait for a response, to the On-call channel (as in PPL-05), or
- Approvals > Start and wait for an approval (as in PPB-4A).
Both also go after Respond to the agent.
