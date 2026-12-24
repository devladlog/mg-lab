# Contoso Vendor Desk: what episode 3 types into Copilot Studio

All values are fictional. Copy them from here as you build. The column names use the publisher prefix `contoso` of the
[lab script](../../../../lab/); use your own prefix if your table has another one.

## Skill 1, Create from blank: vendor-request-intake

- Name: `vendor-request-intake`
- Description, first version (task 6 changes it later):
  `Use when someone wants to request, onboard or add a new vendor: collects the four request details and explains who approves the request.`
- Instructions: the Markdown body of `../skills/vendor-request-intake.md` (everything after the front matter).

## Skill 2, Generate with AI: vendor-renewal-reminder

Describe it with this text, then answer Copilot's questions briefly (one or two answers, no more):

`A skill that helps a budget owner with a vendor renewal: it asks for the vendor and the renewal date, says that the decision is due at least 90 days before the renewal date, and drafts a short reminder message. Name it vendor-renewal-reminder.`

If Copilot asks for anything else, answer: `Keep it short and use only the Contoso Vendor Renewals and Offboarding policy.`

## Skill 3, Upload a skill: vendor-risk-summary

Check first, in the terminal, from the episode folder: `python src/skillcheck/skillcheck.py src/skills/incoming` (fails),
then `python src/skillcheck/skillcheck.py src/skills` (passes). Upload `src/skills/vendor-risk-summary.md`.

## Skill update (task 6)

New description of `vendor-request-intake`, from the policy rule that a renewal with a changed scope needs a request:

`Use when someone wants to request, onboard or add a new vendor, or renew a vendor with a changed scope: collects the four request details and explains who approves the request.`

## Tool: Get vendor request status (Microsoft Dataverse, List rows)

| Field | Value |
|---|---|
| Name | `Get vendor request status` |
| Description | `Looks up one Contoso vendor request by its request number (VR- and four digits) and returns the vendor, category, yearly cost, approval tier and status. Use when someone asks about a vendor request they name.` |
| Table name | Custom value: `Vendor Requests` |
| Select columns | Custom value: `contoso_requestnumber,contoso_vendorname,contoso_category,contoso_estimatedannualcost,contoso_approvaltier,contoso_status` |
| Filter rows | Dynamically fill with AI. Description: `An OData filter for one vendor request, exactly in the form contoso_requestnumber eq 'VR-0003'. Use only a request number the user gives (VR- followed by four digits). Never filter on anything else.` |
| Row count | Custom value: `1` |
| Other inputs | leave empty |
| Permissions | Always allow (read-only lookup) |

Sentence added at the end of the instructions:

`When someone asks for the status of a vendor request and gives its number, use the Get vendor request status tool. If they don't give a number, ask for it. Never guess a status.`

## Preview (two messages, no more)

1. `We'd like to onboard Tailspin Toys for brochure printing, about 9,000 euros a year. What do you need from me?`
2. `What's the status of VR-0003?`
