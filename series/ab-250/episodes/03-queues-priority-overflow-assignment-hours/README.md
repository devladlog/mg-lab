# Queues: Priority, Overflow, Assignment and Hours

AB-250 Exam Prep, episode 3 of 16. This episode covers the five skill bullets of *configure queues* (4.1.1 to 4.1.5), inside *configure work distribution* (10–15%): create and manage queues, queue prioritization, overflow and fallback, work assignment methods, and operating hours. Contoso Care gets six advanced queues with assignment methods, a prioritization ruleset, Lisbon business hours with a public holiday, and overflow rules before and after a work item is queued. It builds on episode 2 (users, roles and capacity profiles) and prepares episode 4, where workstreams and routing rules send work into these queues.

- **Series plan, episode list and coverage table:** [AB-250 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-250

## What is here

| Path | What |
|---|---|
| `src/queue-design.md` | The queue design table for Contoso Care: type, priority, members, assignment method, operating hours and overflow per queue, plus the custom assignment method and the design notes |

## Goal

Design fewer queues with better rules. Decide whether work may enter a queue at all (operating hours and overflow), in what order waiting work is handled (queue priority and prioritization rulesets), and which method picks the representative.

## Prerequisites

- Your Dynamics 365 Contact Center trial from [episode 2](../02-contact-center-setup-users-roles-capacity/), with the five test users (Alex, Sam, Jordan, Riley and Taylor), their roles and the capacity profiles. Your own user is the sixth member.
- Nothing in this episode costs money: the in-queue overflow playbook is saved as a draft only.

## Tasks

All settings are in the **Copilot Service admin center**.

1. **Look at the default queues.** Open **Customer support** > **Queues** > **Advanced queues**. The trial has the three default queues Learn describes: a default messaging queue, a default entity queue for records and a default voice queue. Every user with the Omnichannel agent role is automatically a member. Open one: only the assignment method can be changed. Learn's advice is to create your own advanced queues with your own assignment strategy.
2. **Create Orders & Delivery.** Select **New**: name **Orders & Delivery**, type **Messaging**, queue priority **3** (lower numbers are served first). Create it, then add the members: you, Alex and Sam. Members only receive work if their presence and capacity allow it. The assignment method shows *Least active*, the default for new voice and messaging queues; switch it to **Advanced round robin**. Add a metrics threshold: service level threshold **60** seconds, short abandoned threshold **10** seconds. Save and close.
3. **Copy it twice.** Select Orders & Delivery > **Copy**: the copy inherits every setting, with *Copy of* in front of its name.
   - Rename it **Repairs & Warranty**, replace the members with you, Jordan and Riley, and choose **Highest capacity**: repair chats vary a lot and this team's capacity profiles differ.
   - Copy again for **Billing**: members you, Sam and Taylor; keep *Advanced round robin*.

   The metrics thresholds come along with the copies, so service level reporting stays consistent.
4. **Three more queues.**
   - **Priority Care**: messaging, priority **1**, member you, method *Least active*. Whenever a representative belongs to several queues with waiting work, Priority Care is served first.
   - **Overflow**: messaging, priority **5**, all six users, method *Highest capacity*. It's where work goes when other queues can't take it.
   - **Contoso Cases**: **record** queue for cases, priority **4**, members you and Alex. Open the assignment method list: *Least active* isn't offered, because it's for voice and messaging queues only. Choose *Highest capacity* for now.

   Notice there's no queue per product line: that's what skills are for, in episode 4.
5. **A custom assignment method.** On Contoso Cases, open the assignment method and select **Create new**: **High priority cases first**.
   - Prioritization ruleset, rule 1 *High priority*: Case > Priority equals High, order by Created On ascending. Rule 2 *Normal priority*: Priority equals Normal. Everything else follows, first in, first out.
   - Assignment ruleset, rule *Available with capacity*: Presence status equals Available. Look at the capacity and skill conditions and the order-by options before you save. A custom method doesn't inherit presence, capacity or skill matching from the workstream: you write them yourself.

   Save and close.
6. **Lisbon business hours.** Open **Operations** > **Calendars** > **Operating hours** > **New**: **Lisbon business hours**, with a description. Save: the working hours tab appears with Learn's default of 8:00 to 17:00. Add working hours of **09:00 to 18:00**, repeating weekly Monday to Friday, in the time zone *(GMT+00:00) Dublin, Edinburgh, Lisbon, London*. Choosing the time zone is what makes daylight saving time work without touching the record. Then add a **holiday**: **10 June 2027**, Portugal Day. On that date the queues that use this record are closed, even though it's a Thursday. Save.
7. **Attach the hours.** On Orders & Delivery, Repairs & Warranty and Billing, open **Operation hours** > **Set operation hours** and choose *Lisbon business hours*. Priority Care, Overflow and Contoso Cases stay open around the clock: a queue without an operating hours record is open 24/7.
8. **Overflow before queueing.** On Orders & Delivery, open **Overflow handling** > **Before work items are queued** and add two condition-action pairs:
   - *Out of operation hours*: **End conversation**. The customer sees an automated message, which you can edit with *Edit automated messages for overflow actions*.
   - *Work item limit exceeds* **10**: **Transfer to a different queue**, Overflow.

   Learn's detail: queue position is updated only every ten seconds, so items evaluated in the same ten seconds use the same snapshot, and the limit can be passed briefly during a burst. Save and close.
9. **In-queue overflow, as a draft.** Open **Customer support** > **Conversation orchestration** > **New** and pick the waiting-time overflow template from the prompt gallery. Apply it to Orders & Delivery on the messaging channel, with one branch: when the waiting time in queue exceeds **10 minutes**, transfer to Overflow. No context variables. **Save as draft** and look at **Publish** and its credits confirmation, but don't publish. Learn says a playbook with a single branch and only the waiting time condition doesn't use Copilot credits, while extra conditions, branches or context variables do. Credits are consumed when you publish, and Learn lists consumption-based billing among the prerequisites.
10. **Compare with the design.** Check every queue against `src/queue-design.md`.

## Checks

- Six advanced queues: Priority Care (1), Orders & Delivery, Repairs & Warranty and Billing (3), Contoso Cases (4, record) and Overflow (5, all six users).
- Contoso Cases uses *High priority cases first*, with two prioritization rules and a presence rule.
- *Lisbon business hours* has the holiday on 10 June 2027 and is set on the three specialist queues only.
- Orders & Delivery has two pre-queue overflow pairs, and the playbook is a draft.
- Quick check:
  - A representative belongs to Billing and Priority Care, and both have waiting work. Which is served first? Priority Care: priority 1 before priority 3.
  - A case escalated to high priority while it waits: when does it move up? On the next assignment cycle, because the prioritization ruleset is evaluated in every cycle.
  - Your workstream's fallback queue has no members. What happens? The fallback queue ignores its overflow settings and assigns directly, so the work item has nowhere to go: give a fallback queue members.

## Reference tables

### Queue types

| Type | Takes |
|---|---|
| Messaging | Live chat, SMS, Microsoft Teams and social conversations |
| Record | Dataverse records, such as cases and e-mails |
| Voice | Inbound and outbound calls |

The types prevent cross-channel assignment errors: route-to-queue rules and transfers offer only queues of the matching type.

### Default queue or fallback queue?

| Term | What it is |
|---|---|
| Default queues | The three system-defined queues; every Omnichannel agent is a member; only the assignment method can change |
| Fallback queue | A queue you choose on a workstream: it catches work when classification fails, a route-to-queue rule throws an error, or no rule matches. It ignores overflow and assigns directly, so it must have members |

### Two levels of priority

| Level | Decides |
|---|---|
| Queue priority | Across queues: a lower number is served first |
| Inside a queue | First in, first out by default; a **prioritization ruleset** (one per queue) sorts work into buckets, served in order, with an order-by attribute inside each bucket |

### Assignment methods

| Method | How it picks |
|---|---|
| Highest capacity | Most free capacity first; ties broken by round robin |
| Advanced round robin | Rotation in the order people were added to the queue, then last assignment time |
| Least active | Idle longest, by the last time capacity was released; voice and messaging only (the default for new voice and messaging queues) |
| Create new | Your prioritization and assignment rulesets; presence, capacity and skills aren't inherited |
| No auto assignment | Work stays in the queue until a representative picks it from the inbox or a supervisor assigns it |

None of the built-in methods consider representatives' own working hours: use a custom rule with the *Is working* operator for that.

### When assignment runs

- A new work item in the queue, a presence change, a representative added to the queue.
- A capacity change at runtime (a manual capacity edit doesn't trigger one).
- For records, every five minutes.
- Rejecting a notification or letting it time out counts as declining. After three declines (a limit you can set from one to five), the item isn't offered to that representative again, though they can still pick it manually.

### Three calendars, three jobs

| Calendar | Job |
|---|---|
| Operating hours | When a queue is active and routes work; outside them, the overflow rules decide |
| Holiday | A date or range inside an operating hours record, treated as closed |
| Customer service calendar | When SLA timers count down on cases; it doesn't have to match |

### Overflow before a work item is queued

| Condition | Voice | Messaging | Record |
|---|---|---|---|
| Out of operation hours | Yes | Yes | Yes |
| Work item limit exceeds (1–100) | Yes | Yes | – |
| Average wait time (30 s to 60 min) | Yes | – | – |

Actions: voice can assign anyway, direct callback, end the call, transfer to a queue or an external number, or go to voicemail. Messaging can assign anyway, end the conversation or transfer to a queue. Records can only assign anyway or transfer to a queue. If several conditions are true, the operating hours action runs first, then the others in the order you defined.

### Overflow after a work item is queued

- The trigger: waiting time in queue exceeds a threshold, because nobody is free or people decline. Ranges: 1 to 60 minutes for voice, 1 minute to 2 days for messaging, 3 minutes to 2 days for records.
- New in-queue overflow for voice and messaging is a conversation orchestration playbook, with an upgrade path for legacy settings. Records keep the legacy in-queue settings.
- Newer options: in preview, an AI-powered playbook can act at once when no representative who meets the assignment criteria is available. Overflow can be specific to one route-to-queue rule. The representative availability APIs let an agent check queue availability before escalating. Queue profiles customize conversation behavior per queue.

### The Service Operations Agent

A self-service assistant in the Copilot Service admin center, launched from the *Conversational setup* tile. You describe what you want and it runs the steps with a person in the loop, through a Dataverse connection you allow when asked. It can create queues and assign users, create skills and set up operating hours. It's a preview available in the United States and in English only, so a trial in Europe doesn't have it.

## Microsoft Learn pages used

- [AB-250 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-250)
- Training: [configure queues in Contact Center](https://learn.microsoft.com/training/modules/configure-queues-contact-center/) · [create and manage queues](https://learn.microsoft.com/training/modules/configure-queues-contact-center/2-create-manage-queues) · [queue availability](https://learn.microsoft.com/training/modules/configure-queues-contact-center/3-manage-queue-availability) · [queue behavior](https://learn.microsoft.com/training/modules/configure-queues-contact-center/4-control-queue-behavior) · [the Copilot Service admin center](https://learn.microsoft.com/training/modules/configure-core-capabilities-contact-center/2-explore-copilot-service-admin-center)
- Queues and routing: [queues](https://learn.microsoft.com/dynamics365/customer-service/administer/queues-omnichannel) · [assignment methods](https://learn.microsoft.com/dynamics365/customer-service/administer/assignment-methods) · [operating hours](https://learn.microsoft.com/dynamics365/customer-service/administer/create-operating-hours) · [overflow](https://learn.microsoft.com/dynamics365/customer-service/administer/manage-overflow) · [conversation orchestration](https://learn.microsoft.com/dynamics365/contact-center/administer/configure-conversation-orchestration) · [queue profiles](https://learn.microsoft.com/dynamics365/contact-center/administer/manage-queue-profiles) · [Service Operations Agent](https://learn.microsoft.com/dynamics365/contact-center/administer/use-service-operations-agent)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
