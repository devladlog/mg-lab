# Canvas Architecture and UX at Enterprise Scale

Power Platform Live, episode 12. One canvas app designed for every screen size, on Dataverse data: the app layout set to responsive and `App.SizeBreakpoints` decided first, a shell of auto-layout containers with a side navigation that becomes a phone menu, a nested gallery by site that runs three delegable queries, modern controls and screen templates, a detail screen that changes direction, previews at four sizes, and offline for Dataverse apps with its limits. The gotcha: one drag in Studio replaces an X formula with a number.

- **Canvas design guides on devladlog.com:** [Power Platform Build 3A: canvas theme, layout and home screen](https://www.devladlog.com/articles/powerapps/2026-11-29-power-platform-build-canvas-theme-layout-home/) · [Nested galleries and responsive design](https://www.devladlog.com/articles/powerapps/2025-12-08-powerapps-advanced-controls-galleries-nested-responsive-design/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/app/Src/` | The app source in Power Apps YAML: `App.pa.yaml` (breakpoints and named formulas), `HomeScreen`, `SitesScreen` (the nested gallery) and `DetailScreen` |
| `src/tools/layoutcheck.py` | The layout checker: `lint` applies seven layout rules, `at` shows what each screen shows at given widths, `paste` prints a control as paste-ready YAML for Studio |
| `tests/python/test_app.py` | Tests: the app passes its own rules, the checker finds every rule in a broken copy, the screen sizes per width, the nested gallery, and WCAG AA contrast for the colour pairs |

## Goal

Build a canvas app that has no coordinates to maintain: the same app works on a phone, a tablet and a wide monitor, and a test fails if someone reintroduces an X or a Y inside a container.

## Prerequisites

- A Power Platform environment with Dataverse and a solution you can add a canvas app to.
- A purchase request table with a status choice, a site choice and a needed-by date. The table from [Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) matches the source; with your own table, change the names in the formulas.
- For offline (task 9): the Power Apps mobile app on a phone or tablet. Offline works in the mobile players only, not in browsers.
- Python 3.10 or later with PyYAML, for the checker and the tests.

## Tasks

1. In your solution, create a canvas app in tablet format. In **Settings > Display**, set the app layout to responsive (scale to fit off) and turn off lock aspect ratio and lock orientation.
2. Select **App** and check `SizeBreakpoints`: `[600, 900, 1200]` is the tablet and web default. Add the named formulas from `src/app/Src/App.pa.yaml` (header height, navigation width, the open statuses, the navigation items).
3. Before building, see what each width will show: `python3 src/tools/layoutcheck.py at src/app/Src 390 820 1180 1920`.
4. Build the home screen from containers: one horizontal auto-layout container as the root (X 0, Y 0, Width `Parent.Width`, Height `Parent.Height`), a navigation column visible from medium size up, and a main column with the header and the list. Paste controls from the source with `python3 src/tools/layoutcheck.py paste src/app/Src/HomeScreen.pa.yaml conHeader`.
5. **The gotcha.** On a scratch screen, place a label with `X = Parent.Width - Self.Width - 16` and drag it a few pixels: the formula is replaced by a number. Try the same drag on a label inside an auto-layout container: there is nothing to overwrite. Delete the scratch screen.
6. Build the sites screen: an outer gallery over the three values of the site choice, and inside each row a horizontal gallery with one delegable filter on the requests. Size the template controls from `Parent.TemplateWidth` and `Parent.TemplateHeight`.
7. Build the detail screen: two panels in a container whose layout direction is horizontal from `ScreenSize.Large` and vertical below.
8. Preview the app at a phone, a tablet upright, a tablet landscape and a desktop width, then publish and play it narrow and wide.
9. Optional: in **Settings > General**, turn on *Can be used offline* (the switch appears only for apps in a solution) and read what the automatic offline profile downloads.
10. Run the checker and the tests:

    ```
    python3 src/tools/layoutcheck.py lint src/app/Src
    pip install -r requirements-test.txt
    python -m pytest -q tests/python
    ```

## Checks

- `layoutcheck.py lint` reports `0 findings`.
- At 390 px the menu button shows and the side navigation is hidden; from 820 px the side navigation shows; from 1180 px the detail panels sit side by side.
- No control inside a container has an X or a Y; the test `test_no_x_or_y_formulas_outside_gallery_templates_except_screen_roots` passes.
- The sites screen shows three strips, each with its own open requests.

## Microsoft Learn pages used

- [Create responsive layouts](https://learn.microsoft.com/power-apps/maker/canvas-apps/create-responsive-layout)
- [Build responsive canvas apps](https://learn.microsoft.com/power-apps/maker/canvas-apps/build-responsive-apps)
- [Change screen size and orientation](https://learn.microsoft.com/power-apps/maker/canvas-apps/set-aspect-ratio-portrait-landscape)
- [Responsive design guidelines](https://learn.microsoft.com/power-apps/guidance/coding-guidelines/responsive-design-guidelines)
- [App design guidelines](https://learn.microsoft.com/power-apps/guidance/coding-guidelines/app-design-guidelines)
- [Gallery control](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/control-gallery)
- [Gallery best practices](https://learn.microsoft.com/power-apps/maker/canvas-apps/gallery-best-practice)
- [Overview of modern controls](https://learn.microsoft.com/power-apps/maker/canvas-apps/controls/modern-controls/overview-modern-controls)
- [Add screens and context variables](https://learn.microsoft.com/power-apps/maker/canvas-apps/add-screen-context-variables)
- [Develop offline-capable canvas apps](https://learn.microsoft.com/power-apps/maker/canvas-apps/offline-apps)
- [Mobile offline overview for canvas apps](https://learn.microsoft.com/power-apps/mobile/canvas-mobile-offline-overview)
- [Set up mobile offline for canvas apps](https://learn.microsoft.com/power-apps/mobile/canvas-mobile-offline-setup)
- [Mobile offline limitations for canvas apps](https://learn.microsoft.com/power-apps/mobile/limitations-canvas-apps)
- [Working with canvas apps offline](https://learn.microsoft.com/power-apps/mobile/canvas-mobile-offline-working)
- [Fast app and page load](https://learn.microsoft.com/power-apps/maker/canvas-apps/fast-app-page-load)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
