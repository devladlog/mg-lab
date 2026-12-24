# Customize SharePoint List Forms with Power Apps

Power Platform Live, episode 40. A customized form on a fictional Contoso work order list: the generated form and the SharePointIntegration control with its OnNew, OnView, OnEdit, OnSave and OnCancel; fields in a sensible order with readable names; validation (a due date required when the priority is high, no past dates on new items); conditional fields (an approver only above 1,000 euros, a status the requester can't change); publishing; going back to the default form; where the form app really lives; the limits; and when to build a standalone app instead.

- **Related guide on devladlog.com:** [Dataverse vs SharePoint lists: same data, side by side](https://www.devladlog.com/articles/powerapps/2026-11-20-dataverse-vs-sharepoint-lists-for-power-apps/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/form/formulas.fx.md` | Every formula of the form: generated and kept, changed in the episode, and what we saw in the list when testing |
| `src/seed/work-orders.csv` | The 12 fictional work orders (Porto, Lisbon, Braga) |
| `src/scripts/ppl40_prepare.py` | Creates the list *Facilities work orders* with its columns and seed items through Microsoft Graph, checks it, and deletes exactly that list; `--dry-run` prints the requests without sending them |
| `src/scripts/Get-Ppl40FormEnvironment.ps1` | Read only: which environment new SharePoint custom forms are saved to |

## Goal

Replace the default form of a SharePoint list with a Power Apps form that enforces your rules, publish it, prove it works in the list, and know how to roll back.

## Prerequisites

- A SharePoint site where you can create lists, in a Microsoft 365 tenant with Power Apps (standard licences are enough while the form uses only the SharePoint connector).
- Python 3.10 or later and a Microsoft Graph token (`az account get-access-token --resource https://graph.microsoft.com`) for the prepare script, or create the list by hand from the columns in the script.
- Optional, for the PowerShell check: Windows PowerShell 5.1 with the `Microsoft.PowerApps.Administration.PowerShell` module and an admin account.

## Tasks

1. Create the list: set `SHAREPOINT_HOST` (your tenant's SharePoint host name) and `GRAPH_ACCESS_TOKEN`, then run `python src/scripts/ppl40_prepare.py apply --site /sites/<your site>`. Check with `check`. Open the list and try its default form.
2. In the list, choose **Integrate > Power Apps > Customize forms**. Note which template Studio generates (classic or responsive), and read the generated formulas of **SharePointIntegration** (OnNew, OnView, OnEdit, OnSave, OnCancel) and **SharePointForm1.OnSuccess**.
3. Add the fields with **Edit fields**, put them in order, add a title label, and rename the value controls (`cboPriority`, `dteDue`, `txtCost`, `cboStatus`, `cboApprover`): see `src/form/formulas.fx.md`.
4. **The approver picker.** If the person picker shows a raw claims string, set its `DisplayFields` and `SearchFields` to `["DisplayName"]`.
5. **Validation.** Unlock the due date card and set `Required` to `cboPriority.Selected.Value = "High"`. Replace `SharePointIntegration.OnSave` with the guarded version (no past due dates on new items) and add `SharePointForm1.OnFailure`.
6. **Conditional fields.** On the approver card, set `Visible` and `Required` to `Value(txtCost.Text) > 1000`. On the status card, set `DisplayMode` so it's read-only on new items.
7. Keep `RequestHide()` in OnSuccess only, and put no `Launch()` or other side effects in OnNew or OnView: they can run while the form is hidden.
8. Save, then **Publish to SharePoint**. Test new, edit and cancel in the list (reload the page fully after a republish).
9. **Roll back and restore.** List settings > Form settings > *Use the default SharePoint form*, check the list, then switch back to *Use a custom form created in Power Apps*. Don't press *Delete custom form* unless you mean it.
10. Find where the form lives: run `Get-Ppl40FormEnvironment.ps1` and read Learn's guidance on designating a SharePoint form environment.
11. Clean up: switch the list back to the default form and delete the custom form if you no longer need it, then run `python src/scripts/ppl40_prepare.py teardown --site /sites/<your site>`.

## Checks

- A new item with priority High and no due date can't be saved; a new item with a past due date shows *The due date can't be in the past.*
- The approver card appears only when the estimated cost is above 1,000.
- On a new item the status card is read-only (SharePoint fills in *New* when the item is saved).
- After switching the form setting to the default form and back, the list shows your published form again without republishing.

## Microsoft Learn pages used

- [Customize a SharePoint list form](https://learn.microsoft.com/power-apps/maker/canvas-apps/sharepoint-form-integration)
- [SharePoint list integration overview](https://learn.microsoft.com/power-apps/maker/canvas-apps/sharepoint-list-integration-overview)
- [Create your first custom form](https://learn.microsoft.com/sharepoint/dev/business-apps/power-apps/get-started/create-your-first-custom-form)
- [Form functions](https://learn.microsoft.com/power-platform/power-fx/reference/function-form)
- [RequestHide function](https://learn.microsoft.com/power-platform/power-fx/reference/function-requesthide)
- [Designate the SharePoint custom form environment (PowerShell)](https://learn.microsoft.com/power-platform/admin/powerapps-powershell#designate-sharepoint-custom-form-environment)
- [Manage the default environment: designate a SharePoint form environment](https://learn.microsoft.com/power-platform/guidance/adoption/manage-default-environment#designate-a-sharepoint-form-environment)
- [Distinguish SharePoint custom form makers](https://learn.microsoft.com/power-platform/admin/admin-manage-apps#distinguish-microsoft-sharepoint-custom-form-makers-from-general-environment-makers)
- [Licence designation](https://learn.microsoft.com/power-apps/maker/canvas-apps/license-designation)
- [Power Apps licensing FAQ: licensing compliance](https://learn.microsoft.com/power-platform/admin/powerapps-licensing-faq#licensing-compliance-for-power-apps)
- [Common issues: connectors and delegation](https://learn.microsoft.com/troubleshoot/power-platform/power-apps/create-and-use-apps/common-issues-and-resolutions#connectors-and-delegation)
- [Connect to SharePoint Online](https://learn.microsoft.com/power-apps/maker/canvas-apps/connections/connection-sharepoint-online)
- [Add connection references to a solution](https://learn.microsoft.com/power-apps/maker/data-platform/create-connection-reference#add-connection-references-to-a-solution)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
