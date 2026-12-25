# After Cards: Adaptive Cards in Teams

Power Platform Live, episode 42. Cards for Power Apps are retired: since 29 August 2025, cards shared in Teams don't function, and nobody can create or run one. This episode rebuilds the idea with the replacement Learn recommends. You write an Adaptive Card as JSON and keep it in the repo, check it offline, and post it to Teams from a Power Automate flow that waits for the answer.

- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/cards/ppl42-work-order.json` | The work order card: schema 1.5, four facts with placeholders, a required *Decision* choice set, an optional *Comment* and one *Send decision* button |
| `src/cards/ppl42-notice.json` | A notice card with an *Open URL* button: fine for a plain post, wrong for a wait action |
| `src/tools/card_check.py` | An offline checker for what Learn documents as breaking on this path (rules AC001 to AC012). It never connects to anything |
| `src/flow/ppl42-work-order-decision.md` | The flow, step by step: the connection reference, the trigger, both Teams actions, the two expressions and the test run |
| `tests/` | Seven tests for the checker, the two cards and a fixture with every problem (`python -m pytest -q tests`) |

## Goal

Ask one person one question in a Teams chat, get a validated answer back, and act on it. The card is plain JSON, previewed in the designer and checked before it goes into a flow. The flow posts it as the Flow bot, waits, replaces the card once someone answers, and uses the decision and the comment.

## Prerequisites

- A Power Platform environment with Dataverse and an unmanaged solution (the series uses *PPLive Lab*).
- Microsoft Teams, with the **Workflows** app allowed in the Teams admin center, and a Microsoft Teams connection in Power Automate.
- Python 3.10 or later for the checker and the tests (`pip install -r requirements-test.txt`).

## Tasks

1. **Read the card.** Open `src/cards/ppl42-work-order.json`. The fact set's values hold placeholders in capitals (`WO_TITLE`, `WO_SITE`, `WO_PRIORITY`, `WO_REQUESTER`): the spots the flow fills with dynamic content. The two input ids, `decision` (required, with an error message) and `comment` (optional, multi-line), are the whole contract between the card and the flow.
2. **Preview it in the designer.** Open the Adaptive Card designer on Microsoft's Adaptive Cards site: a public page, no sign-in needed. Paste the JSON into the **Card payload editor**. The preview draws the facts with their placeholders and the decision with its choices. Use the theme switch to see the card in the light theme and in the dark one. Then choose **Preview**, which draws the card at every width, and select **Send decision** with nothing chosen: the card's own error message appears under the choices, with no flow involved.
3. **Check it offline.** Run:

   ```
   python src/tools/card_check.py src/cards/ppl42-work-order.json --mode wait
   python src/tools/card_check.py src/cards/ppl42-work-order.json --mode post
   python src/tools/card_check.py tests/fixtures/cards/bad-card.json
   python -m pytest -q tests
   ```

   In wait mode, the card is clean: version 1.5, about 1.5 KB, two inputs, one action, and an INFO line listing the four placeholders. In post mode it fails with AC006: a card posted without waiting can only use *Open URL* buttons. The bad card fails on templating with `${...}`, a duplicate input id and an `http` image, and warns about version 1.6, a missing label and error message, Teams limits and `Action.Execute`. Seven tests pass.
4. **A connection reference.** In your solution, select **New** > **More** > **Connection reference**: display name `PPL42 Teams`, connector Microsoft Teams, and your existing Teams connection. The flow reuses that connection through the reference.
5. **Create the flow in the solution.** In the solution, select **New** > **Automation** > **Cloud flow** > **Instant**. In the dialog, name the flow `PPL42 Work order decision`, choose **Manually trigger a flow** and select **Create**. Starting from the solution means the flow and its connection reference travel with it. In the trigger, add three **Text** inputs: *Work order*, *Site* and *Priority*. The trigger also gives you the name and e-mail address of whoever runs the flow.
6. **Post the card and wait.** Add the Microsoft Teams action **Post adaptive card and wait for a response**. The connector page lists older actions with the same idea as deprecated, so pick this one. It opens *Connected to PPL42 Teams*. Then fill it in, as in `src/flow/ppl42-work-order-decision.md`:
   - **Post as**: *Flow bot*. **Post in**: *Chat with Flow bot*.
   - **Message**: paste the card JSON, then select each placeholder and replace it with dynamic content: *Work order*, *Site*, *Priority*, and the trigger's *User name* for *Requested by*.
   - **Update message**: `Thanks, your decision on this work order was recorded.`, the text that replaces the card once someone answers.
   - **Recipient**: a people picker until you open its gear menu and choose **Use dynamic content**. Then pick the trigger's *User email*. In real use, you'd put the supervisor's address here.

   Use straight quotes only: Learn's troubleshooting list for this field says curly quotes from a word processor break the JSON.
7. **Use the answer.** Add Microsoft Teams **Post message in a chat or channel**: *Flow bot*, *Chat with Flow bot*, and the trigger's *User email* as the recipient (**Use dynamic content** again). In the message, type `PPL42: `, the *Work order* token, ` at `, the *Site* token and `: `. Under the wait action, the dynamic content list shows only **Body**, so read the answer with two expressions in the **fx** editor, by the input ids:

   ```text
   body('Post_adaptive_card_and_wait_for_a_response')?['data']?['decision']
   body('Post_adaptive_card_and_wait_for_a_response')?['data']?['comment']
   ```

   Put `. Comment: ` between them. **Save**, and open the **Flow checker** in the designer header: no errors, no warnings.
8. **Look at the timeout.** Select the wait action and open its **Settings** tab: **Action timeout** is empty, which means the default. A run can wait 30 days at most. Learn's advice for anything that waits on a person is an explicit timeout, with a branch that handles no answer.
9. **Run it.** From the flow's details page, select **Run**. Enter the work order *Badge reader at loading dock offline*, the site *Porto* and the priority *High*, then **Run flow** and **Done**. In the run view, the wait action shows its waiting indicator: the run is holding until someone answers the card.
10. **Answer it in Teams.** In Teams, open the chat with the **Workflows** app. The card shows the heading, the facts from the trigger and the two inputs. Select **Send decision** with nothing chosen: the error message appears. Choose *Schedule for next week*, add the comment *Order the reader now, fit it on Monday*, and send. The update message replaces the card, so nobody can answer twice, and the flow's summary arrives below it.
11. **What the flow received.** Back in the run, now succeeded, open the wait action. Its outputs hold the answer under the input ids, `data.decision` and `data.comment`, with details about who responded. For richer information about that person, such as their department, add the Office 365 Users connector after this step. The summary action shows the message it posted. Every answer stays in the run history, with its inputs and outputs, for 28 days.
12. **The flow and its connection reference.** In the solution, filter the objects on *PPL42*: the cloud flow and the connection reference *PPL42 Teams*. In another environment, the reference is pointed at a connection that exists there, and the card's JSON travels inside the flow's definition.

## Checks

- `card_check.py` reports 0 FAIL for the work order card in wait mode, AC006 in post mode, and 3 FAIL, 7 WARN for the bad card; seven tests pass.
- The flow has the trigger with three text inputs and two Teams actions, uses the connection reference *PPL42 Teams*, and the flow checker is clean.
- An empty answer is refused on the card; one answer replaces the card with the update message.
- The summary reads `PPL42: Badge reader at loading dock offline at Porto: Schedule. Comment: Order the reader now, fit it on Monday`.

## Reference tables

### From Cards for Power Apps to Adaptive Cards

| Cards for Power Apps | Now |
|---|---|
| The Cards designer | Adaptive Card JSON, designed visually or in any editor, kept in a repository |
| Card variables | Inputs, each with an id; the flow reads the answer by those ids |
| Power Fx in the card | Expressions in the flow |
| Connectors called from the card | Ordinary flow actions, with their own connections |
| Sending a card in Teams | One Teams action: *Post adaptive card and wait for a response* |

### A card, an approval, an app or an agent?

| The question is | Use |
|---|---|
| Approve or reject | The Approvals connector: *Start and wait for an approval*, with responses and comments; it shows in Outlook and in the Approvals app in Teams |
| Your own fields and layout | An Adaptive Card |
| Several screens or a list to work through | An app in Teams ([episode 39](../39-power-apps-in-teams/)) |
| One step of a conversation | An agent: Adaptive Cards in Copilot Studio use the same JSON, with the agent as the host, and agents are billed in Copilot Credits |

### Design rules for cards in Teams

- One to three primary actions; six at most.
- No fixed width: a card must never scroll sideways.
- Three columns at most in a column set, and no more than one column with a fixed pixel width.
- Test at narrow widths: on a phone and in a meeting side panel.

### One card, one answer

- A card from a wait action can be submitted once: the run continues after the first answer and ignores the others.
- Always set an update message; without it the card resets and looks as if it could be answered again.
- Submit buttons only work on cards posted by a wait action; on a plain post, only *Open URL* buttons do.
- No run waits longer than 30 days, so plan a timeout.

### Limits to check before you post

- A message is limited to about 28 KB, everything on the card included; a bigger one fails as *request entity too large*.
- Power Automate doesn't support Adaptive Card templating: replace placeholders with dynamic content, never with `${...}`.
- Private channels aren't supported.
- The trigger *When someone responds to an adaptive card*, for a separate listener flow, only works in the default environment and doesn't combine with a plain post. Outside the default environment, the wait action is the reliable path.
- The Workflows app has to be allowed in the Teams admin center.

## Microsoft Learn pages used

- [Deprecation of Cards for Power Apps](https://learn.microsoft.com/power-platform/important-changes-coming#deprecation-of-cards-for-power-apps)
- Power Automate: [Adaptive Cards overview](https://learn.microsoft.com/power-automate/overview-adaptive-cards) · [create Adaptive Cards](https://learn.microsoft.com/power-automate/create-adaptive-cards) · [duration limits](https://learn.microsoft.com/power-automate/limits-and-config#duration-limits) · [timeout and throttling errors](https://learn.microsoft.com/power-automate/error-reference#timeout-and-throttling-errors) · [get started with approvals](https://learn.microsoft.com/power-automate/get-started-approvals) · [approvals in Teams](https://learn.microsoft.com/power-automate/teams/native-approvals-in-teams)
- Connector: [Microsoft Teams](https://learn.microsoft.com/connectors/teams/)
- Teams platform: [Adaptive Card reference](https://learn.microsoft.com/microsoftteams/platform/task-modules-and-cards/cards/cards-reference#adaptive-card) · [design effective cards](https://learn.microsoft.com/microsoftteams/platform/task-modules-and-cards/cards/design-effective-cards)
- Cards and agents: [schema and host compatibility](https://learn.microsoft.com/agents/design-guidelines/adaptive-cards-for-agent-design#schema-and-host-compatibility) · [Universal Action Model schema](https://learn.microsoft.com/adaptive-cards/authoring-cards/universal-action-model#schema) · [Adaptive Cards in Copilot Studio](https://learn.microsoft.com/microsoft-copilot-studio/guidance/adaptive-cards-overview) · [proactive Adaptive Card and wait for the response](https://learn.microsoft.com/microsoft-copilot-studio/advanced-proactive-message#send-a-proactive-adaptive-card-and-wait-for-the-user-response)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
