# PPL-40 form formulas

List: **Facilities work orders** on a SharePoint site of yours (create it with `src/scripts/ppl40_prepare.py apply`).
Form created with **Integrate > Power Apps > Customize forms**. Depending on the tenant, Studio generates the
**classic template** or the responsive one. These formulas are for the classic template: FormScreen1 > SharePointForm1
with the Title card only, plus SharePointIntegration (no TitleBand1, FormScroll1 or FormCardWrap1, and no
NumberOfColumns formula; Columns is a setting on the Display tab, 1). Studio saves the form app as soon as it opens.
Add the other fields with **Edit fields > Add field** (8 columns, Attachments left out) and move them into the order
Title, Site, Category, Priority, Due date, Estimated cost, Approver, Status, Notes. A modern Text control,
lblFormTitle, stands in for the responsive template's title band. Then rename the card value controls:

| Card | Generated value control | Renamed to |
|---|---|---|
| Priority_DataCard1 | DataCardValue5 (combo box) | cboPriority |
| Due date_DataCard1 | DataCardValue6 (date picker) | dteDue |
| Estimated cost_DataCard1 | DataCardValue7 (text input) | txtCost |
| Status_DataCard1 | DataCardValue8 (combo box) | cboStatus |
| Approver_DataCard1 | DataCardValue2 (combo box, person) | cboApprover |

The generated cards use classic controls, so the formulas use `.Selected.Value`, `.SelectedDate` and `.Text`.

## Generated, kept as is

```powerfx
// SharePointForm1.Item
If(IsBlank(SharePointIntegration.Selected), First([@'Facilities work orders']), SharePointIntegration.Selected)

// SharePointIntegration.OnNew / OnEdit / OnCancel
NewForm(SharePointForm1)
EditForm(SharePointForm1)
ResetForm(SharePointForm1)

// SharePointIntegration.OnSave (generated; replaced by the guarded version below)
SubmitForm(SharePointForm1)

// SharePointForm1.OnSuccess
ResetForm(Self); RequestHide()
```

## Changed in the episode

```powerfx
// lblFormTitle: modern Text control inserted above the form (Insert > Text), height 60, font size 20, Semibold
// SharePointForm1.Y and .Height  (the form starts below the title label and fills the rest of the screen)
lblFormTitle.Height
Parent.Height - Self.Y

// cboApprover.DisplayFields and cboApprover.SearchFields
// (generated as ["Claims"], so the picker showed the raw claims string "i:0#.f|membership|..." instead of names)
["DisplayName"]

// Due date_DataCard1.Required  (card unlocked)
cboPriority.Selected.Value = "High"

// SharePointIntegration.OnSave  (one rule the card properties can't express; the rest is SubmitForm's own check)
If(
    SharePointForm1.Mode = FormMode.New && !IsBlank(dteDue.SelectedDate) && dteDue.SelectedDate < Today(),
    Notify("The due date can't be in the past.", NotificationType.Error),
    SubmitForm(SharePointForm1)
)

// SharePointForm1.OnFailure
Notify("Not saved: " & SharePointForm1.Error, NotificationType.Error)

// Approver_DataCard1.Required and .Visible  (card unlocked; always the same formula on both)
Value(txtCost.Text) > 1000

// Status_DataCard1.DisplayMode  (card unlocked: Status is set by the facilities desk, not by the requester)
If(SharePointForm1.Mode = FormMode.New, DisplayMode.View, Parent.DisplayMode)

// SharePointIntegration.OnView  (generated ViewForm kept; read the item by its ID)
ViewForm(SharePointForm1);
Set(varItem, LookUp('Facilities work orders', ID = SharePointIntegration.SelectedListItemID))

// lblFormTitle.Text  (Studio shows "Work order #1"; in the list it shows the item's real ID)
If(
    SharePointForm1.Mode = FormMode.New,
    "New work order",
    "Work order #" & SharePointIntegration.SelectedListItemID
)
```

## Seen in the list when testing

- On a new item the read-only Status card is blank: the custom form doesn't show the column default; SharePoint fills
  in "New" when the item is saved. Priority isn't pre-filled with "Normal" either.
- Optional: to show "New" while the item is being created, set the Status card's `Default` to
  `If(SharePointForm1.Mode = FormMode.New, {Value: "New"}, ThisItem.Status)`.
- Save with a missing required field shows two messages: SubmitForm's built-in one and the OnFailure "Not saved: ...".
- The past-date Notify appears at the top of the app, so it is out of view when the form is scrolled down.
- After republishing, the list kept showing the previous version of the form until the page was fully reloaded.

Not used anywhere: `Launch()` or other imperative calls in OnNew/OnView/OnEdit (Learn: they can run in the background
while the form is hidden). `RequestHide()` stays in OnSuccess only.
