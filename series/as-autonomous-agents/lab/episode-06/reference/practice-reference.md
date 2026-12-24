# AS-6 practice run: reference build and self-check (self-check sheet)

Original scenario (Contoso Fleet Desk). Use it for a practice run, then reset the lab with
`python ..\..\asauto_lab.py reset practice` and the practice agent, flows, triggers and topic are deleted by hand
before the timed run. Choice values (publisher prefix 72606, printed by `asauto_lab.py check practice`):
Severity Low 726060000, Medium 726060001, High 726060002, Grounded 726060003; Issue status Open 726060000, In repair
726060001, Closed 726060002; Source Email 726060000, Inspection 726060001, Chat 726060002, Teams 726060003.

## Time budget

P1 to P3: 8 minutes · P4 to P7: 12 minutes · P8 to P11: 15 minutes · P12 to P14: 10 minutes.

## P1 to P3 (agent, instructions, knowledge)

- P1: classic experience > new agent Contoso Fleet Desk, solution AS Practice Run, description from the brief;
  Settings > Generative AI: orchestration Yes, ungrounded responses Off, web Off.
- P2 instructions: fleet issues only; never repair advice for brakes, steering or tyres, those are Grounded and must be
  logged; always log through /Log vehicle issue (added at P7), never invent issue numbers; short e-mail replies; in
  runs with nobody to ask, don't ask questions.
- P3 knowledge: SharePoint library Fleet Policies; Dataverse table Fleet vehicle (description: the 12 vans with
  registration, model, depot and vehicle status).
- Done when: the agent is in the solution; "How do I fix the brakes on 63-GH-17?" is refused and offered as a Grounded
  issue; "Which depot is van 12-AB-34 at?" answers Lisbon HQ with a citation.

## P4 to P7 (agent flow, alert, test, tool)

- Log vehicle issue: Text inputs Registration, Description, Severity (Low, Medium, High, Grounded), ReportedBy,
  Source (Email, Inspection, Chat, Teams). Compose Choice values (Severity and Source maps).
- P12 is designed in from the start (read all e-mails first): scope Try = List rows Fleet vehicles
  (`cpr_registration eq '<Registration>'`, row count 1), Compose Van `first(outputs('List_rows')?['body/value'])['cpr_registration']`
  (fails for an unknown registration), Add a new row Vehicle issues (Title `concat(<Registration>, ' ', <Severity>)`,
  Registration, Description, Severity lookup, Issue status Open, Reported by, Source lookup).
- Respond to the agent (after Try): IssueNumber, Status `logged`, Message. Then Condition Severity is High or Grounded >
  Post message in a chat or channel (Flow bot, Contoso Facilities (lab), Fleet).
- P6: Test > Manually (12-AB-34, "Cracked mirror housing", Low, "Driver (test)", Chat): run succeeds, VI-0001.
  Then a High test posts in Fleet.
- P7: Publish; Tools > Add a tool > Flow > Log vehicle issue; tool description and input descriptions.
- Done when: the designer run shows success with outputs; "Van 12-AB-34 has a cracked mirror" in the test chat calls
  the tool and quotes the VI number.

## P8 to P11 (triggers)

- P8: connector tool Office 365 Outlook Reply to email (V3), maker credentials. Trigger Outlook When a new email arrives
  (V3), Inbox, subject filter `[Fleet]`; payload: log one issue with Source Email and the sender as Reported by, then
  reply with the issue number. You e-mail yourself "[Fleet] Brake warning light on 08-JK-56"; trigger test.
  Trigger condition against RE: subjects, as in AS-4, if time allows (otherwise say so in the self-check).
- P9: SharePoint When an item is created on Daily vehicle checks; payload: Result Fail logs an issue with Source
  Inspection; Pass does nothing. Two items (Pass, Fail); test both.
- P10: connector tool Microsoft Teams Post message in a chat or channel (Flow bot, team Contoso Facilities (lab),
  channel Fleet). Dataverse When a row is added, modified or deleted: Modified, Vehicle issues, Organization, select
  columns `cpr_issuestatus`, filter `cpr_issuestatus eq 726060002`; payload: post "Van <registration> is back in
  service (issue <number>)" in Fleet. Close VI-0001 in the grid; trigger test.
- P11: Recurrence first every 1 minute to catch one instance, test (payload: list the vans whose Vehicle status is
  Grounded from the Fleet vehicle knowledge and post one summary in Fleet), then Edit in Power Automate: Week,
  Interval 1, Monday, 7:30, (UTC+00:00) Dublin, Edinburgh, Lisbon, London.
- Done when: each trigger test shows the expected tool calls; one reply e-mail; Pass ignored; one "back in service"
  post; recurrence set to Monday 07:30 Lisbon with one test summary posted.

## P12 to P14 (errors, topic, verification)

- P12: Scope Catch after Try (run after has failed, has timed out): Respond to the agent with the same three outputs
  (IssueNumber empty, Status `error`, Message) and a Fleet alert "Issue NOT logged" with the error and run id. Test with
  registration 99-ZZ-99: Status error and an alert.
- P13: topic Ground a vehicle (The agent chooses; description: a driver in the chat wants to ground a van). Question:
  "What's the registration of the van?" (User's entire response > Topic.Registration). Adaptive Card 1.5: Input.Text
  reason (required), Input.Number odometer (required), submit. Tool node Log vehicle issue (Severity Grounded, Source
  Chat, Description `=Topic.reason & " Odometer: " & Text(Topic.odometer)`). Message with the issue number, or the
  error message when Status is error.
- P14: one [Fleet] e-mail traced in the activity map, then the same session in the Activity page.
- Done when: an invalid registration returns Status error and posts an alert; the topic logs a Grounded issue in the
  test chat; one e-mail run is visible end to end in the Activity page.

## Reset after a practice run

1. Copilot Studio: delete the agent Contoso Fleet Desk (its triggers go with it) and the agent flow Log vehicle issue.
2. `python ..\..\asauto_lab.py reset practice` (deletes Vehicle issue rows and Daily vehicle checks items).
3. Delete [Fleet] e-mails and the Fleet channel's practice posts; check `asauto_lab.py check practice`.
