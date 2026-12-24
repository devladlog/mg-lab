# Contoso Care queue design (AB-250 Exam Prep #3)

Fictional lab design, built in a Dynamics 365 Contact Center trial. *You* is your own user; Alex, Sam, Jordan, Riley and
Taylor are the five test users from episode 2. Rules checked on Microsoft Learn on 23 Dec 2026:
[Create and manage queues](https://learn.microsoft.com/dynamics365/customer-service/administer/queues-omnichannel),
[Assignment methods](https://learn.microsoft.com/dynamics365/customer-service/administer/assignment-methods),
[Operating hours](https://learn.microsoft.com/dynamics365/customer-service/administer/create-operating-hours),
[Manage overflow](https://learn.microsoft.com/dynamics365/customer-service/administer/manage-overflow).

| Queue | Type | Priority | Members | Assignment method | Operating hours | Overflow |
|---|---|---|---|---|---|---|
| Priority Care | Messaging | 1 | you | Least active (default for messaging) | none (24/7) | none |
| Orders & Delivery | Messaging | 3 | you, Alex, Sam | Advanced round robin | Lisbon business hours | before queued: out of hours -> end conversation; more than 10 open -> transfer to Overflow. In queue: draft playbook (10 min -> Overflow), not published |
| Repairs & Warranty | Messaging | 3 | you, Jordan, Riley | Highest capacity | Lisbon business hours | none yet |
| Billing | Messaging | 3 | you, Sam, Taylor | Advanced round robin | Lisbon business hours | none yet |
| Contoso Cases | Record | 4 | you, Alex | Custom: High priority cases first | none (24/7) | none |
| Overflow | Messaging | 5 | all six | Highest capacity | none (24/7) | none (it's the fallback queue of the chat workstream in episode 4) |

Operating hours record **Lisbon business hours**: Monday to Friday 09:00-18:00, time zone (GMT+00:00) Dublin, Edinburgh,
Lisbon, London; holiday 10 June 2027 (Portugal Day).

Custom assignment method **High priority cases first** (Contoso Cases):
- Prioritization ruleset: rule 1 Priority = High, order by Created On; rule 2 Priority = Normal, order by Created On.
  Everything else follows, first in first out.
- Assignment ruleset: Presence status = Available (custom methods don't inherit presence, capacity or skill matching
  from the workstream).

Design notes:
- Lower queue priority numbers are served first when a representative belongs to several queues with waiting work.
- A fallback queue ignores its overflow settings and assigns directly, so it must have members.
- Least active isn't available for record queues; none of the built-in methods consider representatives' own working
  hours (use a custom rule with the "Is working" operator for that).
