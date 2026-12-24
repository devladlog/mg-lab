# Gallery, Navigation and the Details Screen

DEVLADLOG Applied Skills: Create and Manage Canvas Apps with Power Apps, episode 3. It covers groups G3 and G4 of the PL-7001 study guide, word for word:

- G3, configure a gallery: add a gallery control; connect a gallery to a data source; configure fields; configure navigation.
- G4, configure a details screen: add a display form; configure the layout of a form; select fields and configure display form controls; configure navigation.

It ends with a four-minute drill. The one property between the two screens is the gallery's **Selected**.

- **Series plan and episode list:** [Applied Skills: canvas apps](../../)
- **Lab script:** [AS canvas apps lab](../../lab/)
- **Previous episode:** [Blank app, format, settings, connections](../02-blank-app-format-settings-connections/)

## Goal

Give **ASC Catalog Manager** three named screens: a browse screen with a searchable gallery, a details screen with a display form laid out on a grid, and an empty edit screen for episode 4. Wire the navigation both ways, test delegation in ten seconds, and check every task the way a scorer would.

## Prerequisites

- **ASC Catalog Manager** from [episode 2](../02-blank-app-format-settings-connections/), saved in your lab solution with the data sources *Catalog items* and Office 365 Users.
- The **Catalog items** table of the [Power Platform build-along](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) with its fictional rows: two items match *glove*, and there are active *Tools and equipment* items for the drill.
- Premium rights to play an app that uses Dataverse (see episode 2). Nothing in this episode writes to the table: every test only reads.
- [`src/app/formulas.yaml`](src/app/formulas.yaml): every control and formula of the episode, in order.

## Tasks

1. **Name the screens first.** In the tree view, rename *Screen1* to **BrowseScreen**. Add two blank screens, **DetailScreen** and **EditScreen**. Formulas refer to screens by name, and a task often names them: a navigation to *Screen2* isn't the one the task asked for. Then select the **App** object and set **StartScreen** to `BrowseScreen`. Learn recommends *StartScreen* over a *Navigate* in *App.OnStart*, because it's declarative.
2. **Add and connect a gallery (G3).** On BrowseScreen, **Insert** > **Vertical gallery** and choose *Catalog items* as its data source: the gallery's **Items** property now says `'Catalog items'`. Rename it **galItems**. In the properties pane, pick the layout *Title, subtitle, and body*.
3. **What a gallery is.** **Items** is the table it shows. The template is designed once, in the first row, and repeated for every record. Inside the template, **ThisItem** is the current row's record. **Selected** is the record the user picked.
4. **Configure fields (G3).** In the properties pane, **Fields** > **Edit**: title *Name*, subtitle *SKU*, body *Category*. That's often all a task asks for. Then refine the labels with the formulas in `formulas.yaml`: the subtitle joins the SKU and a formatted price, and the body uses `Text(ThisItem.Category)`, because a choice column needs `Text()` for its label. A column whose display name has a space is written in single quotes: `ThisItem.'Unit price'`.
5. **Search, filter, sort.** Above the gallery, insert a modern **Text input** named **txtSearch**, with the placeholder *Search by name or SKU*. Its output is the **Text** property, and it updates on every keystroke by default. Set the gallery's **Items** to the `Sort(Search(Filter(...)))` formula in `formulas.yaml`: active items only, searched by name and SKU, sorted by name.
6. **The ten-second delegation test.** In **Settings**, set the **data row limit** to **1**. Type *glove*: both glove items still appear, so the filter and the search run on the server. Set the limit back to **500**.
7. **Show the selection.** Set the gallery's **TemplateFill** to `If(ThisItem.IsSelected, RGBA(255, 214, 0, 0.25), Color.White)`, Learn's pattern for highlighting the selected row. Alt-click two rows: the highlight follows. **TemplateSize** sets each row's height. **Default** is the record selected when the gallery first loads; left empty, it's the first one.
8. **Configure navigation from the gallery (G3).** Set the gallery's **OnSelect** to `Navigate(DetailScreen, ScreenTransition.Cover)`. *Navigate* and *Back* work only in behavior formulas, the *On…* properties. The default transition is *None*, and *Back* uses the inverse of the transition that brought you there. The arrow icon in the template already calls `Select(Parent)`, which runs the gallery's *OnSelect*.
9. **Add a display form (G4).** On DetailScreen, **Insert** > **Display form**. Set its **DataSource** in the properties pane on the right, not in the formula bar: typed in the formula bar, the form starts with no fields. Choose *Catalog items* and rename the form **frmView**. Set its **Item** to `galItems.Selected`, and add a header text, **lblDetailTitle**, with `galItems.Selected.Name`. Display and edit forms aren't supported inside a gallery, so the form goes on its own screen.
10. **Select the fields (G4).** **Fields** > **Edit fields**. Keep *Name*, *SKU*, *Category*, *Unit price*, *Unit* and *Active*, and add *Preferred vendor* (the lookup to the vendor accounts) and *Modified On* (a system column). Remove anything else, and order the cards by dragging them or with **Move up** and **Move down**. A task usually names the fields it wants: make the list match exactly.
11. **Configure the layout (G4).** The form starts with three columns, Learn's default for a tablet (a phone form starts with one). Set **Columns** to **2** and **Layout** to *Vertical* (the label above its value). With **Snap to columns** on, widen the *Name* card by its right handle until it spans both columns.
12. **Configure the display form controls (G4).** In the fields pane, expand a field: its **control type** list changes how the card displays its value, without unlocking. For the unit price you need more, so select its card, open **Advanced** and choose **Unlock to change properties**. Set **DisplayName** to `"List price"`, and the value label's **Text** to `Text(Parent.Default, "#,##0.00")`. Unlock a card only when you must: you can't lock it again.
13. **Configure navigation from the details screen (G4).** Add a back arrow icon in the top left, **icoBack**, with **OnSelect** `Back()`. It returns to the screen the user came from, with the inverse of the cover transition, and it keeps working when a screen can be reached from more than one place (episode 4). Add an edit icon in the top right, **icoEdit**, and leave its *OnSelect* empty until episode 4.
14. **Play it, then drill.** Preview from BrowseScreen: type *glove* (two rows), open *Nitrile gloves*, and check the header, the two columns, the list price with two decimals, the vendor and the modified date. **Back**: the list is where you left it. Then the four-minute drill:
    - A new screen **DrillList** with a horizontal gallery **galDrill**: only active *Tools and equipment* items, with the name as title and the price as subtitle.
    - A new screen **DrillDetail** with a one-column display form: *Name*, *SKU* and *Unit price* for the selected item.
    - Navigation both ways, then play it. The formulas are under `drill` in `formulas.yaml`.

    Afterwards, delete both drill screens and save: the app is back to its three screens.

## Checks

- The tree view shows BrowseScreen, DetailScreen and EditScreen, and the app's StartScreen is BrowseScreen.
- With the data row limit at 1, *glove* still lists two items.
- The selected row is highlighted, and selecting a row opens DetailScreen with that item.
- frmView has the data source *Catalog items*, the item `galItems.Selected`, eight fields in order, two columns, and a *List price* card with two decimals.
- **Back** returns to the list, with the inverse transition.
- Quick check:
  - A display form shows no fields after you set its data source. Why? It was typed in the formula bar: set it in the properties pane.
  - Which property connects the details screen to the list? The form's *Item*, set to the gallery's *Selected*.
  - A task says *return to the list*. *Back()* or *Navigate(BrowseScreen)*? Both pass; *Back()* also works when the screen can be reached from more than one place.

## Reference tables

### Groups 3 and 4: how to check your work

| Check | What to look at |
|---|---|
| Items | The source, with the filter or the order the task asked for |
| Fields | Every label in the template shows the column the task named |
| Navigation | Play it, in both directions, with the transition the task mentions |
| Form | Data source, item, the exact fields in order, the number of columns, the control types |

### Lay out a form on 12 columns

A canvas form can have 1, 2, 3, 4, 6 or 12 columns; tablet forms start with 3, phone forms with 1. With 12 columns nothing moves at first, but every card gets twelve snap points: drag a card's handle and it can span half the form, a third, a quarter or a sixth. For example, name and description across half each, city, region and postal code in thirds.

### Inside a card

| Property | What it is |
|---|---|
| DataField | The column the card is responsible for (for the unit price, `"cpr_unitprice"`) |
| DisplayName | The card's label |
| Default | The card's value, from the current record |
| The value label's Text | Reads `Parent.Default`, and only formats it |

Change the source of a value once, in the card's *Default*, and nothing inside the card has to be rewritten.

### The checklist

- Name the screens and controls before you write formulas that refer to them.
- Set a form's data source from the properties pane, and its *Item* to the gallery's *Selected*.
- Use the fields pane first, and formulas when a value needs a format.
- Unlock a card only when the task needs something the fields pane can't do.

## Microsoft Learn pages used

- [PL-7001 study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7001)
- Galleries: [add a gallery](https://learn.microsoft.com/power-apps/maker/canvas-apps/add-gallery) · [gallery control](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/control-gallery) · [delegation](https://learn.microsoft.com/power-apps/maker/canvas-apps/delegation-overview) · [modern text input](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/modern-controls/modern-control-text-input)
- Navigation: [Navigate and Back](https://learn.microsoft.com/power-platform/power-fx/reference/function-navigate) · [App object](https://learn.microsoft.com/power-platform/power-fx/reference/object-app)
- Forms: [display and edit form controls](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/control-form-detail) · [form layout](https://learn.microsoft.com/power-apps/maker/canvas-apps/working-with-form-layout) · [cards](https://learn.microsoft.com/power-apps/maker/canvas-apps/working-with-cards) · [card control](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/control-card) · [working with forms](https://learn.microsoft.com/power-apps/maker/canvas-apps/working-with-forms)

This series isn't affiliated with or endorsed by Microsoft. All lab data is fictional (Contoso).
