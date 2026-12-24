# Power Apps in Microsoft Teams

Power Platform Live, episode 39. Dataverse for Teams after its deprecation (no new environments since 15 November 2026): what it was, its limits, the inventory, the upgrade or export paths, and the path that stays: a canvas app on Dataverse, in a solution, added to Teams as a tab, reading the Teams context with `Param()` and following the Teams theme. Two gotchas: adding a tab gives nobody access, and a published update doesn't announce itself in Teams.

- **Related guide on devladlog.com:** [Canvas app fundamentals with tested Power Fx formulas](https://www.devladlog.com/articles/powerapps/2026-02-06-canvas-apps-fundamentals-complete-guide-2026/)
- **More episodes:** https://www.devladlog.com/videos/

## What is here

| Path | What |
|---|---|
| `src/app/Src/App.pa.yaml`, `BoardScreen.pa.yaml` | The app source in Power Apps YAML: *PPL39 Site Board*, with the Teams context read through `Param()` and a fallback for use outside Teams |
| `src/tools/teamsctx.py` | The Teams context checker: only the `Param()` keys Learn lists for Teams, `groupId` flagged (not supported with private channels), the Teams integration object flagged (it belongs to apps built in Teams), and a theme fallback required |
| `tests/python/test_teamsctx.py` | Tests: the app source has no findings, uses only Learn's keys, and every rule fires on a broken copy |

## Goal

Know what to do with existing Dataverse for Teams environments, and put a canvas app on Dataverse into Teams so that it reads its context safely and still works outside Teams.

## Prerequisites

- A Power Platform environment with Dataverse and a solution, and a purchase request table (the Contoso Procure table from [Power Platform Build 1B](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) matches the source).
- Microsoft Teams with a team where you may add tabs; Power Apps licences for everyone who will use an app on Dataverse.
- Python 3.10 or later for the checker and the tests.

## Tasks

1. Read the [Dataverse for Teams deprecation](https://learn.microsoft.com/power-platform/important-changes-coming#deprecation-of-microsoft-dataverse-for-teams-environments) timeline: no new environments from 15 November 2026, *Suspended* from 15 September 2027, deletion from 30 October 2027 with 28 days to recover.
2. In the Power Platform admin center, list your environments of type *Microsoft Teams*. For each one you need, decide: **upgrade** (same environment, everything kept; needs free Dataverse capacity at least its size, and users then need Power Apps licences) or **export** a solution and import it into an existing environment.
3. Build the app in a solution of your environment: a canvas app on the purchase requests, with the named formulas from `src/app/Src/App.pa.yaml` (`InTeams`, `HostTheme`, `Palette`) and the board screen from `BoardScreen.pa.yaml`.
4. Check the context use offline: `python3 src/tools/teamsctx.py keys src/app/Src` and `python3 src/tools/teamsctx.py check src/app/Src`.
5. Publish, then **share** the app and its data with the team's Microsoft 365 group. Adding a tab doesn't give anyone access.
6. Add the app to Teams from the maker portal (Apps > ... > *Add to Teams*): fill in the description first, because the app details can't be changed in Teams afterwards; choose a channel and don't post to the channel.
7. Add it a second way, from another channel: the menu under the channel name > *Apps* > Power Apps, then pick the app.
8. Open the app in Teams and in the browser and compare: in Teams the Teams context is filled and the app follows the theme; outside Teams every `Param()` is blank and the app falls back to the default theme.
9. Publish a small change and watch the open tab: it keeps its version until a reload. Plan to announce breaking changes in the channel.
10. Run the tests: `pip install -r requirements-test.txt` and `python -m pytest -q tests/python`.

## Checks

- `teamsctx.py check` reports `0 findings`; `keys` lists only keys from Learn's list.
- The tab opens for a member of the team you shared with, and the same app works in the browser.
- You have a written decision (upgrade or export, with capacity and licences) for each Dataverse for Teams environment you keep.

## Microsoft Learn pages used

- [Deprecation of Microsoft Dataverse for Teams environments](https://learn.microsoft.com/power-platform/important-changes-coming#deprecation-of-microsoft-dataverse-for-teams-environments)
- [About the Dataverse for Teams environment](https://learn.microsoft.com/power-platform/admin/about-teams-environment)
- [Dataverse for Teams overview](https://learn.microsoft.com/power-apps/teams/overview-data-platform)
- [Dataverse for Teams compared with Dataverse](https://learn.microsoft.com/power-apps/teams/data-platform-compare)
- [Create your first app in Teams](https://learn.microsoft.com/power-apps/teams/create-first-app)
- [Create apps in Teams](https://learn.microsoft.com/power-apps/teams/create-apps-overview)
- [Publish and share apps in Teams](https://learn.microsoft.com/power-apps/teams/publish-and-share-apps)
- [Use the Teams integration object](https://learn.microsoft.com/power-apps/teams/use-teams-integration-object)
- [Import a solution in Teams](https://learn.microsoft.com/power-apps/teams/import-solution-in-teams)
- [Embed a canvas app as a personal app in Teams](https://learn.microsoft.com/power-apps/teams/embed-teams-app)
- [Add a canvas app as a tab in Teams](https://learn.microsoft.com/power-apps/teams/embed-teams-tab)
- [Save and publish a canvas app](https://learn.microsoft.com/power-apps/maker/canvas-apps/save-publish-app)
- [Share an app with Microsoft 365 groups](https://learn.microsoft.com/power-apps/maker/canvas-apps/share-app#share-an-app-with-microsoft-365-groups)
- [Teams JS: UserTeamRole](https://learn.microsoft.com/javascript/api/@microsoft/teams-js/userteamrole) · [TeamType](https://learn.microsoft.com/javascript/api/@microsoft/teams-js/teamtype)
- [Licensing FAQ: Dataverse](https://learn.microsoft.com/power-platform/admin/powerapps-flow-licensing-faq#dataverse)
- [Automatic cleanup of Dataverse for Teams environments](https://learn.microsoft.com/power-platform/admin/automatic-environment-cleanup#dataverse-for-teams-environments)
- [Teams environment strategy](https://learn.microsoft.com/power-platform/guidance/adoption/teams-environment-strategy)

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
