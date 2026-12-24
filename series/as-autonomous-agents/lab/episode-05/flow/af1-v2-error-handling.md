# AF1 "Create maintenance ticket", version 2: Try and Catch (AS-5)

Starts from version 1 (AS-3, `../../episode-03/flow/af1-create-maintenance-ticket.md`).
The four outputs of Respond to the agent stay exactly the same, so the tool doesn't have to be re-added.

## New structure

1. `Choice values` (Compose, unchanged, outside the scopes)
2. **Scope `Try`**: `SLA due` (Compose) and `Add a new row` move inside it.
   - `Add a new row` > Settings > Retry policy: **Fixed interval, count 2, interval PT5S** (worst case stays far below the
     100-second limit of a tool; the default exponential policy can wait much longer).
3. **Respond to the agent** (the success response, unchanged outputs) placed after `Try`; run after: `Try` is successful.
   The alerts after it are unchanged (they only run on success).
4. **Scope `Catch`** placed after `Try`, run after: `Try` **has failed** and **has timed out** (not "is successful",
   not "is skipped").
   1. **Filter array**, renamed `Failed actions`: From `result('Try')`; condition `item()?['status']` is equal to `Failed`.
   2. **Compose** `Error text`:
      `coalesce(first(body('Failed_actions'))?['error']?['message'], first(body('Failed_actions'))?['outputs']?['body']?['error']?['message'], 'Unknown error')`
   3. **Respond to the agent** (error) with the **same four outputs**:
      - TicketNumber: empty
      - SlaDue: empty
      - Status: `error`
      - Message: `The ticket could not be created because the report has a value the Maintenance Desk doesn't recognise, such as the site or the priority. The facilities team has been alerted.`
   4. (after this response) **Post message in a chat or channel**, Flow bot, Channel, Contoso Facilities (lab),
      Facilities Ops:
      `concat('<b>Ticket NOT created</b> · failed action ', first(body('Failed_actions'))?['name'], '<br>', outputs('Error_text'), '<br>Site: ', <Site>, ' · Priority: ', <Priority>, ' · Title: ', <Title>, '<br>run ', workflow()?['run']?['name'])`

## Deliberate mistake (fixed straight away)

The first version of the error response returns only Status and Message. Learn (Modify an existing flow to use with an
agent): "The response action can be used at multiple branches in the flow, but must have the same outputs at each
usage." Fix: add TicketNumber and SlaDue (empty) so both responses return the same four outputs.
