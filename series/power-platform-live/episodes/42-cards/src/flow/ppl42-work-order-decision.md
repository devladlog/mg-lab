# PPL42 Work order decision: the flow, step by step

An instant cloud flow in your lab solution (the series uses *PPLive Lab*), as the episode builds it in the new designer. Fictional Contoso data. There's no exported definition: the solution isn't exported in the episode, so rebuild the flow from this sheet.

## Before the flow: the connection reference

In the solution: **New** > **More** > **Connection reference**.

| Field | Value |
|---|---|
| Display name | `PPL42 Teams` |
| Connector | Microsoft Teams |
| Connection | your existing Microsoft Teams connection (create one under **Connections** first if you have none) |

The Teams actions below then open *Connected to PPL42 Teams*, and the flow reuses that connection through the reference.

## Create

In the solution: **New** > **Automation** > **Cloud flow** > **Instant**. In *Build an instant cloud flow*:

| Field | Value |
|---|---|
| Flow name | `PPL42 Work order decision` |
| Trigger | Manually trigger a flow |

## Trigger: Manually trigger a flow

Three inputs, all **Text**: `Work order`, `Site`, `Priority`. The trigger also outputs *User name* and *User email* for whoever runs the flow; the flow uses that e-mail address as the recipient, so no address is typed anywhere.

## Action 1: Microsoft Teams, Post adaptive card and wait for a response

| Parameter | Value |
|---|---|
| Connection | *Connected to PPL42 Teams* (the connection reference) |
| Post as | Flow bot |
| Post in | Chat with Flow bot |
| Message | the JSON of `../cards/ppl42-work-order.json`, pasted, then each placeholder replaced with dynamic content, inside its quotes: `WO_TITLE` with *Work order*, `WO_SITE` with *Site*, `WO_PRIORITY` with *Priority*, `WO_REQUESTER` with the trigger's *User name* |
| Update message | `Thanks, your decision on this work order was recorded.` |
| Recipient | open the field's gear menu and choose **Use dynamic content**, then the trigger's *User email* |

Use straight quotes only: curly quotes pasted from a word processor break the JSON. The action has no *Should update card* parameter today: its advanced parameters are *Update message* and *IsAlert*.

**Settings** tab: **Action timeout** stays empty, which means the default. A run waits 30 days at most; for anything that waits on a person, Learn advises an explicit timeout (an ISO 8601 duration such as `P3D`) with a branch that handles no answer.

## Action 2: Microsoft Teams, Post message in a chat or channel

| Parameter | Value |
|---|---|
| Post as | Flow bot |
| Post in | Chat with Flow bot |
| Recipient | **Use dynamic content**, then the trigger's *User email* |
| Message | `PPL42: ` *Work order* ` at ` *Site* `: ` *expression 1* `. Comment: ` *expression 2* |

Once the card JSON holds tokens, the dynamic content list under the wait action shows only **Body**. So read the answer with two expressions in the **fx** editor, by the card's input ids:

```text
body('Post_adaptive_card_and_wait_for_a_response')?['data']?['decision']
body('Post_adaptive_card_and_wait_for_a_response')?['data']?['comment']
```

After a reload, the designer shows them as *data.decision* and *data.comment*. If you rename the wait action, change the name inside `body('...')` too: spaces become underscores.

## Save and check

**Save**, then open the **Flow checker** in the designer header: 0 errors, 0 warnings.

## The test run

From the flow's details page, **Run**: Work order `Badge reader at loading dock offline`, Site `Porto`, Priority `High`, then **Run flow** and **Done**. In Teams, the **Workflows** chat shows the card. Choose *Schedule for next week* with the comment `Order the reader now, fit it on Monday` and **Send decision**. The summary reads:

```text
PPL42: Badge reader at loading dock offline at Porto: Schedule. Comment: Order the reader now, fit it on Monday
```

The wait action's outputs hold `data.decision`, `data.comment` and the responder's details.
