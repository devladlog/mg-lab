---
title: AS-6 practice brief - Contoso Fleet Desk
library: Brief
---

# AS-6 practice brief: Contoso Fleet Desk

Original practice scenario written for the DEVLADLOG Applied Skills series. Fictional company, people and data. It is
not an assessment task and doesn't reproduce one. Time budget: 45 minutes.

## E-mail 1 of 4. From: Rita Moreira, fleet coordinator. Subject: A desk for our vans

Hi! Our field technicians share 12 vans, and faults reach me in every possible way. Please create an agent called
Contoso Fleet Desk in the AS Practice Run solution, with the description "Logs and tracks faults on Contoso Facilities
vans and answers fleet policy questions." It should only handle fleet issues. It must never give repair advice for
brakes, steering or tyres: those issues are Grounded and must be logged. It always logs issues through a tool and never
makes up an issue number, and its e-mail replies are short. It should know our Fleet Policies documents in SharePoint
and the Fleet vehicle table.

## E-mail 2 of 4. From: Rita Moreira. Subject: Logging issues, and telling me

Please build an agent flow called Log vehicle issue. It takes the registration, a description, the severity, who
reported it and the source, adds a row to the Vehicle issue table with status Open, and returns the issue number.
When the severity is High or Grounded, it also posts an alert in the Fleet channel of our Teams team. Test it once in
the designer and check the run, then add it to the agent as a tool, with a description for the tool and for every
input.

## E-mail 3 of 4. From: Rita Moreira. Subject: Let it work on its own

Drivers e-mail us with [Fleet] in the subject: log the issue and reply with the issue number. The Daily vehicle checks
list in SharePoint gets one item per walk-round check: only checks with result Fail should log an issue. When a
Vehicle issue changes to Closed, post "back in service" with the registration in the Fleet channel. And every Monday
at 07:30 Lisbon time, post a summary of the vans whose status is Grounded in the Fleet channel.

## E-mail 4 of 4. From: Rita Moreira. Subject: Make it safe

If logging an issue fails, for example because the registration isn't one of our vans, I want an alert in the Fleet
channel and a clear answer from the agent, never a made-up number. For drivers who chat with the agent, please add a
topic called Ground a vehicle: it asks for the registration, collects the reason and the odometer reading on a card,
logs a Grounded issue and confirms the issue number. Finally, check one e-mail from start to finish in the activity
map and the Activity page.

Thanks, Rita
