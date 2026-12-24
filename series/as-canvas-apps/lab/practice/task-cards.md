# Practice run: ASP Visitor Desk (task cards)

An **original scenario** written for this series (episode 5). It isn't, and doesn't imitate, the real Applied Skills assessment. Fictional Contoso data only. Read all sixteen cards before you start, then set a 45-minute timer.

## The scenario

Contoso Facilities Group runs the reception desk of Building 2. Visits are recorded in the Dataverse table **Site visits**. The receptionists have Power Apps Premium licences. An old Excel export of visits also exists, and it's out of date. The reception team needs a tablet app to:

- see upcoming visits
- open a visit
- register or update a visit, without bad badge numbers or past dates

## The data

Create it with `python src/scripts/as_canvas_lab.py practice-setup` (see the [lab README](../)): the table **Site visit** (`cpr_sitevisit`, plural *Site visits*, organization owned, in your lab solution) with 12 fictional rows, 3 visits in the past and 9 in the next three weeks.

| Column | Type | Notes |
|---|---|---|
| Visitor name (primary, `cpr_name`) | Text, 100, required | |
| Company | Text, 100 | |
| Host | Text, 100 | |
| Visit date | Date only, required | |
| Purpose | Choice: Meeting, Delivery, Maintenance, Interview | |
| Badge number | Text, 10 | for example V-1001 |
| Escort required | Yes/No, default No | |
| Parking needed | Yes/No, default No | |
| Notes | Multiline text, 2,000 | |

## The sixteen task cards

| # | Task card | Tasks practised |
|---|---|---|
| T1 | Create a blank canvas app named **ASP Visitor Desk** in **tablet** format, inside your lab solution. | Create a blank canvas app; Choose an appropriate format |
| T2 | In the app settings, set the description to "Reception visits for Building 2", turn **Auto save** on and **Lock orientation** on, and give the app icon a background colour of your choice. | Configure app settings |
| T3 | Connect the app to the reception data. Use the source that keeps Dataverse security and current data, not the Excel export. | Choose the appropriate data source type; Add a new connection |
| T4 | Using the **Office 365 Users** connection, show "Reception · " followed by the signed-in user's display name in the header of the first screen, named **HomeScreen**. | Add a new connection |
| T5 | On HomeScreen, add a vertical gallery named **galVisits**. The title is the visitor name, the subtitle the company, and the body the visit date as day and month, followed by the purpose. | Add a gallery control; Connect a gallery to a data source; Configure fields |
| T6 | galVisits shows only visits from today onwards, soonest first. | Connect a gallery to a data source |
| T7 | Selecting a visit opens a screen named **VisitDetails** with a **Fade** transition. | Configure navigation (gallery) |
| T8 | On VisitDetails, add a display form named **frmVisit** for the selected visit, with **2 columns**: Visitor name, Company, Host, Visit date, Purpose, Badge number, Escort required, Parking needed, then Notes across both columns. | Add a display form; Configure the layout of a form; Select fields |
| T9 | In frmVisit, show Visit date as a long date and Notes as multi-line text. | Configure display form controls |
| T10 | VisitDetails has a back icon that returns to HomeScreen, and an edit icon that opens **VisitEdit** with the visit in edit mode. | Configure navigation (details) |
| T11 | HomeScreen has a **New visit** button that opens VisitEdit with an empty form. | Configure submit and cancel options |
| T12 | On VisitEdit, add an edit form named **frmVisitEdit** in **1 column** with the fields of T8. Purpose uses a drop-down, Notes is multi-line, and Badge number shows the hint "V-0000". | Add an input form; Select fields and configure edit form controls |
| T13 | Validation: Visitor name and Visit date are required. A filled-in Badge number must look like **V-0000**. Visit date can't be in the past. **Save** stays disabled until all of this is true. A red label shows the form's error if a save fails. | Configure field validation; Configure validation |
| T14 | **Save** submits, shows a success notification and returns to the previous screen. **Cancel** discards the changes and goes back. | Configure submit and cancel options |
| T15 | Use the app to register this visit: **Morgan Lee**, company Fabrikam, host "Facilities desk", next Monday, Delivery, badge **V-2041**, escort required Yes, parking No. | (result check) |
| T16 | Save with the version note "Practice run v1", publish, and confirm the **Live** version. | Save a canvas app; Publish a canvas app |

**Time budget (45 minutes):** 3 reading · 4 for T1–T2 · 3 for T3–T4 · 6 for T5–T7 · 7 for T8–T10 · 12 for T11–T14 · 2 for T15 · 2 for T16 · 6 for checking.

## Self-check

| # | What has to be true | Check in |
|---|---|---|
| T1 | The app ASP Visitor Desk is listed in your lab solution, in tablet size | maker portal, `practice-check` |
| T2 | Settings show the description, Auto save on and Lock orientation on | Settings |
| T3 | The Data pane has Site visits (Dataverse) and no Excel source | Data pane |
| T4 | Office 365 Users is in the Data pane, and the header reads "Reception · " followed by your display name | Data pane, preview |
| T5 | galVisits exists, with title, subtitle and body as asked | tree view, preview |
| T6 | The 3 past visits are hidden and the soonest visit is first | preview |
| T7 | Selecting a visit opens VisitDetails with a fade | preview |
| T8 | frmVisit has 2 columns, the fields in order, and Notes across both columns | canvas |
| T9 | Visit date shows as a long date and Notes as multi-line | preview |
| T10 | Back returns to HomeScreen, and Edit opens VisitEdit with the visit's values | preview |
| T11 | New visit opens an empty VisitEdit | preview |
| T12 | frmVisitEdit has 1 column, a Purpose drop-down, multi-line Notes and the badge hint | canvas |
| T13 | With V-12, a past date or an empty name, Save is disabled; a failed save shows a red message | preview |
| T14 | Save notifies and goes back; Cancel restores the previous values | preview |
| T15 | The row Morgan Lee / Fabrikam / Facilities desk / next Monday / Delivery / V-2041 / Yes / No exists | `practice-check` |
| T16 | Versions shows "Practice run v1" as Live | Details > Versions |

When you're done: `python src/scripts/as_canvas_lab.py practice-check`, then delete the app and run `practice-teardown`.
